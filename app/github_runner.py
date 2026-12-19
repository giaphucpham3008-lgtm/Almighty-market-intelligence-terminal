"""One-shot RSS collector with cross-publisher duplicate clustering."""
import difflib
import html
import json
import os
import re
from datetime import datetime, timezone, timedelta
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

import feedparser

from app.feeds import FEEDS
from app.analysis import rule_analysis, sentiment_assessment
from app.telegram import send_digest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs" / "data"
NEWS_FILE = DATA / "news.json"
STATUS_FILE = DATA / "status.json"
ALERT_HISTORY_FILE = DATA / "alert_history.json"
TRACKING_PARAMS = {"utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "fbclid", "gclid", "ocid", "cmpid"}


def clean(value):
    value = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def canonical_url(url):
    try:
        p = urlsplit(url)
        query = [(k, v) for k, v in parse_qsl(p.query, keep_blank_values=True) if k.lower() not in TRACKING_PARAMS]
        return urlunsplit((p.scheme.lower(), p.netloc.lower().removeprefix("www."), p.path.rstrip("/"), urlencode(query), ""))
    except Exception:
        return (url or "").strip()


def title_key(title):
    text = (title or "").lower()
    text = re.sub(r"\[[^]]*\]|\([^)]*\)", " ", text)
    text = re.sub(r"\b(live updates?|live blog|what to know|explained)\b", " ", text)
    return " ".join(re.findall(r"[a-z0-9]+", text))


def similar_story(a, b):
    # Avoid merging stories published far apart; missing timestamps use fetch time.
    def stamp(item):
        raw = item.get("published") or item.get("fetched") or ""
        try:
            return datetime.fromisoformat(raw.replace("Z", "+00:00")).timestamp()
        except Exception:
            return None
    sa, sb = stamp(a), stamp(b)
    if sa is not None and sb is not None and abs(sa - sb) > 72 * 60 * 60:
        return False
    ta = title_key(a.get("title"))
    tb = title_key(b.get("title"))
    if not ta or not tb:
        return False
    if ta == tb:
        return True
    wa, wb = set(ta.split()), set(tb.split())
    if len(wa) < 4 or len(wb) < 4:
        return False
    overlap = len(wa & wb) / max(1, min(len(wa), len(wb)))
    if overlap < 0.72:
        return False
    return difflib.SequenceMatcher(None, ta, tb).ratio() >= 0.86


def published_at(entry):
    for key in ("published", "updated", "created"):
        value = entry.get(key)
        if not value:
            continue
        try:
            dt = parsedate_to_datetime(value)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc).isoformat()
        except Exception:
            try:
                dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                return dt.astimezone(timezone.utc).isoformat()
            except Exception:
                pass
    return ""


def market_tags(text, defaults):
    t = text.lower()
    patterns = {
        "gold": ["gold", "bullion", "xau", "precious metal", "safe haven"],
        "oil": ["oil", "crude", "wti", "brent", "opec", "petroleum", "eia", "gasoline", "diesel"],
        "crypto": ["bitcoin", "crypto", "ethereum", "ether", "btc", "eth", "blockchain", "stablecoin", "coinbase", "binance", "digital asset", "token", "crypto etf"],
        "stocks": ["stock", "shares", "nasdaq", "s&p", "dow", "equity", "earnings", "wall street", "ipo", "corporate profit", "quarterly results"],
    }
    tags = {market for market, words in patterns.items() if any(word in t for word in words)}
    macro = ["federal reserve", "fed rate", "interest rate", "treasury yield", "bond yield", "inflation", "consumer price", "jobs report", "payroll", "unemployment", "dollar", "fomc", "central bank"]
    if any(word in t for word in macro):
        tags.update(["gold", "stocks"])
    return sorted(tags or set(defaults))


def load_previous():
    if not NEWS_FILE.exists():
        return []
    try:
        payload = json.loads(NEWS_FILE.read_text(encoding="utf-8"))
        return payload.get("articles", []) if isinstance(payload, dict) else []
    except Exception:
        return []


def parse_item_datetime(item):
    """Return a UTC timestamp from an article's publisher or fetch time."""
    raw = item.get("published") or item.get("fetched") or ""
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


def load_alert_history(previous):
    """Load long-lived Telegram de-duplication history, bootstrapping recent items once."""
    try:
        payload = json.loads(ALERT_HISTORY_FILE.read_text(encoding="utf-8"))
        entries = payload.get("articles", []) if isinstance(payload, dict) else []
    except Exception:
        entries = []

    # One-time conservative bootstrap: assume recent high-impact stories already in
    # the working dashboard history may have been alerted by the old system.
    if not entries:
        now = datetime.now(timezone.utc)
        for article in previous:
            if int(article.get("impact_score", 0)) < 65 or article.get("alert_pending"):
                continue
            stamp = parse_item_datetime(article)
            if stamp and now - stamp <= timedelta(days=7):
                entries.append({
                    "url": article.get("url", ""),
                    "title": article.get("title", ""),
                    "markets": article.get("markets", []),
                    "published": article.get("published", ""),
                    "fetched": article.get("fetched", ""),
                    "alerted_at": now.isoformat(),
                })
    return entries


def same_alert_story(article, prior):
    """Match an already-alerted story by canonical URL or strongly similar headline."""
    url = canonical_url(article.get("url", ""))
    prior_url = canonical_url(prior.get("url", ""))
    if url and prior_url and url == prior_url:
        return True

    current_title = title_key(article.get("title", ""))
    prior_title = title_key(prior.get("title", ""))
    if not current_title or not prior_title:
        return False
    if current_title == prior_title:
        return True

    current_markets = set(article.get("markets", []))
    prior_markets = set(prior.get("markets", []))
    if current_markets and prior_markets and not current_markets.intersection(prior_markets):
        return False
    return similar_story(article, prior)


def already_alerted(article, alert_history):
    return any(same_alert_story(article, old) for old in alert_history)


def remember_alert(article, alert_history, now):
    alert_history.append({
        "url": article.get("url", ""),
        "title": article.get("title", ""),
        "markets": article.get("markets", []),
        "published": article.get("published", ""),
        "fetched": article.get("fetched", ""),
        "alerted_at": now,
    })


def save_alert_history(alert_history, now):
    """Retain 45 days of sent-story fingerprints across dashboard history rollovers."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=45)
    kept = []
    for item in alert_history:
        raw = item.get("alerted_at") or item.get("fetched") or item.get("published") or ""
        try:
            stamp = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                stamp = stamp.replace(tzinfo=timezone.utc)
            if stamp.astimezone(timezone.utc) >= cutoff:
                kept.append(item)
        except Exception:
            continue
    kept = kept[-5000:]
    ALERT_HISTORY_FILE.write_text(
        json.dumps({"updated_at": now, "retention_days": 45, "articles": kept}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def cluster_articles(articles):
    """Merge syndicated copies into one story, retaining publisher/source links."""
    clusters = []
    url_index = {}
    for item in articles:
        url = item.get("url", "")
        canon = canonical_url(url)
        match = url_index.get(canon) if canon else None
        if match is None:
            for candidate in clusters:
                if similar_story(item, candidate):
                    match = candidate
                    break
        if match is None:
            item = dict(item)
            item["sources"] = list(dict.fromkeys(item.get("sources") or [item.get("source", "Unknown")]))
            item["source_links"] = item.get("source_links") or [{"source": item.get("source", "Unknown"), "url": url}]
            clusters.append(item)
            if canon:
                url_index[canon] = item
            continue
        if item.get("_seen_before"):
            match["_seen_before"] = True
        if item.get("alert_pending"):
            match["alert_pending"] = True
        for source in item.get("sources") or [item.get("source", "Unknown")]:
            if source not in match.setdefault("sources", []):
                match["sources"].append(source)
        links = match.setdefault("source_links", [])
        if url and not any(x.get("url") == url for x in links):
            links.append({"source": item.get("source", "Unknown"), "url": url})
        # Keep the strongest urgency assessment and union market tags.
        if int(item.get("impact_score", 0)) > int(match.get("impact_score", 0)):
            for key in ("impact", "impact_score", "impact_reasons", "sentiment", "analysis"):
                if key in item:
                    match[key] = item[key]
        match["markets"] = sorted(set(match.get("markets", [])) | set(item.get("markets", [])))
        if canon:
            url_index[canon] = match
    return clusters


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    previous = load_previous()
    baseline_run = not previous
    known_urls = {canonical_url(item.get("url", "")) for item in previous if item.get("url")}
    now = datetime.now(timezone.utc).isoformat()
    fresh, feed_status = [], []

    for feed in FEEDS:
        status = {"name": feed["name"], "checked_at": now, "status": "ok", "new_articles": 0}
        feed_fresh = 0
        try:
            parsed = feedparser.parse(feed["url"], request_headers={"User-Agent": "MarketIntelBot/1.0 (RSS reader)"})
            if getattr(parsed, "bozo", False) and not parsed.entries:
                raise RuntimeError(str(getattr(parsed, "bozo_exception", "Feed parse error"))[:160])
            for entry in parsed.entries[:40]:
                title = clean(entry.get("title", ""))
                url = entry.get("link", "")
                if not title or not url:
                    continue
                canon = canonical_url(url)
                if canon in known_urls:
                    continue
                summary = clean(entry.get("summary", entry.get("description", "")))[:3000]
                markets = market_tags(title + " " + summary, feed.get("markets", []))
                analysis = rule_analysis(title, summary, markets)
                article = {
                    "url": url, "title": title, "summary": summary,
                    "source": feed["name"], "sources": [feed["name"]],
                    "source_links": [{"source": feed["name"], "url": url}],
                    "published": published_at(entry), "fetched": now, "markets": markets,
                    "impact": analysis["impact"], "impact_score": analysis["impact_score"],
                    "impact_reasons": analysis["impact_reasons"], "sentiment": analysis["sentiment"],
                    "sentiment_score": analysis["sentiment_score"], "sentiment_reason": analysis["sentiment_reason"],
                    "sentiment_confidence": analysis["sentiment_confidence"],
                    "analysis": (
                        f"Why it matters: {analysis['why']}\n"
                        f"Impact score: {analysis['impact_score']}/100 ({analysis['impact']})\n"
                        f"Impact factors: {', '.join(analysis['impact_reasons'])}\n"
                        f"Catalyst: {analysis['catalyst']}\n"
                        f"Bullish scenario: {analysis['bull']}\n"
                        f"Bearish scenario: {analysis['bear']}\n"
                        f"Confidence: {analysis['confidence']}"
                    ),
                    "_new_this_run": True,
                }
                fresh.append(article)
                known_urls.add(canon)
                feed_fresh += 1
            status["new_articles"] = feed_fresh
            if getattr(parsed, "bozo", False):
                status["status"] = "parsed with warning"
        except Exception as exc:
            status["status"] = "error: " + str(exc)[:180]
        feed_status.append(status)

    # Cluster this run's new items with saved history, so syndicated copies do not
    # create repeated dashboard cards or multiple Telegram alerts.
    old_history = []
    for old_item in previous:
        old_copy = dict(old_item)
        old_copy["_seen_before"] = True
        old_history.append(old_copy)
    clusters = cluster_articles(fresh + old_history)
    new_clusters = [x for x in clusters if x.get("_new_this_run")]

    # Refresh sentiment for old as well as new stories so saved history receives
    # the new Bullish / Bearish / Neutral labels on this collection cycle.
    for article in clusters:
        direction = sentiment_assessment(
            f"{article.get('title', '')} {article.get('summary', '')}",
            article.get("markets", []),
        )
        article["sentiment"] = direction["label"]
        article["sentiment_score"] = direction["score"]
        article["sentiment_reason"] = direction["reason"]
        article["sentiment_confidence"] = direction["confidence"]

    threshold = {"low": 0, "medium": 40, "high": 65, "critical": 85}.get(os.getenv("ALERT_MIN_IMPACT", "high").lower(), 65)
    max_alerts = max(1, min(10, int(os.getenv("ALERT_MAX_PER_RUN", "5"))))
    max_age_hours = max(1, min(168, int(os.getenv("ALERT_MAX_AGE_HOURS", "48"))))
    alert_history = load_alert_history(previous)
    eligible, seen_in_batch, stale_count, duplicate_count = [], [], 0, 0
    now_dt = datetime.now(timezone.utc)

    if not baseline_run:
        for article in new_clusters:
            if article.get("_seen_before") or int(article.get("impact_score", 0)) < threshold:
                continue
            stamp = parse_item_datetime(article)
            if stamp and now_dt - stamp > timedelta(hours=max_age_hours):
                stale_count += 1
                continue
            if already_alerted(article, alert_history):
                duplicate_count += 1
                continue
            if any(same_alert_story(article, item) for item in seen_in_batch):
                duplicate_count += 1
                continue
            eligible.append(article)
            seen_in_batch.append(article)

    eligible.sort(key=lambda item: int(item.get("impact_score", 0)), reverse=True)
    selected = eligible[:max_alerts]
    if selected:
        delivered = send_digest(selected, max_items=max_alerts)
        if delivered:
            sent_at = datetime.now(timezone.utc).isoformat()
            for article in selected:
                remember_alert(article, alert_history, sent_at)
        for article in selected:
            article["alert_pending"] = not delivered
    save_alert_history(alert_history, now)
    print(
        f"Telegram priority stories: {len(selected)} of {len(eligible)} eligible "
        f"(threshold {threshold}/100); suppressed duplicates: {duplicate_count}; "
        f"stale stories skipped: {stale_count}."
    )

    # Remove internal fields and retain a bounded rolling history.
    for article in clusters:
        article.pop("_new_this_run", None)
        article.pop("_seen_before", None)
    clusters.sort(key=lambda a: a.get("published") or a.get("fetched") or "", reverse=True)
    payload = {"last_updated": now, "timezone": "Australia/Sydney", "articles": clusters[:500]}
    NEWS_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    STATUS_FILE.write_text(json.dumps({"last_checked": now, "feeds": feed_status}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"New feed entries: {len(fresh)} | Unique story clusters: {len(clusters)} | Dashboard history: {len(payload['articles'])}")
    if baseline_run:
        print("Initial run: saved a headline baseline without sending backlog alerts.")
    print(f"Duplicate filtering: merged {max(0, len(fresh) + len(previous) - len(clusters))} repeated/syndicated entries.")
    for item in feed_status:
        print(f"{item['name']}: {item['status']} ({item['new_articles']} new)")


if __name__ == "__main__":
    main()

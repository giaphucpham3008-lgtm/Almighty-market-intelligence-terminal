"""One-shot RSS collector for scheduled GitHub Actions runs."""
import html
import json
import os
import re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import feedparser

from app.feeds import FEEDS
from app.analysis import rule_analysis
from app.telegram import send_alert

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs" / "data"
NEWS_FILE = DATA / "news.json"
STATUS_FILE = DATA / "status.json"


def clean(value):
    value = re.sub(r"<[^>]+>", " ", value or "")
    return re.sub(r"\s+", " ", html.unescape(value)).strip()


def published_at(entry):
    for key in ("published", "updated", "created"):
        value = entry.get(key)
        if not value:
            continue
        try:
            return parsedate_to_datetime(value).astimezone(timezone.utc).isoformat()
        except Exception:
            try:
                return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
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
    # Broad macro headlines most directly affect gold and US equities; other markets
    # are added only when the headline itself contains a relevant clue.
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


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    previous = load_previous()
    baseline_run = not previous
    known = {item.get("url") for item in previous if item.get("url")}
    now = datetime.now(timezone.utc).isoformat()
    fresh, feed_status = [], []

    for feed in FEEDS:
        status = {"name": feed["name"], "checked_at": now, "status": "ok", "new_articles": 0}
        try:
            parsed = feedparser.parse(feed["url"], request_headers={"User-Agent": "MarketIntelBot/1.0 (RSS reader)"})
            if getattr(parsed, "bozo", False) and not parsed.entries:
                raise RuntimeError(str(getattr(parsed, "bozo_exception", "Feed parse error"))[:160])
            for entry in parsed.entries[:40]:
                title = clean(entry.get("title", ""))
                url = entry.get("link", "")
                if not title or not url or url in known:
                    continue
                summary = clean(entry.get("summary", entry.get("description", "")))[:3000]
                markets = market_tags(title + " " + summary, feed.get("markets", []))
                analysis = rule_analysis(title, summary, markets)
                article = {
                    "url": url, "title": title, "summary": summary,
                    "source": feed["name"], "published": published_at(entry),
                    "fetched": now, "markets": markets,
                    "impact": analysis["impact"], "sentiment": analysis["sentiment"],
                    "analysis": (
                        f"Why it matters: {analysis['why']}\n"
                        f"Catalyst: {analysis['catalyst']}\n"
                        f"Bullish scenario: {analysis['bull']}\n"
                        f"Bearish scenario: {analysis['bear']}\n"
                        f"Confidence: {analysis['confidence']}"
                    ),
                }
                fresh.append(article)
                known.add(url)
                threshold = {"low": 0, "medium": 1, "high": 2}.get(os.getenv("ALERT_MIN_IMPACT", "medium").lower(), 1)
                score = {"low": 0, "medium": 1, "high": 2}.get(article["impact"], 0)
                if score >= threshold and not baseline_run:
                    article["alert_pending"] = not send_alert(article)
            status["new_articles"] = sum(1 for a in fresh if a["source"] == feed["name"])
            if getattr(parsed, "bozo", False):
                status["status"] = "parsed with warning"
        except Exception as exc:
            status["status"] = "error: " + str(exc)[:180]
        feed_status.append(status)

    # Retry alerts that failed in an earlier run. The first run only seeds history
    # to avoid sending a large backlog of old headlines to a newly configured chat.
    if not baseline_run:
        for old in previous:
            if old.get("alert_pending"):
                old["alert_pending"] = not send_alert(old)

    # Keep a bounded rolling history so the dashboard stays quick and the repo small.
    combined = fresh + previous
    deduped, seen = [], set()
    for article in combined:
        url = article.get("url")
        if url and url not in seen:
            seen.add(url)
            deduped.append(article)
    deduped.sort(key=lambda a: a.get("published") or a.get("fetched") or "", reverse=True)
    payload = {
        "last_updated": now,
        "timezone": "Australia/Sydney",
        "articles": deduped[:500],
    }
    NEWS_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    STATUS_FILE.write_text(json.dumps({"last_checked": now, "feeds": feed_status}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"New stories: {len(fresh)} | Dashboard history: {len(payload['articles'])}")
    if baseline_run:
        print("Initial run: saved a headline baseline without sending backlog alerts.")
    for item in feed_status:
        print(f"{item['name']}: {item['status']} ({item['new_articles']} new)")


if __name__ == "__main__":
    main()

import feedparser, re, time
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from app.feeds import FEEDS
from app.analysis import rule_analysis, ollama_analysis
from app.db import insert_article, update_feed
from app.telegram import send_alert
from app.db import mark_alerted

def clean_html(s):
    return re.sub(r"<[^>]+>", " ", s or "").replace("&nbsp;", " ").strip()

def parse_date(entry):
    for key in ("published", "updated", "created"):
        value = entry.get(key)
        if value:
            try:
                return parsedate_to_datetime(value).astimezone(timezone.utc).isoformat()
            except Exception:
                try: return datetime.fromisoformat(value.replace("Z","+00:00")).astimezone(timezone.utc).isoformat()
                except Exception: pass
    return ""

def tag_markets(text, defaults):
    t = text.lower()
    tags = set(defaults)
    patterns = {
        "gold": ["gold", "bullion", "xau", "precious metal"],
        "oil": ["oil", "crude", "wti", "brent", "opec", "petroleum", "eia", "natural gas"],
        "crypto": ["bitcoin", "crypto", "ethereum", "ether", "btc", "eth", "blockchain", "stablecoin", "coinbase", "binance", "etf"],
        "stocks": ["stock", "shares", "nasdaq", "s&p", "dow", "equity", "earnings", "wall street", "fed", "federal reserve", "treasury", "inflation", "jobs report"]
    }
    for market, words in patterns.items():
        if any(w in t for w in words): tags.add(market)
    return sorted(tags)

def collect_once():
    total = 0
    now = datetime.now(timezone.utc).isoformat()
    for feed in FEEDS:
        try:
            parsed = feedparser.parse(feed["url"])
            count = 0
            for entry in parsed.entries[:35]:
                title = clean_html(entry.get("title", ""))
                link = entry.get("link", "")
                if not title or not link: continue
                summary = clean_html(entry.get("summary", entry.get("description", "")))
                summary = re.sub(r"\s+", " ", summary)[:3000]
                markets = tag_markets(title + " " + summary, feed["markets"])
                a = rule_analysis(title, summary, markets)
                ai = ollama_analysis(title, summary, markets)
                analysis = ai if ai else (
                    f"Why it matters: {a['why']}\nCatalyst: {a['catalyst']}\n"
                    f"Bullish scenario: {a['bull']}\nBearish scenario: {a['bear']}\n"
                    f"Confidence: {a['confidence']}"
                )
                article = {"url":link,"title":title,"summary":summary,"source":feed["name"],
                    "published":parse_date(entry),"fetched":now,"markets":markets,
                    "impact":a["impact"],"sentiment":a["sentiment"],"analysis":analysis}
                if insert_article(article):
                    total += 1; count += 1
                    min_impact = {"low":0,"medium":1,"high":2}.get(__import__("os").getenv("ALERT_MIN_IMPACT","medium").lower(),1)
                    if {"low":0,"medium":1,"high":2}.get(a["impact"],0) >= min_impact:
                        if send_alert(article): mark_alerted(link)
            update_feed(feed["name"], now, "ok", count)
        except Exception as e:
            update_feed(feed["name"], now, "error: " + str(e)[:180], 0)
    return total

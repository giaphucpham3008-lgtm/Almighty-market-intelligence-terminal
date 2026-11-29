import os, requests
from html import escape

def configured():
    return bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"))

def send_alert(article):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return False
    markets = article["markets"]
    body = (
        f"<b>{escape(article['impact'].upper())} IMPACT | {escape(" / ".join(markets).upper())}</b>\n"
        f"<b>{escape(article['title'])}</b>\n\n"
        f"<b>What happened</b>\n{escape(article['summary'][:700] or 'Open the source for details.')}\n\n"
        f"<b>Trader intelligence</b>\n"
        f"Sentiment: {escape(article['sentiment'])}\n"
        f"Analysis: {escape(article['analysis'][:1800])}\n\n"
        f"<a href=\"{escape(article['url'], quote=True)}\">Open original source</a>\n"
        f"<i>Published: {escape(article['published'] or 'Time not supplied by feed')}</i>"
    )
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat, "text": body, "parse_mode": "HTML", "disable_web_page_preview": True},
            timeout=15)
        r.raise_for_status()
        return True
    except Exception:
        return False

def get_updates():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token: return {"ok": False, "description": "Bot token not configured"}
    try:
        r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=15)
        return r.json()
    except Exception as e:
        return {"ok": False, "description": str(e)}

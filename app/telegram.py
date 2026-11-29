import os
import requests
from html import escape


def configured():
    return bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"))


def send_alert(article):
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return False
    markets = article.get("markets", [])
    tier = article.get("impact", "medium").upper()
    score = article.get("impact_score")
    score_text = f" · {int(score)}/100" if score is not None else ""
    sources = article.get("sources") or [article.get("source", "Unknown")]
    source_text = ", ".join(sources[:5])
    if len(sources) > 5:
        source_text += f" +{len(sources) - 5} more"
    body = (
        f"<b>{escape(tier)} IMPACT{escape(score_text)} | {escape(' / '.join(markets).upper())}</b>\n"
        f"<b>{escape(article.get('title', 'Market headline'))}</b>\n\n"
        f"<b>What happened</b>\n{escape((article.get('summary') or 'Open the source for details.')[:700])}\n\n"
        f"<b>Coverage</b>\n{escape(source_text)}\n\n"
        f"<b>Trader intelligence</b>\n"
        f"Sentiment: {escape(article.get('sentiment', 'mixed / unclear'))}\n"
        f"Analysis: {escape((article.get('analysis') or '')[:1800])}\n\n"
        f"<a href=\"{escape(article.get('url', ''), quote=True)}\">Open original source</a>\n"
        f"<i>Published: {escape(article.get('published') or 'Time not supplied by feed')}</i>"
    )
    try:
        r = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat, "text": body, "parse_mode": "HTML", "disable_web_page_preview": True},
            timeout=15,
        )
        r.raise_for_status()
        return True
    except Exception:
        return False


def get_updates():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        return {"ok": False, "description": "Bot token not configured"}
    try:
        r = requests.get(f"https://api.telegram.org/bot{token}/getUpdates", timeout=15)
        return r.json()
    except Exception as e:
        return {"ok": False, "description": str(e)}

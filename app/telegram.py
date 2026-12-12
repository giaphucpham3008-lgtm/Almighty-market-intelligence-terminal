import os
import requests
from html import escape


def configured():
    return bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"))


def send_digest(articles, max_items=5):
    """Send one compact batch of priority stories per collection run."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat or not articles:
        return False
    selected = articles[:max_items]
    lines = [
        "<b>MARKET INTELLIGENCE — HIGH-IMPACT BRIEF</b>",
        f"<i>{len(selected)} priority stories from the latest collection</i>",
        "",
    ]
    for i, article in enumerate(selected, 1):
        markets = " / ".join(article.get("markets", [])).upper() or "MARKET"
        score = int(article.get("impact_score", 0))
        bias = escape(article.get("sentiment", "Neutral").upper())
        title = escape((article.get("title", "Market headline"))[:180])
        summary = escape((article.get("summary") or "Open the source for details.")[:180])
        url = escape(article.get("url", ""), quote=True)
        lines.append(f"<b>{i}. [{markets}] {score}/100 · {bias}</b>\n{title}\n{summary}\n<a href=\"{url}\">Open source</a>")
        lines.append("")
    body = "\n".join(lines)
    try:
        response = requests.post(
            f"https://api.telegram.org/bot{token}/sendMessage",
            json={"chat_id": chat, "text": body, "parse_mode": "HTML", "disable_web_page_preview": True},
            timeout=15,
        )
        response.raise_for_status()
        return True
    except Exception:
        return False

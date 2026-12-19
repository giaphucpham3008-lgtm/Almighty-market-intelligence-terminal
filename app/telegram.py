import os
import requests
from html import escape


def configured():
    return bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"))


def market_icon(markets):
    icons = {"gold": "🥇", "oil": "🛢️", "crypto": "₿", "stocks": "🇺🇸"}
    return " ".join(icons.get(m, "🌐") for m in markets) or "🌐"


def send_digest(articles, max_items=5):
    """Send a concise, source-attributed breaking-news style market brief."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat or not articles:
        return False

    selected = articles[:max_items]
    lines = [
        "<b>⚡ MARKET FLASH</b>",
        f"<i>{len(selected)} priority updates · collected within the last 48 hours</i>",
        "",
    ]
    for i, article in enumerate(selected, 1):
        markets = " / ".join(article.get("markets", [])).upper() or "MARKET"
        icon = market_icon(article.get("markets", []))
        score = int(article.get("impact_score", 0))
        bias = escape(article.get("sentiment", "Neutral").upper())
        tier = escape(article.get("impact", "high").upper())
        sources = article.get("sources") or [article.get("source", "News source")]
        source_text = ", ".join(sources[:2])
        if len(sources) > 2:
            source_text += f" +{len(sources) - 2} more"
        title = escape((article.get("title", "Market headline"))[:190])
        summary = escape((article.get("summary") or "Open the source for details.")[:210])
        url = escape(article.get("url", ""), quote=True)
        lines.append(
            f"<b>{i}. {icon} {markets} · {tier} {score}/100 · {bias}</b>\n"
            f"<b>{title}</b>\n"
            f"{summary}\n"
            f"<i>Source: {escape(source_text)}</i>\n"
            f"<a href=\"{url}\">Read original update ↗</a>"
        )
        lines.append("")

    body = "\n".join(lines)
    # Keep a safety margin below Telegram's 4096-character message limit.
    if len(body) > 3900:
        body = body[:3880] + "\n<i>Brief shortened. Open the dashboard for all updates.</i>"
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

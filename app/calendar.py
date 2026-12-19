"""Refresh the next full trading-week calendar from Forex Factory plus dated official events."""
import json
from datetime import datetime, timezone, timedelta, date
from pathlib import Path
from zoneinfo import ZoneInfo

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "docs" / "data"
CALENDAR_FILE = DATA / "calendar.json"
FF_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
DISPLAY_TZ = ZoneInfo("Australia/Sydney")
NY_TZ = ZoneInfo("America/New_York")
RELEVANT_CURRENCIES = {"USD", "EUR", "GBP", "JPY", "CNY", "CAD", "AUD"}


def next_week_window(now):
    local_date = now.astimezone(DISPLAY_TZ).date()
    monday = local_date - timedelta(days=local_date.weekday())
    if local_date.weekday() >= 5:
        monday += timedelta(days=7)
    return monday, monday + timedelta(days=6)


def to_display_datetime(raw):
    value = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    if value.tzinfo is None:
        value = value.replace(tzinfo=NY_TZ)
    return value.astimezone(DISPLAY_TZ)


def infer_markets(title, country):
    t = title.lower()
    if any(w in t for w in ("crude oil", "oil inventories", "petroleum", "opec", "rig count", "gasoline inventories", "natural gas inventories")):
        return ["oil"]
    if any(w in t for w in ("pce", "cpi", "inflation", "fomc", "fed funds", "interest rate", "rate decision",
                            "payroll", "employment", "unemployment", "jobless", "claims", "gdp", "consumer confidence",
                            "retail sales", "durable goods", "pmi", "ism", "treasury", "bond auction", "central bank")):
        return ["gold", "oil", "crypto", "stocks"] if country == "USD" else ["gold", "crypto", "stocks"]
    if country == "USD":
        return ["gold", "stocks"]
    return ["gold", "crypto", "stocks"]


def is_market_relevant(title):
    keywords = (
        "cpi", "pce", "inflation", "fomc", "fed", "rate decision", "interest rate",
        "payroll", "employment", "unemployment", "jobless", "claims", "gdp",
        "consumer confidence", "retail sales", "durable goods", "pmi", "ism",
        "crude oil", "oil inventories", "petroleum", "opec", "central bank",
        "treasury", "bond auction", "industrial production", "trade balance",
        "business climate", "economic sentiment",
    )
    t = title.lower()
    return any(word in t for word in keywords)


def ff_events(start, end):
    response = requests.get(
        FF_URL,
        headers={"User-Agent": "MarketIntelligenceTerminal/1.0 (weekly event calendar)"},
        timeout=18,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, list):
        raise ValueError("Unexpected weekly calendar format")

    events = []
    for item in payload:
        title = str(item.get("title") or "").strip()
        country = str(item.get("country") or "").upper()
        impact = str(item.get("impact") or "").lower()
        if not title or country not in RELEVANT_CURRENCIES or impact not in {"high", "medium"}:
            continue
        if not is_market_relevant(title):
            continue
        try:
            local_dt = to_display_datetime(item.get("date"))
        except Exception:
            continue
        if not start <= local_dt.date() <= end:
            continue
        events.append({
            "id": f"ff-{country}-{local_dt.strftime('%Y%m%d%H%M')}-{title[:35]}".replace(" ", "-").lower(),
            "date": local_dt.isoformat(),
            "title": title,
            "country": country,
            "impact": impact,
            "markets": infer_markets(title, country),
            "forecast": str(item.get("forecast") or ""),
            "previous": str(item.get("previous") or ""),
            "source": "https://www.forexfactory.com/calendar",
            "source_name": "Forex Factory calendar",
            "notes": "Economic release calendar entry. Compare actual with consensus and previous values.",
            "all_day": False,
        })
    return events


def curated_december_2026(start, end):
    """Officially dated market catalysts verified for the Christmas trading week."""
    raw_events = [
        {
            "id": "bea-pce-20261223", "date": "2026-12-23T08:30:00-05:00",
            "title": "US PCE inflation, Personal Income & Outlays — November",
            "country": "USD", "impact": "high", "markets": ["gold", "oil", "crypto", "stocks"],
            "source": "https://www.bea.gov/news/schedule", "source_name": "US Bureau of Economic Analysis",
            "notes": "Core PCE is a key Federal Reserve inflation gauge. Watch monthly and annual headline/core readings, personal income and spending.",
            "all_day": False,
        },
        {
            "id": "bea-gdp-20261223", "date": "2026-12-23T08:30:00-05:00",
            "title": "US GDP — Q3 third estimate and Corporate Profits",
            "country": "USD", "impact": "high", "markets": ["gold", "oil", "crypto", "stocks"],
            "source": "https://www.bea.gov/news/schedule", "source_name": "US Bureau of Economic Analysis",
            "notes": "Final Q3 growth estimate and corporate profit revisions; released alongside the PCE report.",
            "all_day": False,
        },
        {
            "id": "consumer-confidence-20261222", "date": "2026-12-22T10:00:00-05:00",
            "title": "US Conference Board Consumer Confidence — December",
            "country": "USD", "impact": "medium", "markets": ["gold", "stocks", "crypto"],
            "source": "https://www.conference-board.org/topics/consumer-confidence", "source_name": "The Conference Board",
            "notes": "Consumer demand and household expectations can influence US growth and equity sentiment. Scheduled time cross-checked against the published week-ahead calendar.",
            "all_day": False,
        },
        {
            "id": "richmond-fed-20261222", "date": "2026-12-22T10:00:00-05:00",
            "title": "Richmond Fed Manufacturing and Services Surveys — December",
            "country": "USD", "impact": "medium", "markets": ["gold", "stocks", "crypto"],
            "source": "https://www.richmondfed.org/research/regional_economy/surveys_of_business_activity", "source_name": "Federal Reserve Bank of Richmond",
            "notes": "Regional business activity and new-orders signals; scheduled time cross-checked against the published week-ahead calendar.",
            "all_day": False,
        },
        {
            "id": "eia-crude-20261223", "date": "2026-12-23T10:30:00-05:00",
            "title": "EIA Weekly Petroleum Status Report — US crude and product inventories",
            "country": "USD", "impact": "high", "markets": ["oil"],
            "source": "https://www.eia.gov/petroleum/supply/weekly/schedule.php", "source_name": "US Energy Information Administration",
            "notes": "Watch crude, gasoline and distillate stock changes, refinery utilisation and domestic production. Standard Wednesday release time applies unless EIA posts a holiday exception.",
            "all_day": False,
        },
        {
            "id": "jobless-claims-20261224", "date": "2026-12-24T08:30:00-05:00",
            "title": "US Initial and Continuing Jobless Claims",
            "country": "USD", "impact": "medium", "markets": ["gold", "stocks", "crypto"],
            "source": "https://fred.stlouisfed.org/releases/calendar?rid=180&ve=2026-12-31&view=year&vs=2026-12-01", "source_name": "US Department of Labor / FRED release calendar",
            "notes": "Weekly labour-market pulse. Christmas-week release date is listed for Thursday, December 24.",
            "all_day": False,
        },
        {
            "id": "nyse-early-close-20261224", "date": "2026-12-24T13:00:00-05:00",
            "title": "US equity markets — Christmas Eve early close",
            "country": "US MARKET", "impact": "medium", "markets": ["stocks", "crypto", "gold", "oil"],
            "source": "https://www.nyse.com/trade/hours-calendars", "source_name": "NYSE",
            "notes": "NYSE markets close early at 1:00 PM Eastern. Holiday-thinned liquidity can amplify price moves.",
            "all_day": False,
        },
        {
            "id": "us-christmas-20261225", "date": "2026-12-25T12:00:00-05:00",
            "title": "US markets closed — Christmas Day",
            "country": "US MARKET", "impact": "medium", "markets": ["stocks", "oil", "gold"],
            "source": "https://www.nyse.com/trade/hours-calendars", "source_name": "NYSE",
            "notes": "US equity markets closed for Christmas Day. Expect thinner global liquidity around the holiday.",
            "all_day": True,
        },
        {
            "id": "fed-stats-shift-20261224", "date": "2026-12-24T12:00:00-05:00",
            "title": "Federal Reserve statistical releases shifted to Monday, December 28",
            "country": "USD", "impact": "low", "markets": ["gold", "stocks", "crypto", "oil"],
            "source": "https://www.federalreserve.gov/newsevents/2026-december.htm", "source_name": "Federal Reserve",
            "notes": "The Fed announced that daily and weekly statistical releases scheduled for December 24 will be issued on Monday, December 28.",
            "all_day": True,
        },
    ]
    events = []
    for item in raw_events:
        try:
            local_dt = to_display_datetime(item["date"])
        except Exception:
            continue
        if start <= local_dt.date() <= end:
            entry = dict(item)
            entry["date"] = local_dt.isoformat()
            events.append(entry)
    return events


def merge_events(primary, secondary):
    result = list(primary)
    for event in secondary:
        new_date = str(event.get("date", ""))[:10]
        new_words = set(str(event.get("title", "")).lower().split())
        duplicate = False
        for old in result:
            if str(old.get("date", ""))[:10] != new_date:
                continue
            old_words = set(str(old.get("title", "")).lower().split())
            common = new_words.intersection(old_words)
            if len(common) >= 2 or (event.get("id") == old.get("id")):
                # Keep the manually curated official entry where both describe the same release.
                duplicate = True
                break
        if not duplicate:
            result.append(event)
    result.sort(key=lambda item: (item.get("date", ""), item.get("title", "")))
    return result


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    start, end = next_week_window(now)
    previous = {}
    try:
        previous = json.loads(CALENDAR_FILE.read_text(encoding="utf-8"))
    except Exception:
        previous = {}

    feed_status = "Forex Factory feed not available; using verified dated entries where available."
    events = []
    try:
        downloaded = ff_events(start, end)
        events.extend(downloaded)
        feed_status = f"Forex Factory refreshed ({len(downloaded)} relevant events) plus curated official releases."
    except Exception as exc:
        if previous.get("week_start") == start.isoformat():
            events.extend(previous.get("events", []))
            feed_status = "Forex Factory temporarily unavailable; retained the last calendar for this week."
        else:
            feed_status = f"Forex Factory unavailable ({str(exc)[:100]}); showing verified dated events only."

    events = merge_events(curated_december_2026(start, end), events)
    payload = {
        "last_updated": now.isoformat(),
        "week_start": start.isoformat(),
        "week_end": end.isoformat(),
        "timezone": "Australia/Sydney",
        "source_status": feed_status,
        "events": events,
    }
    CALENDAR_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Weekly market calendar: {len(events)} events for {start} to {end}. {feed_status}")


if __name__ == "__main__":
    main()

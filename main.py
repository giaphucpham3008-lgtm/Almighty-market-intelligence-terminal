import os, json
from pathlib import Path
from contextlib import asynccontextmanager
from datetime import datetime
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from apscheduler.schedulers.background import BackgroundScheduler
from app.db import init_db, feed_log_table, list_articles, feeds_status
from app.collector import collect_once
from app.feeds import FEEDS
from app.telegram import configured, get_updates

BASE = Path(__file__).resolve().parent
load_dotenv()
scheduler = BackgroundScheduler(timezone="UTC")

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(); feed_log_table()
    scheduler.add_job(collect_once, "interval", seconds=max(30,int(os.getenv("POLL_SECONDS","60"))), id="rss", replace_existing=True)
    scheduler.start()
    collect_once()
    yield
    scheduler.shutdown(wait=False)

app = FastAPI(title="Market Intelligence", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(BASE / "static")), name="static")

@app.get("/", response_class=HTMLResponse)
def home():
    return (BASE / "templates" / "index.html").read_text(encoding="utf-8")

@app.get("/api/news")
def news(market: str | None = None, impact: str | None = None, limit: int = Query(200,ge=1,le=500)):
    rows = list_articles(limit, market, impact)
    for r in rows:
        r["markets"] = r["markets"].split(",") if r["markets"] else []
    return rows

@app.get("/api/events")
def events():
    return json.loads((BASE / "events.json").read_text(encoding="utf-8"))

@app.get("/api/sources")
def sources():
    return {"configured": FEEDS, "status": feeds_status()}

@app.get("/api/status")
def status():
    return {"telegram_configured": configured(), "ollama_enabled": os.getenv("USE_OLLAMA","false").lower()=="true",
            "poll_seconds": int(os.getenv("POLL_SECONDS","60")),
            "timezone": "Australia/Sydney", "now_sydney": datetime.now(ZoneInfo("Australia/Sydney")).isoformat()}

@app.get("/api/telegram/updates")
def telegram_updates():
    return get_updates()

@app.post("/api/collect")
def collect():
    return {"new_articles": collect_once()}

import sqlite3, os
DB_PATH = os.path.join(os.path.dirname(__file__), "market_news.db")

def connect():
    c = sqlite3.connect(DB_PATH, timeout=20)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    with connect() as c:
        c.execute('''CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            url TEXT UNIQUE, title TEXT, summary TEXT, source TEXT, published TEXT,
            fetched TEXT, markets TEXT, impact TEXT, sentiment TEXT, analysis TEXT,
            alerted INTEGER DEFAULT 0
        )''')
        c.execute("CREATE INDEX IF NOT EXISTS idx_articles_fetched ON articles(fetched DESC)")

def insert_article(a):
    with connect() as c:
        cur = c.execute('''INSERT OR IGNORE INTO articles
        (url,title,summary,source,published,fetched,markets,impact,sentiment,analysis)
        VALUES (?,?,?,?,?,?,?,?,?,?)''',
        (a["url"],a["title"],a["summary"],a["source"],a["published"],a["fetched"],
         ",".join(a["markets"]),a["impact"],a["sentiment"],a["analysis"]))
        return cur.rowcount > 0

def list_articles(limit=200, market=None, impact=None):
    q = "SELECT * FROM articles WHERE 1=1"
    p = []
    if market:
        q += " AND markets LIKE ?"; p.append("%"+market+"%")
    if impact:
        q += " AND impact = ?"; p.append(impact)
    q += " ORDER BY COALESCE(published,fetched) DESC LIMIT ?"; p.append(limit)
    with connect() as c:
        return [dict(r) for r in c.execute(q,p).fetchall()]

def mark_alerted(url):
    with connect() as c:
        c.execute("UPDATE articles SET alerted=1 WHERE url=?", (url,))

def feed_log_table():
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS feed_log (name TEXT PRIMARY KEY, last_ok TEXT, status TEXT, count INTEGER)")

def update_feed(name, when, status, count):
    with connect() as c:
        c.execute("INSERT OR REPLACE INTO feed_log VALUES (?,?,?,?)", (name,when,status,count))

def feeds_status():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM feed_log ORDER BY name").fetchall()]

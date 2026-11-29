"""RSS sources used by the Market Intelligence collector.

Publisher RSS feeds generally provide headlines and short descriptions only;
full articles may remain behind each publisher's subscription/paywall.
"""

FEEDS = [
    # Existing broad financial / macro news
    {"name": "CNBC World", "url": "https://www.cnbc.com/id/100727362/device/rss/rss.html", "markets": ["stocks", "gold", "oil"]},
    {"name": "MarketWatch Top Stories", "url": "https://feeds.marketwatch.com/marketwatch/topstories/", "markets": ["stocks", "gold", "oil"]},
    {"name": "Investing.com News", "url": "https://www.investing.com/rss/news.rss", "markets": ["stocks", "gold", "oil", "crypto"]},

    # Bloomberg - public RSS headlines (full stories may be subscriber-only)
    {"name": "Bloomberg Markets", "url": "https://feeds.bloomberg.com/markets/news.rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "Bloomberg Economics", "url": "https://feeds.bloomberg.com/economics/news.rss", "markets": ["gold", "oil", "stocks"]},

    # Reuters ended its public RSS service; Google News provides a Reuters-domain feed.
    # Items link to Reuters pages where available; Google News is the feed intermediary.
    {"name": "Reuters (Google News feed)", "url": "https://news.google.com/rss/search?q=site%3Areuters.com+when%3A7d&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold", "oil", "crypto"]},

    # Financial Times - markets and commodities headlines
    {"name": "Financial Times Markets", "url": "https://www.ft.com/markets?format=rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "Financial Times Commodities", "url": "https://www.ft.com/commodities?format=rss", "markets": ["gold", "oil"]},

    # Yahoo Finance headline feed covering major indices, commodities and crypto.
    # Yahoo's RSS supports comma-separated symbols in one request.
    {"name": "Yahoo Finance Markets", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=%5EDJI,%5EGSPC,%5EIXIC,GC%3DF,CL%3DF,BTC-USD,ETH-USD&region=US&lang=en-US", "markets": ["stocks", "gold", "oil", "crypto"]},

    # Dow Jones-owned public feeds. These are WSJ / MarketWatch feeds, not the
    # licensed Dow Jones Newswires terminal service.
    {"name": "WSJ Markets (Dow Jones)", "url": "https://feeds.content.dowjones.io/public/rss/RSSMarketsMain", "markets": ["stocks", "gold", "oil"]},

    # Commodities / energy
    {"name": "OilPrice.com", "url": "https://oilprice.com/rss/main", "markets": ["oil"]},
    {"name": "EIA Today in Energy", "url": "https://www.eia.gov/rss/todayinenergy.xml", "markets": ["oil"]},

    # Crypto
    {"name": "CoinDesk", "url": "https://www.coindesk.com/arc/outboundfeeds/rss/", "markets": ["crypto"]},
    {"name": "Cointelegraph", "url": "https://cointelegraph.com/rss", "markets": ["crypto"]},

    # US policy / macro primary sources
    {"name": "Federal Reserve Press Releases", "url": "https://www.federalreserve.gov/feeds/press_all.xml", "markets": ["gold", "stocks"]},
    {"name": "US Treasury Press Releases", "url": "https://home.treasury.gov/news/press-releases/feed", "markets": ["gold", "stocks"]},
    {"name": "SEC Press Releases", "url": "https://www.sec.gov/news/pressreleases.rss", "markets": ["crypto", "stocks"]},
]

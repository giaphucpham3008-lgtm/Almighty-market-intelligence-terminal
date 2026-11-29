"""Public RSS and Google News search feeds for the Market Intelligence collector.

Feeds generally expose headlines and short summaries, not licensed full-text articles.
Google News search feeds are used for publishers without a dependable public RSS feed.
"""

FEEDS = [
    # --- Major financial publishers ---
    {"name": "Bloomberg Markets", "url": "https://www.bloomberg.com/feeds/markets/news.rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "Bloomberg Economics", "url": "https://www.bloomberg.com/feeds/economics/news.rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "Bloomberg Crypto", "url": "https://www.bloomberg.com/feeds/crypto/news.rss", "markets": ["crypto", "stocks"]},
    {"name": "Reuters Markets", "url": "https://news.google.com/rss/search?q=when:7d+site:reuters.com/markets+-site:reuters.com/markets/companies+-site:reuters.com/markets/quote&ceid=US:en&hl=en-US&gl=US", "markets": ["stocks", "gold", "oil"]},
    {"name": "Reuters Business", "url": "https://news.google.com/rss/search?q=when:24h+site:reuters.com/business&ceid=US:en&hl=en-US&gl=US", "markets": ["stocks", "gold", "oil"]},
    {"name": "Reuters Energy", "url": "https://news.google.com/rss/search?q=when:24h+site:reuters.com/business/energy&ceid=US:en&hl=en-US&gl=US", "markets": ["oil"]},
    {"name": "Reuters Finance", "url": "https://news.google.com/rss/search?q=when:7d+site:reuters.com/business/finance&ceid=US:en&hl=en-US&gl=US", "markets": ["stocks", "gold"]},
    {"name": "Financial Times Markets", "url": "https://www.ft.com/markets?format=rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "Financial Times Global Economy", "url": "https://www.ft.com/global-economy?format=rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "Financial Times Commodities", "url": "https://www.ft.com/commodities?format=rss", "markets": ["gold", "oil"]},
    {"name": "FT Alphaville", "url": "https://www.ft.com/alphaville?format=rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "WSJ Markets (Dow Jones)", "url": "https://feeds.content.dowjones.io/public/rss/RSSMarketsMain", "markets": ["stocks", "gold", "oil"]},
    {"name": "WSJ Business (Dow Jones)", "url": "https://feeds.content.dowjones.io/public/rss/WSJcomUSBusiness", "markets": ["stocks", "gold", "oil"]},
    {"name": "MarketWatch Top Stories (Dow Jones)", "url": "https://feeds.marketwatch.com/marketwatch/topstories/", "markets": ["stocks", "gold", "oil"]},
    {"name": "Barron's (Google News)", "url": "https://news.google.com/rss/search?q=when:24h+site:barrons.com&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold", "oil"]},

    # --- Broad market and business coverage ---
    {"name": "CNBC World", "url": "https://www.cnbc.com/id/100727362/device/rss/rss.html", "markets": ["stocks", "gold", "oil"]},
    {"name": "CNBC Top News", "url": "https://www.cnbc.com/id/100003114/device/rss/rss.html", "markets": ["stocks", "gold", "oil"]},
    {"name": "Associated Press Business (Google News)", "url": "https://news.google.com/rss/search?q=when:24h+site:apnews.com+business&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold", "oil"]},
    {"name": "The Economist Finance (Google News)", "url": "https://news.google.com/rss/search?q=when:7d+site:economist.com+finance+OR+markets&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold", "oil"]},
    {"name": "Nikkei Asia Markets (Google News)", "url": "https://news.google.com/rss/search?q=when:7d+site:asia.nikkei.com+markets+OR+business&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold", "oil"]},

    # --- Yahoo Finance ticker headlines ---
    # Yahoo supports comma-separated symbols. These feeds can include syndicated headlines.
    {"name": "Yahoo Finance US Indices", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=%5EDJI,%5EGSPC,%5EIXIC&region=US&lang=en-US", "markets": ["stocks"]},
    {"name": "Yahoo Finance Gold and Oil", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=GC%3DF,CL%3DF,BZ%3DF&region=US&lang=en-US", "markets": ["gold", "oil"]},
    {"name": "Yahoo Finance Crypto", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=BTC-USD,ETH-USD&region=US&lang=en-US", "markets": ["crypto"]},
    {"name": "Yahoo Finance Mega-cap Stocks", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=AAPL,MSFT,NVDA,AMZN,GOOGL,TSLA,META&region=US&lang=en-US", "markets": ["stocks"]},

    # --- Trading-focused topic feeds (cross-publisher discovery) ---
    {"name": "Gold XAUUSD News", "url": "https://news.google.com/rss/search?q=gold+OR+XAUUSD+OR+bullion+markets+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["gold"]},
    {"name": "WTI Crude Oil News", "url": "https://news.google.com/rss/search?q=WTI+OR+West+Texas+Intermediate+crude+oil+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["oil"]},
    {"name": "Brent Crude Oil News", "url": "https://news.google.com/rss/search?q=Brent+crude+oil+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["oil"]},
    {"name": "US Stock Market News", "url": "https://news.google.com/rss/search?q=US+stock+market+OR+S%26P+500+OR+Nasdaq+OR+Dow+Jones+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks"]},
    {"name": "Federal Reserve and Rates News", "url": "https://news.google.com/rss/search?q=Federal+Reserve+OR+FOMC+OR+Treasury+yields+interest+rates+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold"]},
    {"name": "US Inflation and Jobs News", "url": "https://news.google.com/rss/search?q=US+inflation+OR+CPI+OR+PCE+OR+nonfarm+payrolls+OR+unemployment+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold"]},
    {"name": "Crypto Market News", "url": "https://news.google.com/rss/search?q=Bitcoin+OR+Ethereum+OR+crypto+market+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["crypto"]},

    # --- Energy, commodity and crypto specialist sources ---
    {"name": "OilPrice.com", "url": "https://oilprice.com/rss/main", "markets": ["oil"]},
    {"name": "EIA Today in Energy", "url": "https://www.eia.gov/rss/todayinenergy.xml", "markets": ["oil"]},
    {"name": "CoinDesk", "url": "https://www.coindesk.com/arc/outboundfeeds/rss/", "markets": ["crypto"]},
    {"name": "Cointelegraph", "url": "https://cointelegraph.com/rss", "markets": ["crypto"]},
    {"name": "Investing.com Economy", "url": "https://www.investing.com/rss/news_14.rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "Investing.com Commodities", "url": "https://www.investing.com/rss/news_11.rss", "markets": ["gold", "oil"]},
    {"name": "Investing.com Cryptocurrency", "url": "https://www.investing.com/rss/news_301.rss", "markets": ["crypto"]},

    # --- Official macro / policy sources ---
    {"name": "Federal Reserve Press Releases", "url": "https://www.federalreserve.gov/feeds/press_all.xml", "markets": ["gold", "stocks"]},
    {"name": "US Treasury Press Releases", "url": "https://home.treasury.gov/news/press-releases/feed", "markets": ["gold", "stocks"]},
    {"name": "SEC Press Releases", "url": "https://www.sec.gov/news/pressreleases.rss", "markets": ["crypto", "stocks"]},
]

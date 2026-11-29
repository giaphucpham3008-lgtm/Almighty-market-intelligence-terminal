"""Public RSS and Google News search feeds for the Market Intelligence collector.

Feeds return headlines and short summaries. Search feeds broaden discovery for
publishers and market topics without dependable public RSS endpoints.
"""

FEEDS = [
    # Major financial publishers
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

    # Broad financial and business coverage
    {"name": "CNBC World", "url": "https://www.cnbc.com/id/100727362/device/rss/rss.html", "markets": ["stocks", "gold", "oil"]},
    {"name": "CNBC Top News", "url": "https://www.cnbc.com/id/100003114/device/rss/rss.html", "markets": ["stocks", "gold", "oil"]},
    {"name": "Associated Press Business", "url": "https://news.google.com/rss/search?q=when:24h+site:apnews.com+business&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold", "oil"]},
    {"name": "The Economist Finance", "url": "https://news.google.com/rss/search?q=when:7d+site:economist.com+finance+OR+markets&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold", "oil"]},
    {"name": "Nikkei Asia Markets", "url": "https://news.google.com/rss/search?q=when:7d+site:asia.nikkei.com+markets+OR+business&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks", "gold", "oil"]},

    # Yahoo Finance tracked markets and US-listed companies
    {"name": "Yahoo Finance US Indices", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=%5EDJI,%5EGSPC,%5EIXIC&region=US&lang=en-US", "markets": ["stocks"]},
    {"name": "Yahoo Finance Gold and Oil", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=GC%3DF,CL%3DF,BZ%3DF&region=US&lang=en-US", "markets": ["gold", "oil"]},
    {"name": "Yahoo Finance Crypto", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=BTC-USD,ETH-USD&region=US&lang=en-US", "markets": ["crypto"]},
    {"name": "Yahoo Finance US Mega-cap Stocks", "url": "https://feeds.finance.yahoo.com/rss/2.0/headline?s=AAPL,MSFT,NVDA,AMZN,GOOGL,GOOG,META,TSLA,AVGO,AMD,BRK-B,JPM,LLY,WMT&region=US&lang=en-US", "markets": ["stocks"]},

    # Gold: XAU/USD, bullion, central banks, dollar, real yields and inflation
    {"name": "Gold XAUUSD and Bullion News", "url": "https://news.google.com/rss/search?q=(gold+OR+XAUUSD+OR+bullion+OR+gold+ETF)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["gold"]},
    {"name": "Central Banks and Gold Reserves", "url": "https://news.google.com/rss/search?q=(central+bank+gold+OR+gold+reserves+OR+central+bank+buying)+when:7d&hl=en-US&gl=US&ceid=US:en", "markets": ["gold"]},
    {"name": "US Dollar and Treasury Yields", "url": "https://news.google.com/rss/search?q=(US+dollar+OR+DXY+OR+Treasury+yields+OR+real+yields)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["gold", "stocks", "crypto"]},
    {"name": "US Inflation and Jobs", "url": "https://news.google.com/rss/search?q=(US+inflation+OR+CPI+OR+PCE+OR+nonfarm+payrolls+OR+unemployment)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["gold", "stocks", "crypto"]},

    # Oil: WTI, Brent, OPEC+, inventories, supply, refining and demand
    {"name": "WTI Crude Oil News", "url": "https://news.google.com/rss/search?q=(WTI+OR+West+Texas+Intermediate)+crude+oil+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["oil"]},
    {"name": "Brent Crude Oil News", "url": "https://news.google.com/rss/search?q=Brent+crude+oil+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["oil"]},
    {"name": "OPEC+ Production and Policy", "url": "https://news.google.com/rss/search?q=(OPEC+OR+OPEC%2B)+production+output+quota+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["oil"]},
    {"name": "Oil Inventories and EIA", "url": "https://news.google.com/rss/search?q=(EIA+OR+API)+crude+inventories+stocks+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["oil"]},
    {"name": "Oil Supply, Geopolitics and Shipping", "url": "https://news.google.com/rss/search?q=(oil+supply+OR+oil+disruption+OR+Hormuz+OR+Red+Sea+OR+sanctions)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["oil"]},
    {"name": "Oil Demand and Refining", "url": "https://news.google.com/rss/search?q=(oil+demand+OR+refinery+OR+gasoline+demand+OR+distillate)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["oil"]},

    # Crypto: broad market, altcoins, DeFi, stablecoins, ETFs, exchanges and security
    {"name": "Crypto Whole Market", "url": "https://news.google.com/rss/search?q=(cryptocurrency+OR+crypto+market+OR+digital+assets)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["crypto"]},
    {"name": "Altcoins and Token Markets", "url": "https://news.google.com/rss/search?q=(altcoin+OR+Solana+OR+XRP+OR+BNB+OR+Cardano+OR+DeFi+token)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["crypto"]},
    {"name": "DeFi and Stablecoins", "url": "https://news.google.com/rss/search?q=(DeFi+OR+stablecoin+OR+USDT+OR+USDC)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["crypto"]},
    {"name": "Crypto ETFs and Institutional Flows", "url": "https://news.google.com/rss/search?q=(crypto+ETF+OR+Bitcoin+ETF+OR+Ethereum+ETF+OR+digital+asset+fund+flows)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["crypto"]},
    {"name": "Crypto Exchanges and Regulation", "url": "https://news.google.com/rss/search?q=(crypto+exchange+OR+Coinbase+OR+Binance+OR+crypto+regulation+OR+SEC+crypto)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["crypto"]},
    {"name": "Crypto Hacks, Liquidations and Systemic Risk", "url": "https://news.google.com/rss/search?q=(crypto+hack+OR+exploit+OR+liquidation+OR+insolvency+OR+exchange+outage)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["crypto"]},

    # US stocks: indices, sectors, mega-cap earnings, semiconductors and AI
    {"name": "US Stock Market and Indices", "url": "https://news.google.com/rss/search?q=(S%26P+500+OR+Nasdaq+100+OR+Dow+Jones+OR+Russell+2000)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks"]},
    {"name": "US Mega-cap Company News", "url": "https://news.google.com/rss/search?q=(NVIDIA+OR+Apple+OR+Microsoft+OR+Amazon+OR+Alphabet+OR+Meta+OR+Tesla)+stock+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks"]},
    {"name": "US Earnings and Guidance", "url": "https://news.google.com/rss/search?q=(US+earnings+OR+quarterly+results+OR+earnings+guidance)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks"]},
    {"name": "AI and Semiconductor Stocks", "url": "https://news.google.com/rss/search?q=(AI+stocks+OR+semiconductor+OR+chipmakers+OR+data+center+capex)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks"]},
    {"name": "US IPOs, M&A and Corporate Events", "url": "https://news.google.com/rss/search?q=(US+IPO+OR+merger+acquisition+OR+buyback+OR+shareholder+activism)+when:24h&hl=en-US&gl=US&ceid=US:en", "markets": ["stocks"]},

    # Specialist publishers and official policy feeds
    {"name": "OilPrice.com", "url": "https://oilprice.com/rss/main", "markets": ["oil"]},
    {"name": "EIA Today in Energy", "url": "https://www.eia.gov/rss/todayinenergy.xml", "markets": ["oil"]},
    {"name": "CoinDesk", "url": "https://www.coindesk.com/arc/outboundfeeds/rss/", "markets": ["crypto"]},
    {"name": "Cointelegraph", "url": "https://cointelegraph.com/rss", "markets": ["crypto"]},
    {"name": "Investing.com Economy", "url": "https://www.investing.com/rss/news_14.rss", "markets": ["stocks", "gold", "oil"]},
    {"name": "Investing.com Commodities", "url": "https://www.investing.com/rss/news_11.rss", "markets": ["gold", "oil"]},
    {"name": "Investing.com Cryptocurrency", "url": "https://www.investing.com/rss/news_301.rss", "markets": ["crypto"]},
    {"name": "Federal Reserve Press Releases", "url": "https://www.federalreserve.gov/feeds/press_all.xml", "markets": ["gold", "stocks", "crypto"]},
    {"name": "US Treasury Press Releases", "url": "https://home.treasury.gov/news/press-releases/feed", "markets": ["gold", "stocks"]},
    {"name": "SEC Press Releases", "url": "https://www.sec.gov/news/pressreleases.rss", "markets": ["crypto", "stocks"]},
]

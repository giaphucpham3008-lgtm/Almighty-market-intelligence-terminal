"""Market headline screening with transparent directional sentiment rules."""
import os
import re
import requests

# Each phrase is scored from the perspective of the price bias for that market.
# This is rule-based headline screening, not a prediction or a trading signal.
SENTIMENT_RULES = {
    "gold": {
        "bullish": [
            ("gold price rises", 3), ("gold rises", 3), ("gold gains", 2), ("gold rallies", 3),
            ("gold surges", 3), ("bullion rises", 3), ("safe haven demand", 2),
            ("safe-haven demand", 2), ("central bank buying", 3), ("central banks buy gold", 3),
            ("gold purchases", 2), ("rate cut", 2), ("dovish", 2), ("yields fall", 2),
            ("yields decline", 2), ("weaker dollar", 2), ("dollar weakens", 2),
            ("dollar falls", 2), ("geopolitical tensions", 1), ("flight to safety", 2),
        ],
        "bearish": [
            ("gold price falls", 3), ("gold falls", 3), ("gold drops", 2), ("gold slides", 2),
            ("gold tumbles", 3), ("bullion slips", 2), ("rate hike", 2), ("hawkish", 2),
            ("yields rise", 2), ("yields climb", 2), ("higher yields", 2), ("stronger dollar", 2),
            ("dollar strengthens", 2), ("dollar rises", 2), ("central bank selling", 3),
            ("profit taking", 1), ("profit-taking", 1),
        ],
    },
    "oil": {
        "bullish": [
            ("oil prices rise", 3), ("crude prices rise", 3), ("wti rises", 3), ("brent rises", 3),
            ("crude gains", 2), ("oil rallies", 3), ("production cut", 3), ("output cut", 3),
            ("supply disruption", 3), ("supply outage", 3), ("pipeline outage", 3),
            ("tanker attack", 3), ("shipping disruption", 2), ("strait of hormuz", 2),
            ("inventories fall", 3), ("inventory draw", 3), ("crude draw", 3), ("stock draw", 2),
            ("strong oil demand", 2), ("oil demand rises", 3), ("demand growth", 2),
        ],
        "bearish": [
            ("oil prices fall", 3), ("crude prices fall", 3), ("wti falls", 3), ("brent falls", 3),
            ("crude drops", 2), ("oil selloff", 3), ("production increase", 3), ("output increase", 3),
            ("supply increase", 2), ("oversupply", 3), ("inventories rise", 3), ("inventory build", 3),
            ("crude build", 3), ("stock build", 2), ("weak oil demand", 3), ("oil demand falls", 3),
            ("demand slump", 3), ("demand slowdown", 2), ("recession", 2),
        ],
    },
    "crypto": {
        "bullish": [
            ("crypto prices rise", 2), ("bitcoin rises", 2), ("ethereum rises", 2),
            ("altcoins rally", 3), ("crypto rally", 3), ("etf inflow", 3), ("fund inflow", 2),
            ("institutional buying", 3), ("spot etf approval", 3), ("etf approval", 2),
            ("regulatory clarity", 2), ("crypto adoption", 2), ("institutional adoption", 2),
            ("network upgrade", 2), ("exchange listing", 1), ("rate cut", 2), ("dovish", 2),
            ("yields fall", 2), ("weaker dollar", 2),
        ],
        "bearish": [
            ("crypto prices fall", 2), ("bitcoin falls", 2), ("ethereum falls", 2),
            ("crypto selloff", 3), ("market-wide liquidation", 3), ("liquidation", 2),
            ("etf outflow", 3), ("fund outflow", 2), ("exchange hack", 3), ("crypto hack", 3),
            ("hack", 3), ("exploit", 3), ("stablecoin depeg", 3), ("depeg", 3),
            ("exchange insolvency", 3), ("exchange outage", 2), ("bankruptcy", 3),
            ("regulatory crackdown", 3), ("crypto ban", 3), ("rate hike", 2), ("hawkish", 2),
            ("yields rise", 2), ("stronger dollar", 2),
        ],
    },
    "stocks": {
        "bullish": [
            ("stocks rally", 3), ("shares rally", 3), ("stocks rise", 2), ("shares rise", 2),
            ("stock surges", 3), ("shares gain", 2), ("earnings beat", 3), ("beats estimates", 3),
            ("beat expectations", 3), ("revenue growth", 2), ("profit growth", 2),
            ("guidance raised", 3), ("raises guidance", 3), ("buyback", 2), ("upgrade", 2),
            ("rate cut", 2), ("dovish", 2), ("yields fall", 2), ("strong demand", 2),
        ],
        "bearish": [
            ("stocks sell off", 3), ("stocks sell-off", 3), ("stock market falls", 2),
            ("stocks fall", 2), ("shares fall", 2), ("shares plunge", 3), ("stock plunges", 3),
            ("earnings miss", 3), ("misses estimates", 3), ("miss expectations", 3),
            ("revenue declines", 2), ("profit warning", 3), ("guidance cut", 3),
            ("cuts guidance", 3), ("downgrade", 2), ("investigation", 1), ("antitrust", 1),
            ("rate hike", 2), ("hawkish", 2), ("yields rise", 2), ("stronger dollar", 1),
            ("weak demand", 2), ("recession", 2),
        ],
    },
}

NEGATION = re.compile(r"\b(?:no|not|never|without|unlikely|deny|denies|denied|fails to)\b(?:\W+\w+){0,3}\W*$")


def _phrase_matches(text, phrase):
    """Ignore simple nearby negations such as 'no evidence of a hack'."""
    for match in re.finditer(re.escape(phrase), text):
        prefix = text[max(0, match.start() - 45):match.start()]
        if not NEGATION.search(prefix):
            return True
    return False


def sentiment_assessment(text, markets=None):
    """Classify the expected price bias as Bullish, Bearish or Neutral."""
    t = re.sub(r"\s+", " ", (text or "").lower())
    tracked = [m for m in (markets or []) if m in SENTIMENT_RULES]
    if not tracked:
        market_terms = {
            "gold": ("gold", "bullion", "xau"),
            "oil": ("oil", "crude", "wti", "brent", "opec"),
            "crypto": ("bitcoin", "ethereum", "crypto", "btc", "eth", "altcoin", "defi", "stablecoin"),
            "stocks": ("stock", "shares", "nasdaq", "s&p 500", "dow jones", "equities"),
        }
        tracked = [m for m, terms in market_terms.items() if any(term in t for term in terms)]

    market_scores = []
    reasons = []
    for market in tracked:
        score = 0
        for direction in ("bullish", "bearish"):
            sign = 1 if direction == "bullish" else -1
            for phrase, weight in SENTIMENT_RULES[market][direction]:
                if _phrase_matches(t, phrase):
                    score += sign * weight
                    reasons.append(f"{market}: {phrase}")
        if score:
            market_scores.append(score)

    if not market_scores:
        return {
            "label": "Neutral", "score": 0,
            "reason": "No clear directional catalyst detected in the headline or summary.",
            "confidence": "Low",
        }

    # Average only categories with an actual signal, so unrelated market tags
    # do not dilute a clear market-specific development.
    score = round(sum(market_scores) / len(market_scores))
    label = "Bullish" if score >= 2 else "Bearish" if score <= -2 else "Neutral"
    reason = "; ".join(reasons[:3]) if label != "Neutral" else "Signals are mixed or too weak to establish a clear directional bias."
    confidence = "Moderate" if abs(score) >= 4 and len(reasons) >= 2 else "Low"
    return {"label": label, "score": score, "reason": reason, "confidence": confidence}


def impact_assessment(text, markets=None):
    """Return a transparent 0-100 headline urgency score and tier."""
    t = re.sub(r"\s+", " ", (text or "").lower())
    score = 15
    reasons = []
    groups = [
        (30, ["fomc", "fed rate decision", "interest rate decision", "rate decision", "cpi", "pce", "nonfarm payroll", "nfp", "opec", "oil embargo"], "Major scheduled macro or policy catalyst"),
        (28, ["war", "invasion", "attack", "missile", "ceasefire", "sanction", "emergency", "default", "bank failure", "market halt", "shutdown"], "Geopolitical or systemic risk event"),
        (22, ["supply disruption", "pipeline", "strait of hormuz", "production cut", "production halt", "oil output", "central bank intervention"], "Potential supply or policy shock"),
        (16, ["surge", "plunge", "crash", "record high", "record low", "soars", "tumbles", "selloff", "sell-off"], "Large market move or extreme-price language"),
        (22, ["stablecoin depeg", "exchange insolvency", "exchange hack", "exchange outage", "protocol exploit", "bridge exploit", "smart contract exploit"], "Crypto or financial-system security event"),
        (18, ["spot etf approval", "etf approval", "etf rejection", "crypto legislation", "crypto regulation", "stablecoin legislation"], "Major digital-asset regulatory or ETF catalyst"),
        (12, ["inflation", "treasury yield", "bond yield", "interest rates", "unemployment", "payrolls", "recession", "liquidation", "etf inflow", "etf outflow", "fund flows"], "Macro, rates or financial-stability relevance"),
    ]
    for points, words, reason in groups:
        if any(word in t for word in words):
            score += points
            reasons.append(reason)
    market_words = {
        "gold": ["gold", "bullion", "xau"],
        "oil": ["oil", "crude", "wti", "brent", "opec"],
        "crypto": ["bitcoin", "ethereum", "crypto", "btc", "eth", "solana", "sol", "xrp", "altcoin", "defi", "stablecoin", "coinbase", "binance", "token"],
        "stocks": ["stocks", "shares", "nasdaq", "s&p 500", "dow jones", "equities"],
    }
    tracked = set(markets or [])
    if any(any(w in t for w in market_words.get(m, [])) for m in tracked):
        score += 8
        reasons.append("Directly mentions a tracked market")
    score = min(100, score)
    tier = "critical" if score >= 95 else "high" if score >= 65 else "medium" if score >= 40 else "low"
    return {"score": score, "impact": tier, "reasons": reasons or ["No strong urgency keywords detected"]}


def classify_impact(text):
    return impact_assessment(text)["impact"]


def sentiment(text, markets=None):
    """Return a three-way market sentiment label."""
    return sentiment_assessment(text, markets)["label"]


def rule_analysis(title, summary, markets):
    text = f"{title} {summary}"
    assessment = impact_assessment(text, markets)
    directional = sentiment_assessment(text, markets)
    sent = directional["label"]
    names = ", ".join(markets)
    if sent == "Bullish":
        bull = "The reported development may support prices in the affected market. Confirmation is needed from price action and related markets."
        bear = "The initial positive interpretation may fade if follow-through is absent, positioning is crowded, or new information contradicts the headline."
    elif sent == "Bearish":
        bull = "The negative headline may already be priced in; a reversal is possible if follow-up details are less severe than feared."
        bear = "If the development is confirmed and spreads into related markets, downside pressure may persist."
    else:
        bull = "A constructive interpretation could emerge if follow-up data, policy comments or price action confirm improving conditions."
        bear = "A negative interpretation could dominate if yields, USD, liquidity, supply or earnings move against the affected market."
    return {
        "impact": assessment["impact"], "impact_score": assessment["score"], "impact_reasons": assessment["reasons"],
        "sentiment": sent, "sentiment_score": directional["score"], "sentiment_reason": directional["reason"],
        "sentiment_confidence": directional["confidence"],
        "catalyst": f"Potential catalyst for: {names}. Verify the underlying facts and compare with market expectations.",
        "why": "Assess the surprise versus expectations, the source's credibility, whether the information is new, and the transmission channel into USD, yields, liquidity, supply or earnings.",
        "bull": bull, "bear": bear,
        "confidence": "low — headline-based screening, not a verified causal forecast"
    }


def ollama_analysis(title, summary, markets):
    if os.getenv("USE_OLLAMA", "false").lower() != "true":
        return None
    base = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    prompt = f'''You are a cautious financial news analyst. Analyse this news for a trader. Do not invent facts or prices. If evidence is insufficient, say so. Distinguish confirmed facts from interpretation. Return concise plain text with: What happened; why it matters; affected markets; sentiment; bullish scenario; bearish scenario; next catalysts; confidence.
Markets: {markets}
Headline: {title}
Source summary: {summary}'''
    try:
        r = requests.post(base + "/api/generate", json={"model": model, "prompt": prompt, "stream": False}, timeout=90)
        r.raise_for_status()
        return r.json().get("response", "").strip() or None
    except Exception:
        return None

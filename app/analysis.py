"""Transparent rule-based market headline screening (not investment advice)."""
import os
import re
import requests

KEYWORDS = {
    "high": ["war", "attack", "invasion", "sanction", "emergency", "default", "crash", "halt", "surge", "record", "rate decision", "fomc", "cpi", "nfp", "opec", "ceasefire", "explosion", "shutdown", "interest rate decision", "central bank decision", "oil embargo", "supply disruption", "hack", "exploit", "stablecoin depeg", "exchange insolvency", "exchange outage", "bridge exploit"],
    "bull": ["surge", "rally", "record high", "strong demand", "stimulus", "rate cut", "dovish", "inflow", "approval", "production cut", "supply disruption", "shortage", "beat expectations", "ceasefire", "de-escalation"],
    "bear": ["plunge", "selloff", "sell-off", "weak demand", "rate hike", "hawkish", "outflow", "rejection", "production increase", "oversupply", "recession", "miss expectations", "liquidation", "default", "escalation", "attack", "invasion"],
}


def impact_assessment(text, markets=None):
    """Return a transparent 0-100 headline urgency score and tier."""
    t = re.sub(r"\s+", " ", (text or "").lower())
    score = 15
    reasons = []
    groups = [
        (30, ["fomc", "fed rate decision", "interest rate decision", "rate decision", "cpi", "pce", "nonfarm payroll", "nfp", "opec", "oil embargo"] , "Major scheduled macro or policy catalyst"),
        (28, ["war", "invasion", "attack", "missile", "ceasefire", "sanction", "emergency", "default", "bank failure", "market halt", "shutdown"], "Geopolitical or systemic risk event"),
        (22, ["supply disruption", "pipeline", "strait of hormuz", "production cut", "production halt", "oil output", "central bank intervention"], "Potential supply or policy shock"),
        (16, ["surge", "plunge", "crash", "record high", "record low", "soars", "tumbles", "selloff", "sell-off"], "Large market move or extreme-price language"),
        (22, ["stablecoin depeg", "exchange insolvency", "exchange hack", "exchange outage", "protocol exploit", "bridge exploit", "smart contract exploit"], "Crypto or financial-system security event"),
        (18, ["spot etf approval", "etf approval", "etf rejection", "crypto legislation", "crypto regulation", "stablecoin legislation"], "Major digital-asset regulatory or ETF catalyst"),
        (12, ["inflation", "treasury yield", "bond yield", "interest rates", "unemployment", "payrolls", "recession", "liquidation", "etf inflow", "etf outflow", "fund flows"], "Macro, rates or financial-stability relevance"),
    ]
    for points, words, reason in groups:
        hits = [word for word in words if word in t]
        if hits:
            score += points
            reasons.append(reason)
    # A headline explicitly tied to one of the tracked markets is more relevant.
    market_words = {"gold": ["gold", "bullion", "xau"], "oil": ["oil", "crude", "wti", "brent", "opec"], "crypto": ["bitcoin", "ethereum", "crypto", "btc", "eth", "solana", "sol", "xrp", "altcoin", "defi", "stablecoin", "coinbase", "binance", "token"], "stocks": ["stocks", "shares", "nasdaq", "s&p 500", "dow jones", "equities"]}
    tracked = set(markets or [])
    if any(any(w in t for w in market_words.get(m, [])) for m in tracked):
        score += 8
        reasons.append("Directly mentions a tracked market")
    score = min(100, score)
    tier = "critical" if score >= 95 else "high" if score >= 65 else "medium" if score >= 40 else "low"
    return {"score": score, "impact": tier, "reasons": reasons or ["No strong urgency keywords detected"]}


def classify_impact(text):
    return impact_assessment(text)["impact"]


def sentiment(text):
    t = (text or "").lower()
    b = sum(1 for k in KEYWORDS["bull"] if k in t)
    s = sum(1 for k in KEYWORDS["bear"] if k in t)
    if b > s:
        return "bullish"
    if s > b:
        return "bearish"
    return "mixed / unclear"


def rule_analysis(title, summary, markets):
    text = f"{title} {summary}"
    assessment = impact_assessment(text, markets)
    impact = assessment["impact"]
    sent = sentiment(text)
    names = ", ".join(markets)
    if sent == "bullish":
        bull = "The reported development may support risk appetite or the directly affected asset. Confirmation is needed from price action and related markets."
        bear = "The initial positive interpretation may fade if follow-through is absent, positioning is crowded, or macro data contradicts the headline."
    elif sent == "bearish":
        bull = "The negative headline may be priced in quickly; a reversal is possible if follow-up details are less severe than feared."
        bear = "If the development is confirmed and spreads into related markets, downside pressure may persist."
    else:
        bull = "A constructive interpretation could emerge if follow-up data, policy comments or price action confirm improving conditions."
        bear = "A negative interpretation could dominate if yields, USD, liquidity or supply-demand data move against the affected market."
    return {
        "impact": impact, "impact_score": assessment["score"], "impact_reasons": assessment["reasons"], "sentiment": sent,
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

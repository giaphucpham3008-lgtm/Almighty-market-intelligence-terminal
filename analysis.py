import os, re, requests

KEYWORDS = {
    "high": ["war", "attack", "invasion", "sanction", "emergency", "default", "crash", "halt", "surge", "record", "rate decision", "fomc", "cpi", "nfp", "opec", "ceasefire", "explosion", "shutdown"],
    "bull": ["surge", "rally", "record high", "strong demand", "stimulus", "rate cut", "dovish", "inflow", "approval", "production cut", "supply disruption", "shortage", "beat expectations"],
    "bear": ["plunge", "selloff", "sell-off", "weak demand", "rate hike", "hawkish", "outflow", "rejection", "production increase", "oversupply", "recession", "miss expectations", "liquidation"]
}

def classify_impact(text):
    t = text.lower()
    score = sum(1 for k in KEYWORDS["high"] if k in t)
    return "high" if score >= 2 or any(k in t for k in ["fomc", "cpi", "nfp", "opec", "war", "sanction"]) else ("medium" if score else "low")

def sentiment(text):
    t = text.lower()
    b = sum(1 for k in KEYWORDS["bull"] if k in t)
    s = sum(1 for k in KEYWORDS["bear"] if k in t)
    if b > s: return "bullish"
    if s > b: return "bearish"
    return "mixed / unclear"

def rule_analysis(title, summary, markets):
    text = f"{title} {summary}"
    impact = classify_impact(text)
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
        "impact": impact, "sentiment": sent,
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

let allNews = [];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function time(s) {
  if (!s) return "Time not provided";
  const d = new Date(s);
  return isNaN(d) ? "Time not provided" : d.toLocaleString("en-AU", {timeZone:"Australia/Sydney", dateStyle:"medium", timeStyle:"short"}) + " Sydney";
}
function render() {
  const q = document.getElementById("search").value.toLowerCase();
  const m = document.getElementById("market").value;
  const imp = document.getElementById("impact").value;
  const biasFilter = document.getElementById("sentiment").value;
  const rows = allNews.filter(x => {
    const bias = String(x.sentiment || "Neutral").toLowerCase();
    return (!m || (x.markets || []).includes(m)) &&
      (!imp || x.impact === imp) &&
      (!biasFilter || bias === biasFilter) &&
      (!q || (x.title + " " + x.summary + " " + x.source).toLowerCase().includes(q));
  });
  document.getElementById("news").innerHTML = rows.length ? rows.map(x => {
    const score = Number(x.impact_score || 0);
    const sources = x.sources || [x.source || "Unknown"];
    const bias = String(x.sentiment || "Neutral").toLowerCase();
    const biasClass = ["bullish", "bearish", "neutral"].includes(bias) ? bias : "neutral";
    const biasLabel = biasClass.charAt(0).toUpperCase() + biasClass.slice(1);
    return \`<article class="story">
      <div class="storytop"><div><h3>\${esc(x.title)}</h3><div class="meta">\${esc(sources.join(" · "))} · \${time(x.published || x.fetched)}</div></div>
      <div class="story-badges"><span class="pill \${esc(x.impact)}">\${esc(x.impact)} impact\${score ? \` · \${score}/100\` : ""}</span>
      <span class="sentiment-pill sentiment-\${biasClass}">\${biasLabel}</span></div></div>
      \${score ? \`<div class="impact-track"><span style="width:\${Math.max(0, Math.min(100, score))}%"></span></div>\` : ""}
      <p>\${esc(x.summary || "No publisher summary supplied.")}</p>
      <div class="tags">\${(x.markets || []).map(v => \`#\${esc(v)}\`).join(" · ")} · <span class="sentiment-note">\${esc(x.sentiment_reason || "No clear directional bias detected.")}</span>\${sources.length > 1 ? \` · Reported by \${sources.length} sources\` : ""}</div>
      <div class="analysis">\${esc(x.analysis || "")}</div>
      <p><a class="source" href="\${esc(x.url)}" target="_blank" rel="noopener">Read original source ↗</a>\${(x.source_links || []).length > 1 ? \` · <span class="meta">\${(x.source_links || []).length} source links retained</span>\` : ""}</p>
    </article>\`;
  }).join("") : '<p class="muted">No matching stories yet. Try another filter.</p>';
}
async function refresh(showMessage = false) {
  try {
    const [news, status, events] = await Promise.all([
      fetch("data/news.json?ts=" + Date.now()).then(r => { if (!r.ok) throw Error("news"); return r.json(); }),
      fetch("data/status.json?ts=" + Date.now()).then(r => r.ok ? r.json() : {feeds:[]}),
      fetch("data/events.json").then(r => r.json())
    ]);
    allNews = news.articles || [];
    render();
    document.getElementById("clock").textContent = time(news.last_updated);
    document.getElementById("updated").textContent = "Last successful collection: " + time(news.last_updated) + " · Automatic checks approximately every 15 minutes";
    document.getElementById("events").innerHTML = events.map(x => \`<div class="event"><span class="pill \${esc(x.importance)}">\${esc(x.importance)} importance</span><strong>\${esc(x.name)}</strong><div class="meta">\${esc(x.market)} · \${esc(x.schedule)}</div><p>\${esc(x.notes)}</p><a href="\${esc(x.source)}" target="_blank" rel="noopener">Official / reference calendar ↗</a></div>\`).join("");
    const feeds = status.feeds || [];
    document.getElementById("status").innerHTML = \`<span>Collection: scheduled cloud job</span><span>Telegram: configured through private repository secrets</span><span>Last check: \${esc(time(status.last_checked))}</span><span>Timezone: Sydney</span>\`;
    document.getElementById("sources-list").innerHTML = feeds.map(x => \`<div class="source-row"><span>\${esc(x.name)}</span><span>\${esc(x.status)} · \${Number(x.new_articles || 0)} new</span></div>\`).join("") || '<p class="muted">Source status will appear after the first workflow run.</p>';
    if (showMessage) {
      const b = document.querySelector("button");
      b.textContent = "Dashboard reloaded";
      setTimeout(() => b.textContent = "Reload dashboard", 1800);
    }
  } catch (e) {
    document.getElementById("news").innerHTML = '<p class="muted">No published news data yet. Run the GitHub Actions workflow once, then reload this page.</p>';
  }
}
refresh();

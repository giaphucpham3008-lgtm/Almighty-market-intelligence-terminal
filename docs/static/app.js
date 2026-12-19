let allNews = [];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const MARKET_TZ = "Australia/Sydney";
function time(s) {
  if (!s) return "Time not provided";
  const d = new Date(s);
  return isNaN(d) ? "Time not provided" : d.toLocaleString("en-AU", {timeZone:MARKET_TZ,dateStyle:"medium",timeStyle:"short"}) + " Sydney";
}
function calendarTime(event) {
  if (!event.date) return event.all_day ? "All day" : "Time TBA";
  const d = new Date(event.date);
  if (isNaN(d)) return event.all_day ? "All day" : "Time TBA";
  if (event.all_day) {
    return d.toLocaleDateString("en-AU", {timeZone:MARKET_TZ,weekday:"short",day:"numeric",month:"short"}) + " · All day";
  }
  return d.toLocaleString("en-AU", {timeZone:MARKET_TZ,weekday:"short",day:"numeric",month:"short",hour:"2-digit",minute:"2-digit"}) + " Sydney";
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
      <p><a class="source" href="\${esc(x.url)}" target="_blank" rel="noopener">Read original source ↗</a></p>
    </article>\`;
  }).join("") : '<p class="muted">No matching stories yet. Try another filter.</p>';
}
function renderCalendar(calendar) {
  const events = calendar.events || [];
  const range = calendar.week_start && calendar.week_end
    ? new Date(calendar.week_start + "T12:00:00Z").toLocaleDateString("en-AU",{day:"numeric",month:"short"}) + " – " +
      new Date(calendar.week_end + "T12:00:00Z").toLocaleDateString("en-AU",{day:"numeric",month:"short",year:"numeric"})
    : "Upcoming week";
  document.getElementById("calendar-period").textContent = range;
  const updated = calendar.last_updated ? time(calendar.last_updated) : "Not yet updated";
  const status = calendar.source_status || "Weekly schedule";
  document.getElementById("calendar-updated").textContent =
    "Updated: " + updated + " · Times shown in Australia/Sydney · " + status +
    " · Release times can be revised by the publisher.";
  document.getElementById("week-events").innerHTML = events.length ? events.map(event => {
    const impact = String(event.impact || "medium").toLowerCase();
    const markets = (event.markets || []).map(m => "#" + esc(m)).join(" ");
    const extras = [];
    if (event.forecast) extras.push("Forecast: " + esc(event.forecast));
    if (event.previous) extras.push("Previous: " + esc(event.previous));
    return \`<article class="week-event">
      <div class="week-event-top"><span class="pill \${impact}">\${esc(impact)} importance</span><span class="week-event-time">\${calendarTime(event)}</span></div>
      <h3>\${esc(event.title)}</h3>
      <div class="meta">\${esc(event.country || event.currency || "Market event")} · \${markets}</div>
      \${event.notes ? \`<p>\${esc(event.notes)}</p>\` : ""}
      \${extras.length ? \`<div class="week-event-data">\${extras.join(" · ")}</div>\` : ""}
      \${event.source ? \`<p><a class="source" href="\${esc(event.source)}" target="_blank" rel="noopener">Source / release details ↗</a></p>\` : ""}
    </article>\`;
  }).join("") : '<p class="muted">No high- or medium-impact events are currently listed for this week. Check the source calendar for last-minute changes.</p>';
}
async function refresh(showMessage = false) {
  try {
    const [news, status, events, weeklyCalendar] = await Promise.all([
      fetch("data/news.json?ts=" + Date.now()).then(r => { if (!r.ok) throw Error("news"); return r.json(); }),
      fetch("data/status.json?ts=" + Date.now()).then(r => r.ok ? r.json() : {feeds:[]}),
      fetch("data/events.json").then(r => r.json()),
      fetch("data/calendar.json?ts=" + Date.now()).then(r => r.ok ? r.json() : {events:[]})
    ]);
    allNews = news.articles || [];
    render();
    renderCalendar(weeklyCalendar);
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

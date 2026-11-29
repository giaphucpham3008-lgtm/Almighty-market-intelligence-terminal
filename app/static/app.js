let allNews=[];
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function time(s){if(!s)return "Time not provided";let d=new Date(s);return isNaN(d)?"Time not provided":d.toLocaleString("en-AU",{timeZone:"Australia/Sydney",dateStyle:"medium",timeStyle:"short"})+" Sydney";}
function render(){
 const q=document.getElementById("search").value.toLowerCase(), m=document.getElementById("market").value, imp=document.getElementById("impact").value;
 const rows=allNews.filter(x=>(!m||x.markets.includes(m))&&(!imp||x.impact===imp)&&(!q||(x.title+" "+x.summary+" "+x.source).toLowerCase().includes(q)));
 document.getElementById("news").innerHTML=rows.length?rows.map(x=>`<article class="story"><div class="storytop"><div><h3>${esc(x.title)}</h3><div class="meta">${esc(x.source)} · ${time(x.published||x.fetched)}</div></div><span class="pill ${esc(x.impact)}">${esc(x.impact)} impact</span></div><p>${esc(x.summary||"No publisher summary supplied.")}</p><div class="tags">${x.markets.map(v=>`#${esc(v)}`).join(" · ")} · <span class="sentiment">Sentiment: ${esc(x.sentiment)}</span></div><div class="analysis">${esc(x.analysis)}</div><p><a class="source" href="${esc(x.url)}" target="_blank" rel="noopener">Read original source ↗</a></p></article>`).join(""):'<p class="muted">No matching stories yet. Try another filter or refresh.</p>';
}
async function refresh(force=false){
 if(force){let b=document.querySelector("button");b.disabled=true;b.textContent="Checking…";try{await fetch("/api/collect",{method:"POST"})}catch(e){}b.disabled=false;b.textContent="Refresh feeds";}
 try{allNews=await (await fetch("/api/news?limit=250"+(document.getElementById("market").value?"&market="+document.getElementById("market").value:"")+(document.getElementById("impact").value?"&impact="+document.getElementById("impact").value:""))).json();render()}catch(e){document.getElementById("news").textContent="Could not load local API."}
}
async function load(){
 try{let e=await (await fetch("/api/events")).json();document.getElementById("events").innerHTML=e.map(x=>`<div class="event"><span class="pill ${esc(x.importance)}">${esc(x.importance)} importance</span><strong>${esc(x.name)}</strong><div class="meta">${esc(x.market)} · ${esc(x.schedule)}</div><p>${esc(x.notes)}</p><a href="${esc(x.source)}" target="_blank" rel="noopener">Official / reference calendar ↗</a></div>`).join("");
 let [s,f]=await Promise.all([fetch("/api/status").then(r=>r.json()),fetch("/api/sources").then(r=>r.json())]);
 document.getElementById("clock").textContent=time(s.now_sydney);
 document.getElementById("status").innerHTML=`<span>Telegram: ${s.telegram_configured?"Configured":"Not configured"}</span><span>Local AI: ${s.ollama_enabled?"Enabled":"Rule-based fallback"}</span><span>Poll interval: ${s.poll_seconds}s</span><span>Timezone: Sydney</span>`;
 let states=Object.fromEntries(f.status.map(x=>[x.name,x]));document.getElementById("sources-list").innerHTML=f.configured.map(x=>{let z=states[x.name];return `<div class="source-row"><span>${esc(x.name)}</span><span>${z?esc(z.status):"Waiting for first poll"}</span></div>`}).join("");
 }catch(e){}
 await refresh();
}
load();setInterval(()=>refresh(),20000);setInterval(load,120000);

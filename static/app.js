const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
let mode = "text", lastResult = null, lastBatch = [];

const SAMPLES = {
  fake: "SHOCKING!!! Doctors HATE this one weird trick that cures every disease overnight, and the government is trying to ban it! Anonymous sources claim the whole world is being lied to. Share this NOW before they delete it!!!",
  real: "The central bank said on Wednesday it will keep interest rates unchanged at its next meeting, citing inflation of 4.2 percent. Economists surveyed by Reuters had expected the decision, and officials said a full statement would be published on the official website."
};

const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// ---- tabs & theme
$$(".tab").forEach(b => b.onclick = () => {
  $$(".tab").forEach(x => x.classList.toggle("active", x === b));
  $$(".panel").forEach(p => p.classList.toggle("active", p.id === b.dataset.tab));
  if (b.dataset.tab === "dashboard") loadMetrics();
  if (b.dataset.tab === "history") loadHistory();
});
$("#themeBtn").onclick = () => {
  document.body.classList.toggle("light");
  const light = document.body.classList.contains("light");
  $("#themeBtn").textContent = light ? "☀" : "☾";
  localStorage.setItem("tl-theme", light ? "light" : "dark");
};
if (localStorage.getItem("tl-theme") === "light") { document.body.classList.add("light"); $("#themeBtn").textContent = "☀"; }

// ---- input mode
$$(".seg-btn").forEach(b => b.onclick = () => {
  mode = b.dataset.mode;
  $$(".seg-btn").forEach(x => x.classList.toggle("active", x === b));
  $("#newsText").classList.toggle("hidden", mode !== "text");
  $("#newsUrl").classList.toggle("hidden", mode !== "url");
});
$("#newsText").oninput = e => {
  const n = e.target.value.trim().split(/\s+/).filter(Boolean).length;
  $("#counter").textContent = n + " word" + (n === 1 ? "" : "s");
};
$$(".chip").forEach(c => c.onclick = () => {
  $$(".seg-btn")[0].click();
  $("#newsText").value = SAMPLES[c.dataset.s];
  $("#newsText").dispatchEvent(new Event("input"));
});
$("#clearBtn").onclick = () => {
  $("#newsText").value = ""; $("#newsUrl").value = ""; $("#counter").textContent = "0 words";
  $("#error").classList.add("hidden"); $("#details").classList.add("hidden");
  $("#resultBody").classList.add("hidden"); $("#placeholder").classList.remove("hidden");
};

// ---- analyze
$("#analyzeBtn").onclick = async () => {
  const btn = $("#analyzeBtn"), err = $("#error");
  err.classList.add("hidden");
  const body = mode === "text" ? { text: $("#newsText").value } : { url: $("#newsUrl").value };
  btn.disabled = true; btn.textContent = "Analyzing…";
  try {
    const r = await fetch("/api/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || "Something went wrong");
    lastResult = d; render(d);
  } catch (e) { err.textContent = e.message; err.classList.remove("hidden"); }
  btn.disabled = false; btn.textContent = "Analyze ➜";
};

function render(d) {
  $("#placeholder").classList.add("hidden");
  $("#resultBody").classList.remove("hidden");
  $("#details").classList.remove("hidden");

  const v = $("#verdict");
  v.textContent = d.verdict === "FAKE" ? "⚠ LIKELY FAKE" : d.verdict === "REAL" ? "✔ LIKELY REAL" : "? UNCERTAIN";
  v.className = "badge " + d.verdict;

  const arc = $("#gArc"), color = d.credibility >= 65 ? "var(--good)" : d.credibility >= 40 ? "var(--warn)" : "var(--bad)";
  arc.style.stroke = color;
  arc.style.strokeDashoffset = 251;
  requestAnimationFrame(() => arc.style.strokeDashoffset = 251 - 251 * d.credibility / 100);
  countUp($("#credNum"), d.credibility);

  $("#fakeBar").style.width = d.fake_prob + "%"; $("#realBar").style.width = d.real_prob + "%";
  $("#fakePct").textContent = d.fake_prob + "%"; $("#realPct").textContent = d.real_prob + "%";

  $("#signals").innerHTML = d.signals.map(s =>
    `<li><i class="dot ${s.status}"></i><div><b>${esc(s.name)}</b><span>${esc(s.detail)}</span></div></li>`).join("");
  $("#fakeWords").innerHTML = d.fake_words.length ? d.fake_words.map(w => `<span class="pill f">${esc(w.word)}</span>`).join("") : '<span class="muted small">None found</span>';
  $("#realWords").innerHTML = d.real_words.length ? d.real_words.map(w => `<span class="pill r">${esc(w.word)}</span>`).join("") : '<span class="muted small">None found</span>';

  let html = esc(d.text_preview);
  d.highlight.forEach(w => {
    const parts = w.split(" ").map(p => p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    html = html.replace(new RegExp("\\b(" + parts.join("\\s+") + ")\\b", "gi"), "<mark>$1</mark>");
  });
  $("#highlighted").innerHTML = html;
  $("#resultCard").scrollIntoView({ behavior: "smooth", block: "center" });
}
function countUp(el, to) {
  let n = 0; const step = Math.max(1, Math.round(to / 40));
  const t = setInterval(() => { n = Math.min(to, n + step); el.textContent = n; if (n >= to) clearInterval(t); }, 25);
}
$("#copyBtn").onclick = () => {
  if (!lastResult) return;
  const d = lastResult;
  const txt = `TruthLens Report\nVerdict: ${d.verdict}\nFake probability: ${d.fake_prob}%\nCredibility score: ${d.credibility}/100\n` +
    d.signals.map(s => `- ${s.name}: ${s.detail}`).join("\n");
  navigator.clipboard.writeText(txt); $("#copyBtn").textContent = "Copied ✔";
  setTimeout(() => $("#copyBtn").textContent = "Copy report", 1500);
};

// ---- batch
$("#batchBtn").onclick = async () => {
  const texts = $("#batchText").value.split("\n").map(s => s.trim()).filter(Boolean);
  if (!texts.length) return;
  $("#batchBtn").textContent = "Working…";
  const r = await fetch("/api/batch", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ texts }) });
  const d = await r.json(); lastBatch = d.results;
  $("#batchTable tbody").innerHTML = d.results.map(x =>
    `<tr><td>${esc(x.snippet)}</td><td><span class="v ${x.verdict}">${x.verdict}</span></td><td>${x.fake_prob}%</td><td>${x.credibility}</td></tr>`).join("")
    || `<tr><td colspan="4" class="muted">Each line needs at least 5 words.</td></tr>`;
  $("#batchBtn").textContent = "Analyze all";
};
$("#batchCsv").onclick = () => {
  if (!lastBatch.length) return;
  const csv = "text,verdict,fake_prob,credibility\n" + lastBatch.map(x => `"${x.snippet.replace(/"/g, '""')}",${x.verdict},${x.fake_prob},${x.credibility}`).join("\n");
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
  a.download = "truthlens_batch.csv"; a.click();
};

// ---- dashboard
async function loadMetrics() {
  const m = await (await fetch("/api/metrics")).json();
  const dep = m.models.find(x => x.name === m.deployed_model) || m.models[0];
  const used = Object.values(m.usage).reduce((a, b) => a + b, 0);
  $("#statCards").innerHTML = [
    ["Accuracy", dep.accuracy + "%"], ["F1 score", dep.f1 + "%"],
    ["Training samples", m.train_size.toLocaleString()], ["Articles checked", used]
  ].map(([k, v]) => `<div class="stat"><small>${k}</small><div>${v}</div></div>`).join("");
  $("#leaderboard").innerHTML = m.models.map(x =>
    `<div class="lb-row"><span>${x.name}${x.name === m.deployed_model ? " ★" : ""}</span><div class="bar"><i class="real" style="width:${x.accuracy}%"></i></div><b>${x.accuracy}%</b></div>`).join("") +
    `<p class="muted small">★ = model used by the web app (interpretable + gives probabilities).</p>`;
  const [[tn, fp], [fn, tp]] = m.confusion_matrix;
  $("#cm").innerHTML = `<span></span><span>Pred. REAL</span><span>Pred. FAKE</span>
    <span>Actual REAL</span><div class="cell ok">${tn}</div><div class="cell no">${fp}</div>
    <span>Actual FAKE</span><div class="cell no">${fn}</div><div class="cell ok">${tp}</div>`;
  const demo = m.dataset.startsWith("Built-in");
  $("#datasetNotice").innerHTML = `<b>Dataset:</b> ${m.dataset} (${m.samples.toLocaleString()} articles, ${m.fake_ratio}% fake).` +
    (demo ? ` <br><b>Note:</b> the built-in demo set is small and synthetic, so scores near 100% are expected and do <u>not</u> reflect real-world accuracy. Add the Kaggle <i>Fake.csv</i> and <i>True.csv</i> files to the <code>data/</code> folder and run <code>python train_model.py</code> for a realistic model.` : "");
}

// ---- history
async function loadHistory() {
  const rows = await (await fetch("/api/history")).json();
  $("#histEmpty").classList.toggle("hidden", rows.length > 0);
  $("#histTable tbody").innerHTML = rows.map(r =>
    `<tr><td>${esc(r.created)}</td><td>${esc(r.snippet)}</td><td><span class="v ${r.verdict}">${r.verdict}</span></td><td>${r.fake_prob}%</td></tr>`).join("");
}
$("#clearHistory").onclick = async () => { await fetch("/api/history", { method: "DELETE" }); loadHistory(); };

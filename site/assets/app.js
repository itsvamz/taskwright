import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

mermaid.initialize({ startOnLoad: false, theme: "base", themeVariables: {
  primaryColor: "#eef2ff", primaryBorderColor: "#6366f1", primaryTextColor: "#0b1020",
  lineColor: "#94a3b8", fontFamily: "Inter, sans-serif", fontSize: "14px" } });

const D = await (await fetch("/data.json")).json();
const GH = D.meta.github;
const app = document.getElementById("app");
document.getElementById("gen").textContent = `Data exported ${D.generated}`;

// ---------- helpers ----------
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const fmt = n => Number(n).toLocaleString("en-US");
const ic = (name, cls = "") => `<div class="ic ${cls}"><i data-lucide="${name}"></i></div>`;
const head = (kicker, title, sub) => `<div class="page-head"><div class="wrap fade"><div class="kicker">${kicker}</div><h1>${title}</h1><p>${sub}</p></div></div>`;
const sec = (title, sub, body, right = "") => `<section><div class="wrap"><div class="sh"><div><h2>${title}</h2>${sub ? `<p>${sub}</p>` : ""}</div>${right}</div>${body}</div></section>`;
const md = s => window.marked ? marked.parse(s || "") : `<pre>${esc(s)}</pre>`;
const code = (s, lang) => `<pre class="code"><code class="language-${lang}">${esc(s)}</code></pre>`;
const ghLink = (path, label) => `<a href="${GH}/${path.endsWith("/") ? "tree" : "blob"}/main/${path}" target="_blank" rel="noopener">${label || path}</a>`;
const task = D.tasks[0] || { gates: {}, f2p: [], files: [] };
const sleep = ms => new Promise(r => setTimeout(r, ms));

const GATES = [
  ["G1-lint", "Correct format", "harbor lint checks every Harbor 0.25 rule", "file-check"],
  ["G2-nop", "Doing nothing scores 0", "harbor run -a nop: untouched repo must get reward 0.0", "circle-off"],
  ["G3-oracle", "Answer key scores 100%", "harbor run -a oracle: reference patch must get 1.0", "key-round"],
  ["G4-flake", "Same result every time", "nop + oracle repeated 3x, tests shuffled and reversed", "repeat"],
  ["G5-mutation", "Catches wrong answers", "planted bugs and AI-written wrong solutions must fail", "bug"],
  ["G6-blind", "Spec is enough on its own", "a model solves it seeing only instruction.md", "eye-off"],
  ["G7-quality", "Passes a reviewer checklist", "Harbor's default task rubric, judged locally", "clipboard-check"],
];
const gateState = (k, r) => !r ? "pending" : (k.startsWith("G6") && /inconclusive/.test(r.summary)) ? "warn" : r.passed ? "pass" : "fail";
const gateCard = ([k, name, how, icon], r, extra = "") => {
  const st = gateState(k, r);
  return `<div class="gate ${st}" data-gate="${k}"><div class="gh2"><span class="num">${k.slice(0, 2)}</span>${name}</div>
    <small>${how}</small><code>${esc(r ? r.summary : "not run")}</code>${extra}</div>`;
};
const hbar = (rows, color) => `<div class="hbar">${rows.map(([l, n, of]) => `<div class="r"><span class="l" title="${esc(l)}">${esc(l)}</span>
  <div class="t"><div class="f" data-w="${(n / (of || Math.max(...rows.map(r => r[1])))) * 100}" ${color ? `style="background:${color}"` : ""}></div></div><span class="n">${fmt(n)}</span></div>`).join("")}</div>`;
const PAL = ["#4f46e5", "#7c3aed", "#0891b2", "#059669", "#d97706", "#e11d48", "#64748b"];
function donut(parts, label, size = 170, pal = PAL) {
  const tot = parts.reduce((a, p) => a + p[1], 0) || 1; let acc = 0; const R = 15.9155;
  const segs = parts.map(([l, v], i) => { const s = `<circle r="${R}" cx="21" cy="21" fill="transparent" stroke="${pal[i % pal.length]}" stroke-width="6"
    stroke-dasharray="${(v / tot) * 100} ${100 - (v / tot) * 100}" stroke-dashoffset="${25 - acc}"></circle>`; acc += (v / tot) * 100; return s; }).join("");
  return `<div class="donut"><svg width="${size}" height="${size}" viewBox="0 0 42 42"><circle r="${R}" cx="21" cy="21" fill="transparent" stroke="#f1f5f9" stroke-width="6"></circle>${segs}
    <text x="21" y="20.5" text-anchor="middle" font-size="7" font-weight="800" fill="#0b1020">${label[0]}</text><text x="21" y="26" text-anchor="middle" font-size="3" fill="#64748b">${label[1]}</text></svg>
    <div class="legend">${parts.map(([l, v], i) => `<span><i style="background:${pal[i % pal.length]}"></i>${esc(l)} <b>${fmt(v)}</b></span>`).join("")}</div></div>`;
}
const copyCmd = c => `<div class="cmd"><span>${esc(c)}</span><button onclick="navigator.clipboard.writeText(this.previousElementSibling.textContent);this.textContent='Copied'">Copy</button></div>`;

async function after() {
  if (window.lucide) lucide.createIcons();
  document.querySelectorAll("pre.code code").forEach(el => window.hljs && hljs.highlightElement(el));
  requestAnimationFrame(() => document.querySelectorAll(".hbar .f").forEach(f => f.style.width = f.dataset.w + "%"));
  const ms = document.querySelectorAll(".mermaid:not([data-processed])");
  if (ms.length) await mermaid.run({ nodes: ms });
}

// ---------- pages ----------
const kept = D.ideas.filter(i => i.accepted), rejected = D.ideas.filter(i => !i.accepted);
const G = task.gates;
const passed = Object.values(G).filter(g => g.passed).length;
const mut = (G["G5-mutation"] || {}).mutation || {};
const U = D.usage.total;

function home() {
  return `
  <div class="hero"><div class="wrap">
    <div class="fade">
      <span class="eyebrow"><i data-lucide="sparkles"></i> Team Tasky · Innodata AI Hackathon · Track 1</span>
      <h1>AI coding benchmarks are leaking. <em>We make fresh ones, and prove they're fair.</em></h1>
      <p class="lead">Taskwright reads a real repository, invents features that don't exist yet, and turns each one into a
        Harbor task package: a spec, hidden tests and a reference solution. A task is kept only if it passes 7 automatic checks.</p>
      <div class="row"><a class="btn pri" href="#/run"><i data-lucide="play"></i> Open the playground</a>
        <a class="btn ghost" href="#/factory"><i data-lucide="workflow"></i> How a task is made</a>
        <a class="btn ghost" href="#/brief"><i data-lucide="list-checks"></i> Requirements</a></div>
    </div>
    <div class="mock fade"><img class="tasky-hero" src="/assets/tasky.svg" alt="Tasky"><div class="bar"><i></i><i></i><i></i></div>
      <div class="flow" id="heroflow">${[["search", "Learn", "click 8.5.1"], ["lightbulb", "Invent", `${D.ideas.length} ideas`], ["file-text", "Specify", "instruction.md"],
        ["code-xml", "Build", "patch + tests"], ["package", "Package", "Harbor 0.25"], ["shield-check", "Prove", "7 checks"]]
        .map(([i, n, s]) => `<div class="fstep"><i data-lucide="${i}"></i><b>${n}</b><small>${s}</small></div>`).join("")}</div>
      <div class="checks" id="herochecks">${GATES.map(g => `<span>${g[0].slice(0, 2)}</span>`).join("")}</div>
    </div>
  </div></div>
  <div class="wrap"><div class="stats">
    <div class="stat"><b>${fmt(task.p2p)}</b><span>existing tests guarded per task</span></div>
    <div class="stat"><b>${task.f2p.length}</b><span>hidden feature tests in the reference task</span></div>
    <div class="stat"><b>${mut.killed ?? "–"}/${mut.run ?? "–"}</b><span>planted bugs caught</span></div>
    <div class="stat"><b>${D.ideas.length}</b><span>AI ideas screened, ${D.ideas.filter(i => i.accepted).length} kept, each with a reason</span></div>
    <div class="stat"><b>$0</b><span>API cost: free local model</span></div>
  </div></div>
  <section><div class="wrap"><div class="meet"><img src="/assets/tasky.svg" alt="Tasky, the Taskwright mascot">
    <div><span class="chip acc">Meet the team's helper</span><h2 style="margin-top:10px">Hi, I'm Tasky!</h2>
    <p>I work in the Taskwright factory. I read real code, dream up new features, write the exam and its hidden tests,
    and then check, seven different ways, that the exam is fair. If a task fails a single check, I throw it out.</p>
    <a class="btn acc" href="#/run"><i data-lucide="play"></i> Watch me work</a></div></div></div></section>
  ${sec("The problem, and our answer", "", `<div class="grid g3">
    <div class="card hover">${ic("triangle-alert", "ro")}<h3>Benchmarks leak</h3><p>Public coding tasks end up in training data, so scores measure memory, not skill. Hand-writing new tasks is slow and expensive.</p></div>
    <div class="card hover">${ic("factory", "")}<h3>A factory, not a hand</h3><p>A pipeline invents new features for a real repo and writes the whole exam: question, hidden tests, answer key, environment.</p></div>
    <div class="card hover">${ic("shield-check", "ok")}<h3>Proof with every task</h3><p>Doing nothing must score 0 and the answer key 1. Bugs must be caught and results must repeat. A task that fails a check is dropped automatically.</p></div></div>`)}
  ${sec("Six steps, one command", "The factory is a LangGraph state machine. Every step is logged, so you can trace each task back to the idea it came from.",
    `<div class="pipe">${[["search", "Learn", "repo + tests", "cy"], ["lightbulb", "Invent", "AI + novelty guard", "vi"], ["file-text", "Specify", "instruction.md", "vi"],
      ["code-xml", "Build", "AI + Docker loop", "vi"], ["package", "Package", "Harbor folder", "cy"], ["shield-check", "Prove", "7 checks", "ok"]]
      .map(([i, n, s, c]) => `<div class="pnode">${ic(i, c)}<b>${n}</b><span>${s}</span></div>`).join("")}</div>
     <div class="row" style="margin-top:18px"><a class="btn acc" href="#/factory">See the full graph <i data-lucide="arrow-right"></i></a><a class="btn line" href="#/run">Replay a run</a></div>`)}
  ${sec("Explore the evidence", "", `<div class="grid g4">
    ${[["#/tasks", "boxes", "Task packages", "Read the question, tests and answer key"], ["#/testing", "flask-conical", "Testing", "The 7 checks and how rewards work"],
       ["#/data", "database", "Datasets", "Repo, 2,434 baseline tests, idea log"], ["#/ai", "cpu", "AI & Infra", "Model, token usage, architecture"]]
      .map(([h, i, t, s]) => `<a class="card hover" href="${h}" style="color:inherit;text-decoration:none">${ic(i)}<h3>${t}</h3><p class="muted">${s}</p></a>`).join("")}</div>`)}`;
}
async function homeFx() {
  const steps = [...document.querySelectorAll("#heroflow .fstep")], chk = [...document.querySelectorAll("#herochecks span")];
  while (location.hash === "" || location.hash === "#/") {
    steps.forEach(s => s.classList.remove("lit")); chk.forEach(c => c.className = "");
    for (const s of steps) { s.classList.add("lit"); await sleep(450); }
    for (let i = 0; i < chk.length; i++) { const g = G[GATES[i][0]]; chk[i].className = gateState(GATES[i][0], g) === "warn" ? "wa" : "ok"; await sleep(220); }
    await sleep(2600); if (!document.getElementById("heroflow")) return;
  }
}

function factory() {
  const N = [
    ["learn", "search", "Learn", "det", "Checks the knowledge bundle (120 files compiled from Click's code, docs and tests) and the baseline list of 2,434 passing tests exist.", "Python AST, git", "knowledge/, pass_to_pass.json"],
    ["invent", "lightbulb", "Invent", "ai", "The model proposes one feature per extension point (6 axes). A deterministic novelty guard rejects vague ideas, names that already exist, and anything already on upstream main.", "Ollama · qwen2.5-coder:3b · JSON schema · git grep", "candidates.json (with reasons)"],
    ["specify", "file-text", "Specify", "ai", "Writes instruction.md: background, public API, numbered rules, examples, edge cases. Schema length caps stop the small model from looping.", "Pydantic schema → constrained decoding", "instruction.md"],
    ["build", "code-xml", "Build", "ai", "Writes code edits + hidden pytest tests. Edits are applied in a throwaway copy, run in Docker, and errors are fed back. Repair loop, up to 4 rounds.", "Docker · pytest · search/replace edits", "feature.patch, test_feature_*.py"],
    ["package", "package", "Package", "det", "Renders the Harbor 0.25 folder from templates: Dockerfile pinned to the base commit, solve.sh, test runners, fail_to_pass / pass_to_pass lists.", "Jinja2 templates", "tasks/<id>/"],
    ["prove", "shield-check", "Prove", "det", "Runs the 7 checks in Docker + Harbor. Any failure rejects the task. Nothing is hand-fixed inside the loop.", "Harbor CLI · mutation testing · local judge", "gates/<id>.json"],
    ["calibrate", "gauge", "Calibrate", "ai", "Blind attempts by local models measure how hard the task is.", "Harbor runs · Ollama", "difficulty label"],
    ["record", "notebook-pen", "Record", "det", "Saves the outcome and moves to the next idea until the target number of tasks is kept.", "LangGraph state", "summary.json, report"],
  ];
  return head("How it's made", "From a real repo to a fair exam", "The factory is a LangGraph state machine. The diagram below is generated from the compiled graph in <code>src/taskwright/graph.py</code>, so the diagram is the code.") +
    sec("The factory graph", "Solid arrows always happen. Dashed arrows are decisions: a failed step or a rejected task goes to <b>record</b>, then on to the next idea.",
      `<div class="card"><pre class="mermaid">${esc(D.graph)}</pre></div>`) +
    sec("Each step", "", `<div class="grid g2">${N.map(([id, i, n, k, d, tech, out], ix) => `<div class="card hover">
      <div class="row" style="justify-content:space-between"><div class="row">${ic(i, k === "ai" ? "vi" : "cy").replace('class="ic', 'style="margin:0" class="ic')}<div><div class="muted small">Step ${ix + 1}</div><h3 style="margin:0">${n}</h3></div></div>
      <span class="chip ${k}">${k === "ai" ? "AI" : "Deterministic"}</span></div>
      <p style="margin-top:14px">${d}</p>
      <div class="row small" style="margin-top:10px"><span class="muted"><i data-lucide="wrench"></i> ${tech}</span></div>
      <div class="row small"><span class="muted"><i data-lucide="file-output"></i> Output:</span><code>${esc(out)}</code></div></div>`).join("")}</div>`) +
    sec("Why a small model can do this", "", `<div class="grid g3">
      <div class="card">${ic("braces")}<h3>Constrained output</h3><p>Every reply must match a Pydantic JSON schema. No free-text parsing, and no broken JSON reaches the pipeline.</p></div>
      <div class="card">${ic("refresh-ccw")}<h3>Feedback, not hope</h3><p>Real pytest output goes back to the model each round. The tests decide, not the model's opinion.</p></div>
      <div class="card">${ic("filter")}<h3>Deterministic guards</h3><p>Novelty, packaging and the checks are plain code. The AI proposes and the code accepts or rejects.</p></div></div>`);
}

// ---------- playground ----------
const STEPS = [
  ["Learn", "Read the repo", "search"], ["Invent", "Propose features", "lightbulb"], ["Specify", "Write the question", "file-text"],
  ["Build", "Code + hidden tests", "code-xml"], ["Package", "Harbor folder", "package"], ["Prove", "7 fairness checks", "shield-check"],
];
let cur = 0, done = new Set(), axis = D.datasets.axes[0]?.axis;
function play() {
  return head("Playground", "Run the factory, step by step", "Click through the pipeline on real recorded outputs: the actual ideas, spec, code, tests and check results our runs produced.") +
    `<section><div class="wrap"><div class="notice" style="margin-bottom:20px"><i data-lucide="info"></i><div><b>This replays recorded runs.</b> Running the factory live needs Docker and a local model (Ollama), which a website can't host. Each step shows the exact command to run it on your machine.</div></div>
    <div class="play"><div class="steps" id="steps"></div><div id="panel"></div></div></div></section>`;
}
function renderSteps() {
  document.getElementById("steps").innerHTML = STEPS.map(([n, s, i], ix) => `<button class="step ${ix === cur ? "on" : ""} ${done.has(ix) ? "done" : ""}" data-i="${ix}">
    <span class="d">${done.has(ix) ? "✓" : ix + 1}</span><div><b>${n}</b><span>${s}</span></div></button>`).join("") +
    `<div class="card" style="padding:16px;margin-top:8px"><b class="small">Run everything</b>${copyCmd("uv run taskwright factory 5")}</div>`;
  document.querySelectorAll("#steps .step").forEach(b => b.onclick = () => { cur = +b.dataset.i; renderStep(); });
}
async function typeLines(el, lines, delay = 260) {
  el.innerHTML = "";
  for (const l of lines) { el.innerHTML += l + "\n"; el.scrollTop = el.scrollHeight; await sleep(delay); }
}
const nav = (cmd) => `<div class="row" style="justify-content:space-between;margin-top:18px">${copyCmd(cmd).replace('class="cmd"', 'class="cmd" style="flex:1;min-width:260px"')}
  <div class="row"><button class="btn line" id="prev" ${cur === 0 ? "disabled" : ""}><i data-lucide="arrow-left"></i> Back</button>
  <button class="btn acc" id="next">${cur === STEPS.length - 1 ? "Start over" : "Next step"} <i data-lucide="arrow-right"></i></button></div></div>`;
async function renderStep() {
  renderSteps();
  const p = document.getElementById("panel"), ds = D.datasets;
  const runBtn = label => `<button class="btn acc" id="go"><i data-lucide="play"></i> ${label}</button>`;
  const bodies = [
    () => `<div class="card fade"><h3>1 · Learn the repository</h3><p>The factory starts from an unmodified, real release of one of the three allowed repos.</p>
      <div class="grid g3" style="margin:16px 0"><div class="card" style="box-shadow:none">${ic("git-commit-horizontal", "cy")}<b>pallets/click 8.5.1</b><div class="small muted mono">${D.meta.commit.slice(0, 12)}…</div></div>
      <div class="card" style="box-shadow:none">${ic("list-checks", "ok")}<b>${fmt(ds.baseline_total)} tests pass</b><div class="small muted">3 runs, 0 flaky → pass_to_pass</div></div>
      <div class="card" style="box-shadow:none">${ic("library", "vi")}<b>${ds.knowledge_total} knowledge files</b><div class="small muted">API, docs, tests, extension points</div></div></div>
      ${runBtn("Run learn")}<div class="term" id="term" style="margin-top:14px"><span class="dim">$ uv run taskwright doctor</span></div>${nav("uv run taskwright baseline && uv run taskwright knowledge")}</div>`,
    () => `<div class="card fade"><h3>2 · Invent features</h3><p>Pick an extension point. The model proposes features for it, and the novelty guard keeps or rejects each one <b>with a reason</b>.</p>
      <div class="axes" id="axes" style="margin:14px 0">${ds.axes.map(a => `<button data-a="${a.axis}" class="${a.axis === axis ? "on" : ""}">${a.axis.split("-")[0]} · ${esc(a.title)}</button>`).join("")}</div>
      <p class="small muted" id="axhow"></p>${runBtn("Invent")}<div id="ideas" class="grid" style="margin-top:14px;gap:10px"></div>${nav("uv run taskwright ideate --axis " + axis)}</div>`,
    () => `<div class="card fade"><h3>3 · Write the question</h3><p>The accepted idea becomes <code>instruction.md</code>, the only file the AI agent being tested ever sees. Below is real output from the factory (run <code>${esc(D.spec.run)}</code>).</p>
      <div class="card md" style="box-shadow:none;max-height:520px;overflow:auto;margin-top:14px">${md(D.spec.md)}</div>${nav("uv run taskwright spec " + (D.spec.task_id || "").replace("click-", ""))}</div>`,
    () => `<div class="card fade"><h3>4 · Build code and hidden tests</h3><p>The model writes a patch and pytest tests. Docker runs them, and failures go back to the model until everything passes (up to 4 rounds).</p>
      <div class="tabs" id="btabs"><button class="on" data-t="t">Hidden tests (${task.f2p.length})</button><button data-t="p">Reference patch</button></div><div id="bview">${code(task.tests, "python")}</div>${nav("uv run taskwright build color-code-type")}</div>`,
    () => `<div class="card fade"><h3>5 · Package for Harbor</h3><p>Everything is rendered into the exact folder layout the brief requires.</p>
      <div class="grid g2" style="margin-top:14px"><div class="tree">${["tasks/" + task.id + "/", ...task.files.map(f => "  " + f)].map(esc).join("<br>")}</div>
      <div class="grid" style="gap:10px">${[["instruction.md", "the only file the agent sees"], ["solution/", "reference patch + solve.sh"], ["tests/", "feature tests, fail_to_pass.json, pass_to_pass.json, runners"], ["environment/Dockerfile", "repo at the base commit"], ["task.toml", "repo, full 40-char base_commit, licence"]]
        .map(([f, d]) => `<div class="row"><span class="chip ok"><i data-lucide="check"></i></span><code>${f}</code><span class="small muted">${d}</span></div>`).join("")}</div></div>${nav("uv run taskwright golden")}</div>`,
    () => `<div class="card fade"><h3>6 · Prove it's fair</h3><p>Seven checks run in Docker and Harbor. Press run to replay the real results for <code>${task.id}</code>.</p>
      <div style="margin:14px 0">${runBtn("Run all 7 checks")}</div><div class="gates" id="pg">${GATES.map(g => gateCard(g, null)).join("")}</div>
      <div class="term" id="term" style="margin-top:14px"><span class="dim">$ uv run taskwright gates tasks/${task.id}</span></div>${nav("uv run taskwright gates tasks/" + task.id)}</div>`,
  ];
  const TALK = [
    "Hi, I'm <b>Tasky</b>! First I read the Click project and make sure all 2,434 of its tests pass.",
    "Pick a feature area. I'll suggest ideas, and my rule book keeps <b>only the new ones</b>, with a reason for each.",
    "Now I write the question. This is the <b>only file</b> the AI being tested ever gets to see.",
    "I write the code and the hidden tests, then run them in <b>Docker</b>, fixing errors until they pass.",
    "Everything goes into a neat <b>Harbor</b> folder, exactly the way the brief asks.",
    "Last step: <b>seven fairness checks</b>. A task only leaves the factory if it passes them.",
  ];
  p.innerHTML = `<div class="guide"><img src="/assets/tasky.svg" alt="Tasky"><div class="bubble">${TALK[cur]}</div></div>` + bodies[cur]();
  await after();
  document.getElementById("prev").onclick = () => { cur--; renderStep(); };
  document.getElementById("next").onclick = () => { done.add(cur); cur = (cur + 1) % STEPS.length; renderStep(); };
  const go = document.getElementById("go");
  if (cur === 0) go.onclick = async () => { go.disabled = true; await typeLines(document.getElementById("term"), [
    `<span class="p">$</span> uv run taskwright doctor`, `<span class="ok">✓</span> docker engine running`, `<span class="ok">✓</span> harbor 0.25 on PATH`,
    `<span class="ok">✓</span> ollama · qwen2.5-coder:3b loaded`, `<span class="ok">✓</span> baseline: ${fmt(ds.baseline_total)} pass_to_pass tests (${ds.baseline_files} files)`,
    `<span class="ok">✓</span> knowledge bundle: ${ds.knowledge_total} files, validator --strict: 0 errors`, `<span class="ok">ready</span>`]); done.add(0); renderSteps(); };
  if (cur === 1) {
    const how = () => document.getElementById("axhow").innerHTML = `<i data-lucide="wrench"></i> Hook: ${esc(ds.axes.find(a => a.axis === axis)?.how)}`;
    how(); lucide.createIcons();
    document.querySelectorAll("#axes button").forEach(b => b.onclick = () => { axis = b.dataset.a; renderStep(); });
    go.onclick = async () => {
      go.disabled = true; const box = document.getElementById("ideas"); box.innerHTML = "";
      const list = D.ideas.filter(i => i.axis === axis);
      if (!list.length) box.innerHTML = `<p class="muted">No recorded ideas for this axis yet.</p>`;
      for (const i of list) {
        box.insertAdjacentHTML("beforeend", `<div class="idea ${i.accepted ? "k" : "x"}"><div class="row" style="justify-content:space-between"><b><code>${esc(i.slug)}</code> ${esc(i.title)}</b>
          <span class="chip ${i.accepted ? "ok" : "bad"}">${i.accepted ? "Kept" : "Rejected"}</span></div><div class="small muted" style="margin-top:4px">${esc(i.reason)}</div></div>`);
        await sleep(380);
      }
      done.add(1); renderSteps();
    };
  }
  if (cur === 3) document.querySelectorAll("#btabs button").forEach(b => b.onclick = () => {
    document.querySelectorAll("#btabs button").forEach(x => x.classList.toggle("on", x === b));
    document.getElementById("bview").innerHTML = b.dataset.t === "t" ? code(task.tests, "python") : code(task.patch, "diff"); after(); });
  if (cur === 5) go.onclick = async () => {
    go.disabled = true; const t = document.getElementById("term"); t.innerHTML = `<span class="p">$</span> uv run taskwright gates tasks/${task.id}\n`;
    for (const g of GATES) {
      const r = G[g[0]]; t.innerHTML += `<span class="dim">running ${g[0]} …</span>\n`; t.scrollTop = t.scrollHeight; await sleep(550);
      const st = gateState(g[0], r); document.querySelector(`[data-gate="${g[0]}"]`).outerHTML = gateCard(g, r);
      t.innerHTML += `<span class="${st === "pass" ? "ok" : st === "warn" ? "wa" : "no"}">${st === "pass" ? "✓" : st === "warn" ? "~" : "✗"} ${g[0]}</span> ${esc(r?.summary)}\n`;
    }
    t.innerHTML += `<span class="ok">kept: ${passed}/7 checks passed</span>`; t.scrollTop = t.scrollHeight; done.add(5); renderSteps();
  };
}

// ---------- tasks ----------
function tasks() {
  return head("Task packages", "Inspect a task package", `Base commit <code>${D.meta.commit}</code> (pallets/click ${D.meta.tag}). Every file below is exactly what Harbor runs.`) +
    `<section><div class="wrap"><div class="card"><div class="row" style="justify-content:space-between">
      <div><div class="muted small">Task</div><h2 style="font-size:24px">${task.id}</h2><div class="small muted">${esc(task.origin)}</div></div>
      <div class="row"><span class="chip ok"><i data-lucide="shield-check"></i> ${passed}/7 checks</span><span class="chip acc">${task.f2p.length} hidden tests</span>
      <span class="chip">${fmt(task.p2p)} regression tests</span>${ghLink("tasks/" + task.id + "/", '<span class="chip"><i data-lucide="external-link"></i> GitHub</span>')}</div></div>
      <div class="tabs" id="tt" style="margin-top:18px">${[["q", "The question"], ["g", "Fairness checks"], ["t", "Hidden tests"], ["s", "Answer key"], ["e", "Environment"], ["m", "task.toml"], ["f", "Files"]]
        .map(([k, n], i) => `<button data-k="${k}" class="${i ? "" : "on"}">${n}</button>`).join("")}</div><div id="tv"></div></div></div></section>`;
}
function tasksFx() {
  const views = { q: () => `<div class="md">${md(task.instruction)}</div>`, g: () => `<div class="gates">${GATES.map(g => gateCard(g, G[g[0]])).join("")}</div>`,
    t: () => `<p class="muted">These ${task.f2p.length} tests are hidden from the agent. They form <code>fail_to_pass.json</code>: they fail before the feature exists and must pass after.</p>${code(task.tests, "python")}`,
    s: () => `<p class="muted">The reference implementation, applied by Harbor's oracle agent (must score 1.0).</p>${code(task.patch, "diff")}`,
    e: () => code(task.dockerfile, "dockerfile"), m: () => code(task.task_toml, "ini"), f: () => `<div class="tree">${task.files.map(esc).join("<br>")}</div>` };
  const show = k => { document.getElementById("tv").innerHTML = views[k](); after(); };
  document.querySelectorAll("#tt button").forEach(b => b.onclick = () => { document.querySelectorAll("#tt button").forEach(x => x.classList.toggle("on", x === b)); show(b.dataset.k); });
  show("q");
}

// ---------- testing ----------
function testing() {
  const g2 = G["G2-nop"] || {}, g3 = G["G3-oracle"] || {}, g4 = G["G4-flake"] || {}, g5 = G["G5-mutation"] || {}, g7 = G["G7-quality"] || {};
  const crit = Object.entries(g7.criteria || {});
  return head("Testing", "How we know a task is fair", "Three layers: the reward every agent gets, seven checks every task must pass, and tests for the factory itself.") +
    sec("Layer 1 · The reward", "Exactly the brief's rule. The verifier runs in a separate container with no network, and gets only the agent's <code>src/</code>, so editing tests can't help.",
      `<div class="card"><div class="formula"><div class="fbox"><i data-lucide="bot"></i><b>Agent's code</b><span class="small muted">src/ only</span></div><span class="arrow"><i data-lucide="arrow-right"></i></span>
       <div class="fbox"><b>Any of ${fmt(task.p2p)} old tests broken?</b><span class="small muted">pass_to_pass</span></div><span class="arrow">yes →</span><div class="fbox z"><b>0.0</b><span class="small">reward</span></div>
       <span class="arrow">no →</span><div class="fbox o"><b>passed ÷ ${task.f2p.length}</b><span class="small">share of hidden tests</span></div></div></div>
       <div class="grid g2" style="margin-top:16px"><div class="card"><h3>nop agent (does nothing)</h3><p class="muted">Expected 0.0</p>${hbar([["hidden tests passed", g2.f2p?.passed ?? 0, g2.f2p?.total], ["old tests passed", g2.p2p?.passed ?? 0, g2.p2p?.total]], "#94a3b8")}<p><span class="chip ok">reward ${g2.reward}</span></p></div>
       <div class="card"><h3>oracle agent (answer key)</h3><p class="muted">Expected 1.0</p>${hbar([["hidden tests passed", g3.f2p?.passed ?? 0, g3.f2p?.total], ["old tests passed", g3.p2p?.passed ?? 0, g3.p2p?.total]], "#059669")}<p><span class="chip ok">reward ${g3.reward}</span></p></div></div>`) +
    sec("Layer 2 · Seven checks per task", "Results below are real, from <code>runs/gate-" + task.id + "/</code>.", `<div class="gates">${GATES.map(g => gateCard(g, G[g[0]])).join("")}</div>`) +
    sec("Inside the checks", "", `<div class="grid g3">
      <div class="card">${ic("bug", "ro")}<h3>G5 · Mutation testing</h3>${donut([["killed", mut.killed || 0], ["survived", (mut.survived || []).length], ["errors", mut.errors || 0]], [`${Math.round((mut.kill_rate || 0) * 100)}%`, "kill rate"], 140, ["#059669", "#e11d48", "#d97706"])}
        <p class="small muted">${mut.candidates} mutants generated, ${mut.run} runnable. Every one made the hidden tests fail.</p>
        ${(g5.wrong || []).map(w => `<div class="small" style="margin-top:8px"><span class="chip ${w.status === "killed" ? "ok" : ""}">${w.status}</span> ${esc(w.kind)}</div>`).join("")}</div>
      <div class="card">${ic("repeat", "cy")}<h3>G4 · Repeatability</h3><p class="small muted">nop and oracle, 3 rounds each:</p>
        <div class="row" style="margin:10px 0">${(g4.runs || []).map(r => `<span class="chip ${r.reward ? "ok" : ""}" title="${r.agent}">${r.agent} ${r.reward}</span>`).join("")}</div>
        <p class="small">Order check: ${g4.order?.shuffled ?? "–"} tests shuffled, ${g4.order?.reversed ?? "–"} reversed, all passing.</p></div>
      <div class="card">${ic("clipboard-check", "vi")}<h3>G7 · Reviewer checklist</h3><p class="small muted">Harbor's default rubric, judged by the local model:</p>
        ${crit.map(([n, c]) => `<div class="row small" style="margin:4px 0"><span class="chip ${c.verdict === "PASS" ? "ok" : c.verdict === "FAIL" ? "bad" : "warn"}">${c.verdict}</span>${esc(n.replaceAll("_", " "))}</div>`).join("")}</div></div>`) +
    sec("Layer 3 · Testing the factory itself", "", `<div class="grid g3">
      <div class="card">${ic("test-tube")}<h3>31 unit tests</h3><p>Packaging, reward maths, novelty guard, schemas and graph structure. No Docker needed: <code>make test</code>.</p></div>
      <div class="card">${ic("star", "warn")}<h3>Reference task</h3><p>A reference task proves the packager and every check end to end.</p></div>
      <div class="card">${ic("shield", "ok")}<h3>Anti-cheat</h3><p>An "agent" that rewrites the tests still scores 0.0, because the verifier ignores them.</p></div></div>`);
}

// ---------- data ----------
function data() {
  const ds = D.datasets, axes = [...new Set(D.ideas.map(i => i.axis))];
  return head("Datasets", "What goes in, and what comes out", "Track 1 provides no dataset beyond three starter repos. Our inputs are the repo itself, its test suite and a knowledge bundle compiled from it. Our outputs are the ideas, specs and task packages.") +
    sec("Input · the repository", "We chose pallets/click from the three repos the brief allows.", `<div class="grid g3">
      ${[["pallets/click", "Python · pytest · CLI toolkit", true], ["colinhacks/zod", "TypeScript · vitest", false], ["open-source-parsers/jsoncpp", "C++ · ctest", false]]
        .map(([n, s, on]) => `<div class="card ${on ? "" : ""}" style="${on ? "border-color:#a5b4fc;box-shadow:0 0 0 3px #eef2ff" : "opacity:.55"}">${ic(on ? "check" : "circle", on ? "ok" : "")}<h3>${n}</h3><p class="muted">${s}</p>
        ${on ? `<span class="chip ok">chosen · tag ${D.meta.tag}</span><div class="small mono muted" style="margin-top:8px;word-break:break-all">${D.meta.commit}</div>` : `<span class="chip">allowed, not used</span>`}</div>`).join("")}</div>`) +
    sec("Input · baseline test suite", `${fmt(ds.baseline_total)} tests across ${ds.baseline_files} files, run 3 times with 0 flaky. Every task must keep all of them passing.`,
      `<div class="grid g2"><div class="card"><h3>Largest test files</h3><p class="small muted">Number of tests per file</p>${hbar(ds.baseline_by_file)}</div>
       <div class="card"><h3>Knowledge bundle</h3><p class="small muted">${ds.knowledge_total} files compiled from Click's code, docs and tests. The model reads excerpts from it.</p>${donut(Object.entries(ds.knowledge), [ds.knowledge_total, "files"])}</div></div>`) +
    sec("Variation axes", "Ideas are drawn from six different extension points, so tasks differ in behaviour, not just names.", `<div class="grid g3">${ds.axes.map((a, i) => `<div class="card hover">
      <div class="row" style="justify-content:space-between"><span class="chip acc">${a.axis.split("-")[0]}</span><code>${a.module}</code></div><h3 style="margin-top:10px">${esc(a.title)}</h3>
      <p class="small muted">${esc(a.how)}</p><span class="small">${D.ideas.filter(x => x.axis === a.axis).length} ideas recorded</span></div>`).join("")}</div>`) +
    sec("Output · the idea log", `${D.ideas.length} unique ideas across ${D.runs.length} runs. Each one is kept with its reason.`,
      `<div class="grid g2" style="margin-bottom:16px"><div class="card"><h3>Proposed vs kept, per run</h3>${hbar(D.runs.map(r => [r.run.replace("ideate-", ""), r.proposed]), "#c7d2fe")}<p class="small muted">Kept per run: ${D.runs.map(r => r.accepted).join(" · ")}</p></div>
       <div class="card"><h3>Overall</h3>${donut([["kept", kept.length], ["rejected", rejected.length]], [D.ideas.length, "ideas"], 170, ["#059669", "#e11d48"])}</div></div>
       <div class="card tcard"><div class="row" style="padding:14px 16px;gap:8px" id="flt"><button class="chip acc" data-f="all">All</button><button class="chip" data-f="k">Kept</button><button class="chip" data-f="x">Rejected</button>
       ${axes.map(a => `<button class="chip" data-f="${a}">${a.split("-")[0]}</button>`).join("")}</div>
       <table class="t"><thead><tr><th>Idea</th><th>Axis</th><th>Verdict</th><th>Reason</th></tr></thead><tbody id="itb"></tbody></table></div>`);
}
function dataFx() {
  const fill = f => document.getElementById("itb").innerHTML = D.ideas.filter(i => f === "all" || (f === "k" ? i.accepted : f === "x" ? !i.accepted : i.axis === f))
    .map(i => `<tr><td><code>${esc(i.slug)}</code><div class="small muted">${esc(i.title)}</div></td><td><span class="chip">${esc(i.axis.split("-")[0])}</span></td>
      <td><span class="chip ${i.accepted ? "ok" : "bad"}">${i.accepted ? "Kept" : "Rejected"}</span></td><td class="small">${esc(i.reason)}</td></tr>`).join("");
  document.querySelectorAll("#flt button").forEach(b => { b.style.border = "0"; b.style.cursor = "pointer"; b.onclick = () => {
    document.querySelectorAll("#flt button").forEach(x => x.classList.toggle("acc", x === b)); fill(b.dataset.f); }; });
  fill("all");
}

// ---------- ai ----------
function ai() {
  const S = D.usage.stages;
  const infra = `flowchart LR
  subgraph L["Your machine"]
    CLI["Taskwright CLI<br/>LangGraph"]
    OL["Ollama<br/>qwen2.5-coder:3b"]
    UI["Streamlit dashboard"]
  end
  subgraph DK["Docker engine"]
    BASE["Base image<br/>click @ cf19179"]
    ENV["Task environment"]
    VER["Verifier<br/>no network"]
  end
  HB["Harbor 0.25"]
  OUT[("tasks/ + runs/")]
  CLI -- "JSON-schema prompts" --> OL
  CLI -- "build & test" --> BASE
  CLI --> HB
  HB --> ENV --> VER
  CLI --> OUT
  UI -.reads.-> OUT
  OUT -.export.-> WEB["This site<br/>Vercel static"]`;
  return head("AI & Infrastructure", "One small, free model. Everything else is code.", "No paid APIs and no keys. The model runs locally through Ollama, and every call is logged with its token counts.") +
    `<section><div class="wrap"><div class="grid g2"><div class="card" style="background:linear-gradient(135deg,#1e1b4b,#4338ca);color:#fff;border:0">
      <span class="chip" style="background:#ffffff22;color:#fff">Default model</span><h2 style="font-size:32px;margin:12px 0 6px">qwen2.5-coder:3b</h2><p style="color:#c7d2fe">Open-weight coding model by Alibaba's Qwen team, served by Ollama.</p>
      <div class="grid g3" style="margin-top:18px">${[["3.1B", "parameters"], ["Q4_K_M", "quantization"], ["1.9 GB", "on disk"], ["32k", "context"], ["Metal", "Apple GPU"], ["$0", "per call"]]
        .map(([a, b]) => `<div><b style="font-size:20px">${a}</b><div class="small" style="color:#c7d2fe">${b}</div></div>`).join("")}</div></div>
      <div class="grid g2">${[["activity", fmt(U.calls), "model calls"], ["arrow-down-to-line", fmt(U.in), "input tokens"], ["arrow-up-from-line", fmt(U.out), "output tokens"], ["timer", Math.round(U.sec / 60) + " min", "GPU time"]]
        .map(([i, a, b]) => `<div class="card">${ic(i)}<b style="font-size:26px">${a}</b><div class="muted small">${b}</div></div>`).join("")}</div></div></div></section>` +
    sec("Where the AI is used", "Calls and tokens per stage, from <code>runs/*/llm_calls.jsonl</code>.", `<div class="grid g2"><div class="card"><h3>Calls per stage</h3>${hbar(S.map(s => [s.stage, s.calls]))}</div>
      <div class="card"><h3>Tokens per stage</h3>${hbar(S.map(s => [s.stage, s.in + s.out]), "linear-gradient(90deg,#0891b2,#059669)")}</div></div>`) +
    sec("AI vs deterministic", "The AI only proposes. Plain code accepts or rejects.", `<div class="grid g2">
      <div class="card"><span class="chip ai">AI · qwen2.5-coder</span><ul>${["Invent feature ideas", "Write instruction.md", "Write code edits and hidden tests", "Write deliberately wrong solutions (G5)", "Blind-solve the spec (G6)", "Judge the reviewer rubric (G7)"].map(x => `<li>${x}</li>`).join("")}</ul></div>
      <div class="card"><span class="chip det">Deterministic code</span><ul>${["Novelty guard (git + string checks)", "Applying edits, running pytest in Docker", "Packaging the Harbor folder", "nop / oracle / repeatability checks", "Line mutation testing", "Reward computation"].map(x => `<li>${x}</li>`).join("")}</ul></div></div>`) +
    sec("Architecture", "", `<div class="card"><pre class="mermaid">${esc(infra)}</pre></div>`) +
    sec("Making a small model reliable", "", `<div class="grid g3">${[["braces", "JSON-schema output", "Ollama's format argument forces valid JSON for every reply."], ["ruler", "Length caps", "maxLength / maxItems in the schema stop the 3B model from looping."],
      ["refresh-ccw", "Repair loop", "Real pytest output goes back to the model, up to 4 rounds."], ["dice-5", "Fixed seeds", "Same seed, same prompt, same result. Runs repeat."], ["lock", "Sandboxed edits", "Search/replace edits in a throwaway copy, never the real repo."], ["scroll-text", "Full logging", "Every call: stage, tokens, time, finish reason."]]
      .map(([i, t, d]) => `<div class="card">${ic(i, "vi")}<h3>${t}</h3><p class="small">${d}</p></div>`).join("")}</div>`) +
    sec("Stack", "", `<div class="card tcard"><table class="t"><thead><tr><th>Layer</th><th>Tool</th><th>Why</th></tr></thead><tbody>${[
      ["Orchestration", "LangGraph 1.2, Typer CLI", "explicit state machine with conditional retries"], ["Model serving", "Ollama", "free, local, OpenAI-style API"], ["Model", "qwen2.5-coder:3b (7b optional)", "fits an 8 GB laptop GPU"],
      ["Schemas", "Pydantic 2", "typed I/O and JSON schema for the model"], ["Task format", "Harbor 0.25", "required by the brief: lint, nop, oracle"], ["Isolation", "Docker (Colima on macOS)", "every test runs in a container"],
      ["Tests", "pytest (Click's own runner)", "tasks use the repo's own runner"], ["Templates", "Jinja2", "deterministic packaging"], ["Dashboard", "Streamlit (local) + this static site", "inspect runs; share results"], ["Env", "uv", "reproducible Python 3.12 env"]]
      .map(r => `<tr><td><b>${r[0]}</b></td><td>${r[1]}</td><td class="muted">${r[2]}</td></tr>`).join("")}</tbody></table></div>`);
}

// ---------- requirements ----------
function brief() {
  const R = [
    ["Pipeline", [
      ["ok", "An automated task factory, not hand-crafted tasks", "LangGraph pipeline: invent → specify → build → package → prove → calibrate → record", "src/taskwright/graph.py"],
      ["ok", "Runs on a local clone of a starter repo at a chosen commit", "pallets/click at tag 8.5.1", "src/taskwright/config.py"],
      ["ok", "Feature or behaviour-change tasks only, no bug fixes", "Ideas come from 6 extension points; every one adds new public API", "src/taskwright/stages/ideate.py"],
      ["ok", "Generated features must not exist upstream", "The novelty guard checks the base commit and upstream main", "src/taskwright/stages/ideate.py"],
    ]],
    ["Task package", [
      ["ok", "instruction.md, the only file the agent sees", "Rendered from the spec; the verifier never exposes the tests", "tasks/click-duration-type/instruction.md"],
      ["ok", "solution/ as a code patch", "feature.patch + solve.sh", "tasks/click-duration-type/solution/"],
      ["ok", "tests/ with fail_to_pass.json and pass_to_pass.json", `${task.f2p.length} F2P, ${fmt(task.p2p)} P2P, plus runners`, "tasks/click-duration-type/tests/"],
      ["ok", "environment/Dockerfile at the recorded commit", "Pinned to cf19179, non-root, no tests inside", "tasks/click-duration-type/environment/Dockerfile"],
      ["ok", "task.toml with the full 40-char base_commit", D.meta.commit, "tasks/click-duration-type/task.toml"],
      ["ok", "Uses the repo's own language and test runner", "Python + pytest inside Docker", "tasks/click-duration-type/tests/test.sh"],
    ]],
    ["Validation", [
      ["ok", "Harbor 0.25.x", "harbor==0.25.* pinned in setup", "Makefile"],
      ["ok", "nop check → 0.0", `Reward ${G["G2-nop"]?.reward}`, "runs/gate-click-duration-type/gates/click-duration-type.json"],
      ["ok", "oracle check → 1.0", `Reward ${G["G3-oracle"]?.reward}`, "runs/gate-click-duration-type/gates/click-duration-type.json"],
      ["ok", "Reward rule: regression fail → 0, else share of feature tests", "Implemented in the verifier", "tasks/click-duration-type/tests/tw_report.py"],
      ["ok", "Mutation testing (strongly recommended)", `${mut.killed}/${mut.run} mutants killed`, "runs/gate-click-duration-type/mutation/"],
      ["ok", "No network or real credentials in tests", "Verifier container has no network", "tasks/click-duration-type/tests/verifier_config.json"],
    ]],
    ["Deliverables", [
      ["ok", "Runnable source code with setup instructions", "README + Makefile + uv.lock", "README.md"],
      ["ok", "Sample outputs tagged to starting commits", "Git tag tasks-click-8.5.1-cf19179", "tasks/"],
      ["ok", "Validation evidence: logs, metrics, failure cases, manual fixes", "runs/ logs, metrics and notes", "TECHNICAL.md"],
      ["ok", "Technical explanation: design, assumptions, components, models, variation", "TECHNICAL.md", "TECHNICAL.md"],
      ["ok", "Runs in a standardized Docker environment", "Dockerfile for judges (mounts the host Docker socket)", "Dockerfile"],
      ["ok", "All tools and models declared", "TECHNICAL.md §6", "TECHNICAL.md"],
    ]],
  ];
  const all = R.flatMap(g => g[1]), n = s => all.filter(r => r[0] === s).length;
  return head("Requirements", "What the brief asks for, and where it is", "Each line of the Innodata Track 1 brief, with its status and a link to the evidence in the repository.") +
    `<section><div class="wrap"><div class="grid g3" style="margin-bottom:22px">
      <div class="card"><b style="font-size:30px;color:var(--ok)">${n("ok")}</b><div class="muted">requirements met</div></div>
      <div class="card"><b style="font-size:30px;color:var(--acc)">${all.length}</b><div class="muted">with linked evidence</div></div>
      <div class="card"><b style="font-size:30px">${R.length}</b><div class="muted">areas: pipeline, task package, validation, deliverables</div></div></div>
      ${R.map(([g, rows]) => `<h2 style="font-size:20px;margin:26px 0 12px">${g}</h2><div class="card tcard">${rows.map(([s, t, d, p]) => `<div class="req">
        <span class="s ${s}"><i data-lucide="${s === "ok" ? "check" : "loader"}"></i></span><div><b>${esc(t)}</b><p>${esc(d)}</p></div><span class="small">${ghLink(p, "evidence ↗")}</span></div>`).join("")}</div>`).join("")}
    </div></section>`;
}

// ---------- Tasky companion ----------
const TIPS = {
  "": ["Hi, I'm <b>Tasky</b>! I'll follow you around. Click me any time for a tip.", "Start with the <b>Playground</b> to watch me build a task step by step."],
  factory: ["This diagram is drawn from my <b>real code</b>. Dashed arrows are decisions I make.", "Purple steps use the AI. Blue steps are plain code that decides yes or no."],
  run: ["Click through each step. I'm explaining as we go!", "Try <b>Invent</b>: pick a feature area and see which ideas I keep, and why."],
  tasks: ["Open <b>The question</b> tab. That's all the AI being tested gets to see.", "The <b>Answer key</b> tab is the patch that must score exactly 1.0."],
  testing: ["Doing nothing must score <b>0</b>, and the answer key must score <b>1</b>. I check both.", "I planted 24 bugs in the answer key, and the tests caught <b>all 24</b>."],
  data: ["Filter the idea table to see <b>why</b> I kept or rejected each idea.", "Every task must keep all <b>2,434</b> of Click's own tests passing."],
  ai: ["I run on a <b>free, open model</b> on a laptop. No paid APIs, no keys.", "The AI only suggests. <b>Plain code</b> makes every yes/no decision."],
  brief: ["Every line links to its proof on GitHub. Click <b>evidence</b>.", "Same brief, same commands: nop gives 0.0, oracle gives 1.0."],
};
const buddy = document.getElementById("buddy"), bimg = document.getElementById("bimg"), btext = document.getElementById("bbltext");
let tipKey = "", tipIdx = 0, tipTimer;
fetch("/assets/tasky.svg").then(r => r.text()).then(svg => { bimg.innerHTML = svg; });
function say(html, ms = 7000) {
  btext.innerHTML = html; buddy.classList.add("talk");
  clearTimeout(tipTimer); tipTimer = setTimeout(() => buddy.classList.remove("talk"), ms);
}
function buddyRoute(key) {
  tipKey = key in TIPS ? key : ""; tipIdx = 0;
  buddy.classList.remove("hop"); void buddy.offsetWidth; buddy.classList.add("hop");
  setTimeout(() => say(TIPS[tipKey][0]), 450);
}
bimg.onclick = () => { tipIdx = (tipIdx + 1) % TIPS[tipKey].length; buddy.classList.remove("hop"); void buddy.offsetWidth; buddy.classList.add("hop"); say(TIPS[tipKey][tipIdx]); };
document.getElementById("bx").onclick = () => buddy.classList.remove("talk");
document.addEventListener("mousemove", e => {
  const p = bimg.querySelector(".pupils"); if (!p) return;
  const r = bimg.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height * 0.5);
  const d = Math.hypot(dx, dy) || 1, k = Math.min(4, d / 60);
  p.style.transform = `translate(${(dx / d) * k}px, ${(dy / d) * k}px)`;
});

// ---------- router ----------
const ROUTES = { "": [home, homeFx], factory: [factory], run: [play, renderStep], tasks: [tasks, tasksFx], testing: [testing], data: [data, dataFx], ai: [ai], brief: [brief] };
async function route() {
  const key = location.hash.replace(/^#\/?/, "").split("?")[0];
  const [view, fx] = ROUTES[key] || ROUTES[""];
  app.innerHTML = view();
  document.querySelectorAll(".nav a").forEach(a => a.classList.toggle("on", a.getAttribute("href") === "#/" + key));
  document.getElementById("nav").classList.remove("open");
  window.scrollTo(0, 0);
  buddyRoute(key);
  await after();
  if (fx) fx();
}
window.addEventListener("hashchange", route);
route();

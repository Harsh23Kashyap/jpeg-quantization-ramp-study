import "./base.css";
import "./site.css";
import { loadData, type StudyData, type Setting, type Comparison } from "./data";
import { drawGrid, ZIGZAG, type GridView } from "./grid";
import { drawChart } from "./chart";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const PREFS = "jpeg-tables-prefs";

const ROLE_TEXT: Record<string, string> = {
  q50: "Control: the standard luma table at quality 50, the paper's comparison point.",
  ramp: "Extension: one fixed straight ramp along the zig-zag scan, starting at 2, with its end point set to match quality 50's rate on development images.",
  winner: "Best of 8 sorted random tables, chosen on 334 development images (s = 2, e = 159).",
  shuffled_ramp: "Mechanism check: the ramp's 64 values in shuffled order, the same values without the sorted shape.",
  q55: "Standard curve: the luma table at quality 55, one end of the interpolation for the mechanism check.",
  q60: "Standard curve: the luma table at quality 60, the other end of that interpolation.",
};

const GRID_DESC: Record<string, string> = {
  q50: "Small steps in the top-left, larger steps toward the bottom-right, rising unevenly along the scan.",
  ramp: "Steps rise steadily along the zig-zag scan from the top-left cell to the bottom-right cell.",
  winner: "Steps rise along the zig-zag scan, in small random jumps.",
  shuffled_ramp: "The same values as the ramp, scattered: steps jump up and down along the scan.",
  q55: "Like quality 50 with every step a little finer.",
  q60: "Like quality 55 with every step finer again.",
};

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]!);

function html(target: Element, markup: string): void {
  target.innerHTML = markup;
}

function claimTags(data: StudyData, ids: string[]): string {
  const label = (id: string) => data.claims.find((c) => c.id === id)?.label ?? "";
  return ids.map((id) => `<span class="cite" title="${esc(label(id))}">${id}</span>`).join(" ");
}

function registered(data: StudyData, a: string, b: string): { cmp: Comparison; flipped: boolean } | null {
  for (const cmp of data.comparisons) {
    if (cmp.a === a && cmp.b === b) return { cmp, flipped: false };
    if (cmp.a === b && cmp.b === a) return { cmp, flipped: true };
  }
  return null;
}

function isMechanism(data: StudyData, a: string, b: string): boolean {
  const m = data.mechanism;
  return (a === m.a && m.against.includes(b)) || (b === m.a && m.against.includes(a));
}

function renderCompare(data: StudyData, sel: Setting, other: Setting): string {
  const both = `<p class="cmp-pair num">${esc(sel.label)}: ${sel.shown.top1} of ${sel.shown.n} at rate ${sel.shown.rate}<br>${esc(other.label)}: ${other.shown.top1} of ${other.shown.n} at rate ${other.shown.rate}</p>`;
  const reg = registered(data, sel.id, other.id);
  if (reg) {
    const { cmp, flipped } = reg;
    const name = (id: string) => data.settings.find((s) => s.id === id)!.label;
    const s = cmp.shown;
    const order = flipped ? `<p class="cmp-note">Registered in this direction: ${esc(name(cmp.a))} minus ${esc(name(cmp.b))}.</p>` : "";
    const top1ci = s.top1_ci ? `, 95% interval [${s.top1_ci[0]}, ${s.top1_ci[1]}]` : "";
    const verdict = cmp.a === "ramp" && cmp.b === "q50" ? `<p class="cmp-verdict">Registered outcome: ${esc(data.verdict.primary)}. ${claimTags(data, data.verdict.claims)}</p>` : "";
    const rate = cmp.a === "ramp" && cmp.b === "winner" ? `<p class="cmp-note">Not matched in rate: the winner's cohort rate is 2.2% above quality 50's.</p>` : "";
    return `${both}<h4 class="cmp-head">Registered paired test, ${esc(name(cmp.a))} minus ${esc(name(cmp.b))}, same 2,000 images</h4>${order}
      <dl class="pair-list">
        <dt>Mean true-class log-probability</dt><dd class="num">${s.logp_diff} nats, 95% interval [${s.logp_ci[0]}, ${s.logp_ci[1]}]</dd>
        <dt>Top-1</dt><dd class="num">${s.top1_diff} points${top1ci}</dd>
        <dt>Images only one table got right</dt><dd class="num">${s.a_only} for ${esc(name(cmp.a))}, ${s.b_only} for ${esc(name(cmp.b))}; McNemar p = ${s.p}</dd>
      </dl>${rate}${verdict}<p class="cmp-claims">Claims ${claimTags(data, cmp.claims)}</p>`;
  }
  if (isMechanism(data, sel.id, other.id)) {
    const m = data.mechanism;
    return `${both}<h4 class="cmp-head">Registered mechanism check, shuffled ramp against the standard curve</h4>
      <p>At the shuffled ramp's rate, the standard curve interpolated between quality 55 and quality 60 is ${m.shown.below} points of top-1 higher; shuffled minus curve has a 95% interval of [${m.shown.ci[0]}, ${m.shown.ci[1]}], so the registered prediction (upper bound below 0) holds.</p>
      <p class="cmp-claims">Claims ${claimTags(data, m.claims)}</p>`;
  }
  return `${both}<p class="cmp-note">No paired test was registered for this pair. The two lines above are separate measurements on the same 2,000 images.</p>`;
}

function exportRecord(data: StudyData, sel: Setting, other: Setting): void {
  const pick = (s: Setting) => ({ id: s.id, label: s.label, table: s.table, table_zigzag: ZIGZAG.map((pos) => s.table[pos]),
    top1_count: s.top1_count, n: s.n, cr_aggregate: s.cr_aggregate, shown: s.shown });
  const reg = registered(data, sel.id, other.id);
  const mech = isMechanism(data, sel.id, other.id);
  const ids = new Set([...sel.claims, ...other.claims, ...(reg ? reg.cmp.claims : []), ...(mech ? data.mechanism.claims : [])]);
  downloadJson(`table-comparison-${sel.id}-${other.id}.json`, {
    kind: "jpeg-table-comparison",
    selected: pick(sel),
    compare: pick(other),
    comparison: reg ? { a: reg.cmp.a, b: reg.cmp.b, shown: reg.cmp.shown } : null,
    mechanism: mech ? { a: data.mechanism.a, against: data.mechanism.against, shown: data.mechanism.shown } : null,
  }, data, [...ids].sort());
}

function render(data: StudyData): void {
  const ids = data.settings.map((s) => s.id);
  const saved = readPrefs(PREFS, { table: "ramp", compare: "q50" });
  const state = { table: ids.includes(saved.table) ? saved.table : "ramp", compare: ids.includes(saved.compare) ? saved.compare : "q50" };
  if (state.compare === state.table) state.compare = state.table === "q50" ? "ramp" : "q50";
  const byId = (id: string) => data.settings.find((s) => s.id === id)!;

  const ramp = byId("ramp");
  const hero = document.querySelector("#hero-grid")!;
  hero.replaceChildren(drawGrid(ramp.table, "Ramp table, 8 by 8 step sizes", GRID_DESC.ramp).svg);

  html(app, `
    <div class="bench-grid">
      <fieldset class="table-list">
        <legend>Table</legend>
        ${data.settings.map((s) => `<label class="table-option" data-table="${s.id}"><input type="radio" name="table" value="${s.id}"><span class="opt-name">${esc(s.label)}</span><span class="opt-fig fig">${s.shown.top1} of ${s.shown.n}</span></label>`).join("")}
      </fieldset>
      <div class="bench-figure">
        <h3 id="sel-title"></h3>
        <p id="sel-role" class="sel-role"></p>
        <div class="grid-frame">
          <p class="axis-note axis-top">Low frequencies</p>
          <div id="bench-grid" class="grid-box"></div>
          <p class="axis-note axis-bottom">High frequencies</p>
        </div>
        <div class="playback">
          <button id="play" type="button" class="button secondary">Trace the scan</button>
          <button id="reset" type="button" class="button secondary">Show full path</button>
          <p id="playstate" class="playstate" aria-live="polite">Full path shown</p>
        </div>
      </div>
      <div class="bench-evidence">
        <h3>Evidence</h3>
        <dl class="pair-list" id="evidence"></dl>
        <h3><label for="compare">Compare with</label></h3>
        <select id="compare">${data.settings.map((s) => `<option value="${s.id}">${esc(s.label)}</option>`).join("")}</select>
        <div id="compare-result" class="compare-result" aria-live="polite"></div>
        <button id="export" type="button" class="button">Export comparison record</button>
        <p class="export-note">A JSON file with both tables, their 64 values, the numbers shown, the data hash and the claim ids. The bundled checker, tools/check_export.py, accepts it only if every value matches the saved results.</p>
      </div>
    </div>
    <figure class="chart-figure">
      <h3>Compression rate against top-1, 6 tables, 2,000 cohort images</h3>
      <div class="scroll-region" role="region" aria-label="Rate against top-1 chart" tabindex="0"><div id="chart"></div></div>
      <figcaption>The line joins the 3 standard JPEG settings scored on the cohort. The selected table is marked in green and the compared table with a ring.</figcaption>
      <details id="d-chart-values">
        <summary>Chart values as a table</summary>
        <div class="scroll-region" role="region" aria-label="Chart values" tabindex="0">
          <table class="values"><thead><tr><th scope="col">Table</th><th scope="col">Top-1 correct</th><th scope="col">Compression rate</th><th scope="col">Claims</th></tr></thead>
          <tbody>${data.settings.map((s) => `<tr><th scope="row">${esc(s.label)}</th><td class="fig">${s.shown.top1} of ${s.shown.n}</td><td class="fig">${s.shown.rate}</td><td>${claimTags(data, s.claims)}</td></tr>`).join("")}</tbody></table>
        </div>
      </details>
    </figure>`);

  const evidenceList = document.querySelector("#evidence-list")!;
  html(evidenceList, `<ol class="claim-list">${data.claims.map((c) => `<li><p class="claim-meta"><span class="cite">${c.id}</span> <span class="claim-label">${esc(c.label)}</span></p><p>${esc(c.text)}</p></li>`).join("")}</ol>`);

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const resetBtn = document.querySelector<HTMLButtonElement>("#reset")!;
  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const compareSel = document.querySelector<HTMLSelectElement>("#compare")!;
  let grid: GridView | null = null;
  let mode: "full" | "playing" | "paused" | "done" = "full";

  const playback = new Playback(64, 60, (i) => grid?.showPath(i + 1), (s) => {
    mode = s;
    playBtn.textContent = s === "playing" ? "Pause" : s === "paused" ? "Resume" : "Trace again";
    playstate.textContent = s === "playing" ? "playing" : s === "paused" ? "paused" : "done: all 64 positions traced";
  });

  const applyMotion = () => {
    const reduce = reducedMotion.matches;
    playBtn.hidden = reduce;
    resetBtn.hidden = reduce;
    if (reduce) { playback.pause(); grid?.showPath(64); mode = "full"; playstate.textContent = "Full path shown (reduced motion)"; }
  };

  const showFull = () => {
    playback.pause();
    grid?.showPath(64);
    mode = "full";
    playBtn.textContent = "Trace the scan";
    playstate.textContent = "Full path shown";
  };

  const update = () => {
    const sel = byId(state.table), other = byId(state.compare);
    document.querySelectorAll<HTMLInputElement>("input[name=table]").forEach((r) => { r.checked = r.value === sel.id; });
    document.querySelector("#sel-title")!.textContent = sel.label;
    document.querySelector("#sel-role")!.textContent = ROLE_TEXT[sel.id];
    grid = drawGrid(sel.table, `${sel.label} table, 8 by 8 step sizes`, GRID_DESC[sel.id]);
    document.querySelector("#bench-grid")!.replaceChildren(grid.svg);
    showFull();
    applyMotion();
    const logp = sel.shown.logp ? `<dt>Mean true-class log-probability</dt><dd class="fig">${sel.shown.logp} nats</dd>` : "";
    html(document.querySelector("#evidence")!, `
      <dt>Top-1 on the cohort</dt><dd id="evidence-top1" class="fig">${sel.shown.top1} of ${sel.shown.n}</dd>
      <dt>Compression rate</dt><dd class="fig">${sel.shown.rate}</dd>${logp}
      <dt>Table values</dt><dd>${sel.id.startsWith("q") ? "Standard luma table (ITU-T T.81 Annex K) with IJG quality scaling" : "As written by the sealed run"}</dd>
      <dt>Claims</dt><dd>${claimTags(data, sel.claims)}</dd>`);
    [...compareSel.options].forEach((o) => { o.disabled = o.value === sel.id; });
    compareSel.value = other.id;
    html(document.querySelector("#compare-result")!, renderCompare(data, sel, other));
    document.querySelector("#chart")!.replaceChildren(drawChart(data.settings, sel.id, other.id));
    writePrefs(PREFS, state);
  };

  document.querySelectorAll<HTMLInputElement>("input[name=table]").forEach((r) => r.addEventListener("change", () => {
    state.table = r.value;
    if (state.compare === state.table) state.compare = state.table === "q50" ? "ramp" : "q50";
    update();
  }));
  compareSel.addEventListener("change", () => { state.compare = compareSel.value; update(); });
  playBtn.addEventListener("click", () => {
    if (mode === "playing") { playback.pause(); return; }
    if (mode === "full" || mode === "done") playback.jump(0);
    playback.play();
  });
  resetBtn.addEventListener("click", showFull);
  reducedMotion.addEventListener("change", applyMotion);
  document.querySelector("#export")!.addEventListener("click", () => exportRecord(data, byId(state.table), byId(state.compare)));
  update();
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

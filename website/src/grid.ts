// The 8 by 8 step grid with the JPEG zig-zag scan threaded through it (ITU-T T.81, Figure 5).
const NS = "http://www.w3.org/2000/svg";
const CELL = 40;
const SCALE_MAX = 160; // one fixed shading scale for every table, so grids compare by eye

export const ZIGZAG: number[] = (() => {
  const cells: [number, number][] = [];
  for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) cells.push([r, c]);
  const key = ([r, c]: [number, number]) => [r + c, (r + c) % 2 ? r : c];
  cells.sort((p, q) => { const a = key(p), b = key(q); return a[0] - b[0] || a[1] - b[1]; });
  return cells.map(([r, c]) => r * 8 + c);
})();

const center = (pos: number) => `${(pos % 8) * CELL + CELL / 2},${Math.floor(pos / 8) * CELL + CELL / 2}`;

function el<K extends keyof SVGElementTagNameMap>(name: K, attrs: Record<string, string>): SVGElementTagNameMap[K] {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  return node;
}

export interface GridView { svg: SVGSVGElement; showPath(steps: number): void }

export function drawGrid(table: number[], title: string, description: string): GridView {
  const svg = el("svg", { viewBox: `0 0 ${CELL * 8} ${CELL * 8}`, role: "img", class: "step-grid" });
  const id = `g${Math.random().toString(36).slice(2, 8)}`;
  const t = el("title", { id: `${id}-t` }); t.textContent = title;
  const d = el("desc", { id: `${id}-d` }); d.textContent = description;
  svg.append(t, d);
  svg.setAttribute("aria-labelledby", `${id}-t ${id}-d`);
  table.forEach((v, pos) => {
    const share = Math.round(Math.min(v, SCALE_MAX) / SCALE_MAX * 92);
    const rect = el("rect", { x: String((pos % 8) * CELL + 1), y: String(Math.floor(pos / 8) * CELL + 1), width: String(CELL - 2), height: String(CELL - 2), rx: "2" });
    rect.setAttribute("style", `fill: color-mix(in srgb, var(--cell-ink) ${share}%, var(--cell-paper))`);
    svg.append(rect);
  });
  const halo = el("polyline", { class: "scan-halo", fill: "none" });
  const path = el("polyline", { class: "scan-path", fill: "none" });
  const head = el("circle", { class: "scan-head", r: "5" });
  svg.append(halo, path, head);
  const showPath = (steps: number) => {
    const n = Math.max(1, Math.min(steps, 64));
    const pts = ZIGZAG.slice(0, n).map(center).join(" ");
    halo.setAttribute("points", pts);
    path.setAttribute("points", pts);
    const [cx, cy] = center(ZIGZAG[n - 1]).split(",");
    head.setAttribute("cx", cx);
    head.setAttribute("cy", cy);
  };
  showPath(64);
  return { svg, showPath };
}

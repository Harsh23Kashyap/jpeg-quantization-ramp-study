// The one measured chart: compression rate against top-1 for the 6 tables on the 2,000 cohort images.
import type { Setting } from "./data";

const NS = "http://www.w3.org/2000/svg";
const W = 640, H = 380, L = 64, R = 24, T = 28, B = 64;
const X0 = 19.8, X1 = 24.0, Y0 = 960, Y1 = 1180;
const sx = (v: number) => L + ((v - X0) / (X1 - X0)) * (W - L - R);
const sy = (v: number) => T + ((Y1 - v) / (Y1 - Y0)) * (H - T - B);

// Label placement per table, chosen so the six labels never overlap at this scale.
const PLACE: Record<string, { dx: number; dy: number; anchor: string }> = {
  q60: { dx: 12, dy: -18, anchor: "start" },
  q55: { dx: 0, dy: -34, anchor: "middle" },
  q50: { dx: -12, dy: 22, anchor: "end" },
  ramp: { dx: 12, dy: -12, anchor: "start" },
  winner: { dx: 0, dy: 24, anchor: "middle" },
  shuffled_ramp: { dx: 12, dy: -6, anchor: "start" },
};

function el(name: string, attrs: Record<string, string>, text?: string): SVGElement {
  const node = document.createElementNS(NS, name) as SVGElement;
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

export function drawChart(settings: Setting[], selected: string, compare: string): SVGSVGElement {
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, class: "rate-chart", role: "img",
    "aria-label": "Compression rate against top-1 correct of 2,000 for the 6 tables; the values are listed in the table below the chart" }) as SVGSVGElement;
  svg.append(el("line", { x1: String(L), y1: String(H - B), x2: String(W - R), y2: String(H - B), class: "axis" }));
  svg.append(el("line", { x1: String(L), y1: String(T), x2: String(L), y2: String(H - B), class: "axis" }));
  svg.append(el("text", { x: String((L + W - R) / 2), y: String(H - 24), "text-anchor": "middle", class: "axis-label" }, "Compression rate, raw size over JPEG size (further right: smaller files)"));
  svg.append(el("text", { x: "0", y: "0", transform: `translate(20 ${(T + H - B) / 2}) rotate(-90)`, "text-anchor": "middle", class: "axis-label" }, "Top-1 correct of 2,000 (higher: more images right)"));
  const by = Object.fromEntries(settings.map((s) => [s.id, s]));
  const curve = ["q60", "q55", "q50"].map((id) => `${sx(by[id].cr_aggregate)},${sy(by[id].top1_count)}`).join(" ");
  svg.append(el("polyline", { points: curve, class: "std-curve", fill: "none" }));
  svg.append(el("text", { x: String(sx(by.q60.cr_aggregate) + 4), y: String(sy(by.q60.top1_count) + 28), class: "curve-label" }, "standard JPEG"));
  for (const s of settings) {
    const x = sx(s.cr_aggregate), y = sy(s.top1_count);
    const state = s.id === selected ? "selected" : s.id === compare ? "compared" : "plain";
    const g = el("g", { class: `pt pt-${state}` });
    g.append(el("circle", { cx: String(x), cy: String(y), r: state === "plain" ? "5" : "7" }));
    const p = PLACE[s.id];
    const label = el("text", { x: String(x + p.dx), y: String(y + p.dy), "text-anchor": p.anchor, class: "pt-label" });
    label.append(el("tspan", { x: String(x + p.dx), dy: "0", class: "pt-name" }, s.label));
    label.append(el("tspan", { x: String(x + p.dx), dy: "16", class: "pt-fig" }, `${s.shown.top1} at ${s.shown.rate}`));
    g.append(label);
    svg.append(g);
  }
  return svg;
}

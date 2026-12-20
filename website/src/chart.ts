// Operating-point chart: controls A and B are curves; Codex CLI is one point; the gap is read at Codex CLI's false-bounce rate.
export interface ChartInput {
  controlA: [number, number][];
  length: [number, number][];
  rate: number;
  codexRecall: number;
  controlRecall: number;
  gapLabel: string;
  rateLabel: string;
}

const W = 520;
const L = 64;
const R = 24;
const T = 56;
const B = 64;

export function operatingPointChart(input: ChartInput): string {
  // a phone draws the chart taller, so the curves keep their shape at a third of the desktop width
  const H = window.innerWidth < 640 ? 640 : 432;
  const px = (v: number) => L + v * (W - L - R);
  const py = (v: number) => H - B - v * (H - T - B);
  const path = (pts: [number, number][]) => pts.map(([a, b], i) => `${i ? "L" : "M"}${px(a).toFixed(1)} ${py(b).toFixed(1)}`).join("");
  const rx = px(input.rate);
  const grid = [0, 0.5, 1].map((v) => `
    <line class="ch-grid" x1="${L}" x2="${W - R}" y1="${py(v)}" y2="${py(v)}"/>
    <text class="ch-tick" x="${L - 8}" y="${py(v) + 4}" text-anchor="end">${v}</text>
    <text class="ch-tick" x="${px(v)}" y="${H - B + 20}" text-anchor="middle">${v}</text>`).join("");
  const cy = py(input.codexRecall);
  const ky = py(input.controlRecall);
  // gap label sits right of the whisker, above both curves over the 120 units its phone-size text can span
  const spanTo = input.rate + 144 / (W - L - R);
  const under = [...input.controlA, ...input.length].filter(([f]) => f >= input.rate && f <= spanTo).map(([, r]) => r);
  const gapY = Math.min(cy, py(Math.max(input.codexRecall, ...under))) - 12;
  // the Codex CLI name sits one line above the gap label, clear of the y axis
  const nameY = gapY - (window.innerWidth < 640 ? 28 : 22);
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="ch-title ch-desc">
    <title id="ch-title">Recall on incorrect patches against false-bounce rate</title>
    <desc id="ch-desc">Two size-only rules drawn as curves, Codex CLI as one point above them at its own false-bounce rate.</desc>
    ${grid}
    <line class="ch-axis" x1="${L}" x2="${W - R}" y1="${py(0)}" y2="${py(0)}"/>
    <line class="ch-axis" x1="${L}" x2="${L}" y1="${py(0)}" y2="${py(1)}"/>
    <line class="ch-chance" x1="${px(0)}" y1="${py(0)}" x2="${px(1)}" y2="${py(1)}"/>
    <path class="ch-length" d="${path(input.length)}"/>
    <path class="ch-control" d="${path(input.controlA)}"/>
    <line class="ch-rate" x1="${rx}" x2="${rx}" y1="${py(0)}" y2="${py(1)}"/>
    <line class="ch-gap" x1="${rx + 12}" x2="${rx + 12}" y1="${cy}" y2="${ky}"/>
    <line class="ch-gap" x1="${rx + 6}" x2="${rx + 18}" y1="${cy}" y2="${cy}"/>
    <line class="ch-gap" x1="${rx + 6}" x2="${rx + 18}" y1="${ky}" y2="${ky}"/>
    <text class="ch-gap-label" x="${rx + 24}" y="${gapY}">gap ${input.gapLabel}</text>
    <circle class="ch-control-dot" cx="${rx}" cy="${ky}" r="6"/>
    <circle class="ch-codex" cx="${rx}" cy="${cy}" r="8"/>
    <text class="ch-label-codex" x="${rx + 24}" y="${nameY}">Codex CLI</text>
    <line class="ch-control" x1="${px(0.56)}" x2="${px(0.64)}" y1="${py(0.22)}" y2="${py(0.22)}"/>
    <text class="ch-label-ctl" x="${px(0.67)}" y="${py(0.22) + 5}">control A</text>
    <line class="ch-length" x1="${px(0.56)}" x2="${px(0.64)}" y1="${py(0.12)}" y2="${py(0.12)}"/>
    <text class="ch-label-len" x="${px(0.67)}" y="${py(0.12) + 5}">control B, length</text>
    <text class="ch-tick" x="${rx - 6}" y="${T - 20}">Codex CLI's rate ${input.rateLabel}</text>
    <text class="ch-axis-label" x="${(L + W - R) / 2}" y="${H - 16}" text-anchor="middle">False-bounce rate on correct patches</text>
    <text class="ch-axis-label" transform="translate(18 ${(T + H - B) / 2}) rotate(-90)" text-anchor="middle">Recall on incorrect patches</text>
  </svg>`;
}

// Youden J per patch-length third: a dot at the estimate, a whisker for its 95% interval, a zero line.
export function terciles(rows: [string, string, string, string][]): string {
  const phone = window.innerWidth < 640;
  // on a desktop the drawing is shown at its own size (27.5rem), so its text stays at 13 to 15px
  const w = phone ? 520 : 440, l = phone ? 176 : 124, r = 24, rowH = phone ? 40 : 34, top = 24, h = top + rows.length * rowH + 48;
  const lo = -0.1, hi = 0.7;
  const px = (v: number) => l + ((v - lo) / (hi - lo)) * (w - l - r);
  const ticks = [0, 0.2, 0.4, 0.6].map((t) => `
    <line class="ch-grid" x1="${px(t)}" x2="${px(t)}" y1="${top}" y2="${top + rows.length * rowH}"/>
    <text class="ch-tick" x="${px(t)}" y="${top + rows.length * rowH + 18}" text-anchor="middle">${t}</text>`).join("");
  const marks = rows.map(([name, j, a, b], i) => {
    const y = top + i * rowH + rowH / 2 + 6;
    return `
    <text class="tc-name" x="0" y="${y + 5}">${name}</text>
    <line class="tc-ci" x1="${px(Number(a))}" x2="${px(Number(b))}" y1="${y}" y2="${y}"/>
    <circle class="ch-codex" cx="${px(Number(j))}" cy="${y}" r="6"/>
    <text class="ch-tick" x="${px(Number(j))}" y="${y - 12}" text-anchor="middle">${j} (${a} to ${b})</text>`;
  }).join("");
  return `<div class="chart-scroll" role="region" aria-label="Youden J by patch-length third" tabindex="0"><svg class="tc" viewBox="0 0 ${w} ${h}" role="img" aria-label="Codex CLI Youden J with 95% intervals: ${rows.map(([n, j, a, b]) => `${n} ${j} (${a} to ${b})`).join("; ")}">
    ${ticks}
    <line class="ch-axis" x1="${px(0)}" x2="${px(0)}" y1="${top}" y2="${top + rows.length * rowH}"/>
    ${marks}
    <text class="ch-axis-label" x="${w / 2}" y="${h - 6}" text-anchor="middle">Youden J: true minus false bounce rate, 95% interval</text>
  </svg></div>`;
}

// How far the Codex CLI gap was checked: one row per check, a dot at its gap, a whisker for a 95% interval,
// a pale bar for a range over variants, and the reported gap as a dashed line through every row.
export interface CheckRow { name: string; note: string; value?: string; lo?: string; hi?: string; range?: boolean }
export function checksChart(rows: CheckRow[], primary: string): string {
  const w = 520, l = 8, r = 8, rowH = window.innerWidth < 640 ? 46 : 42, top = 8, h = top + rows.length * rowH + 48;
  const hi = 0.5;
  const px = (v: number) => l + (v / hi) * (w - l - r - 16) + 8;
  const ticks = [0, 0.1, 0.2, 0.3, 0.4, 0.5].map((t) => `
    <line class="ch-grid" x1="${px(t)}" x2="${px(t)}" y1="${top + 24}" y2="${top + rows.length * rowH}"/>
    <text class="ch-tick" x="${px(t)}" y="${top + rows.length * rowH + 22}" text-anchor="middle">${t}</text>`).join("");
  const marks = rows.map((row, i) => {
    const y = top + i * rowH + 16, my = y + 18;
    let span = "";
    if (row.lo !== undefined && row.hi !== undefined) {
      const a = px(Number(row.lo)), b = px(Number(row.hi));
      span = row.range
        ? `<rect class="fc-range" x="${a.toFixed(1)}" y="${my - 6}" width="${(b - a).toFixed(1)}" height="12" rx="2"/>`
        : `<line class="tc-ci" x1="${a.toFixed(1)}" x2="${b.toFixed(1)}" y1="${my}" y2="${my}"/>`;
    }
    const dot = row.value !== undefined ? `<circle class="ch-codex" cx="${px(Number(row.value)).toFixed(1)}" cy="${my}" r="${window.innerWidth < 640 ? 8 : 6}"/>` : "";
    return `
    <text class="tc-name" x="${l}" y="${y}">${row.name}</text>
    <text class="fc-val" x="${w - r}" y="${y}" text-anchor="end">${row.note}</text>
    ${span}${dot}`;
  }).join("");
  return `<div class="chart-scroll" role="region" aria-label="Checks of the Codex CLI gap" tabindex="0"><svg class="tc fc" viewBox="0 0 ${w} ${h}" role="img" aria-label="Codex CLI gap under each check: ${rows.map((row) => `${row.name}, ${row.note}`).join("; ")}">
    ${ticks}
    <line class="fc-ref" x1="${px(Number(primary))}" x2="${px(Number(primary))}" y1="${top + 24}" y2="${top + rows.length * rowH}"/>
    ${marks}
    <text class="ch-axis-label" x="${w / 2}" y="${h - 4}" text-anchor="middle">Codex CLI recall minus the best control</text>
  </svg></div>`;
}

// The 48 cells of Tables II and III: a filled cell is a re-scored value equal to the printed one (all 48 are).
// The five cells the table above it prints are drawn in the accent.
export function reproGrid(models: [string, string][], shown: [string, string, number][]): string {
  const phone = window.innerWidth < 640;
  const heads: [string, string][] = [["macro F", ""], ["score", ""], ["recall", ""], ["false", "bounces"]];
  const labW = 132, cw = phone ? 54 : 56, ch = 24, gap = 32, head = 52;
  const blockW = heads.length * cw;
  const tables: [string, string][] = [["Table III, output", "out"], ["Table II, input", "in"]];
  const blockH = head + models.length * ch;
  const w = phone ? labW + blockW : labW + 2 * blockW + gap;
  const h = phone ? 2 * blockH + 24 : blockH;
  const isShown = (t: string, m: string, k: number) => shown.some(([st, sm, sk]) => st === t && sm === m && sk === k);
  const blocks = tables.map(([title, key], b) => {
    const x0 = phone ? labW : labW + b * (blockW + gap);
    const y0 = phone ? b * (blockH + 24) : 0;
    const cols = heads.map(([a, z], k) => `<text class="rg-head" x="${x0 + k * cw + cw / 2}" y="${y0 + head - (z ? 24 : 8)}" text-anchor="middle">${a}${z ? `<tspan x="${x0 + k * cw + cw / 2}" dy="16">${z}</tspan>` : ""}</text>`).join("");
    const cells = models.map(([id], i) => heads.map((_, k) => `<rect class="${isShown(key, id, k) ? "rg-on" : "rg-cell"}" x="${x0 + k * cw + 4}" y="${y0 + head + i * ch + 4}" width="${cw - 8}" height="${ch - 8}" rx="2"/>`).join("")).join("");
    const names = phone || b === 0 ? models.map(([, name], i) => `<text class="rg-name" x="0" y="${y0 + head + i * ch + ch / 2 + 5}">${name}</text>`).join("") : "";
    return `<text class="rg-title" x="${phone ? 0 : x0 + 4}" y="${y0 + 14}">${title}</text>${cols}${cells}${names}`;
  }).join("");
  return `<svg class="rg" viewBox="0 0 ${w} ${h}" role="img" aria-label="The 48 cells of Tables II and III, 6 bouncers by 4 metrics in each table, all re-scored equal to the printed values; the 5 cells in the table above are marked">${blocks}</svg>`;
}

import type { Case } from "./data";

const H = 168;
const PAD = 16;
const SILL = 84;

export interface StripView {
  svg: SVGSVGElement;
  setThreshold(correctBounced: number): { incorrect: number; correct: number };
  mark(id: string | null): void;
}

// One tick per evaluation patch, x by log patch length; incorrect above the sill, correct below.
export function buildStrip(cases: Case[], nCorrect: number, onPick: (c: Case) => void, W = 1000): StripView {
  const ns = "http://www.w3.org/2000/svg";
  const xs = cases.map((c) => c.log_chars);
  const lo = Math.min(...xs);
  const hi = Math.max(...xs);
  const x = (v: number) => PAD + ((v - lo) / (hi - lo)) * (W - 2 * PAD);
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("class", "strip-svg");
  svg.setAttribute("role", "img");

  const shade = document.createElementNS(ns, "rect");
  shade.setAttribute("class", "strip-shade");
  shade.setAttribute("y", "8");
  shade.setAttribute("height", String(H - 16));
  svg.append(shade);

  const groups: Record<string, string[]> = { incBounce: [], incAccept: [], corBounce: [], corAccept: [] };
  for (const c of cases) {
    const px = x(c.log_chars).toFixed(1);
    const bounced = c.decisions.codex === 1;
    if (c.incorrect) (bounced ? groups.incBounce : groups.incAccept).push(`M${px} ${SILL - 2}V${bounced ? 16 : 52}`);
    else (bounced ? groups.corBounce : groups.corAccept).push(`M${px} ${SILL + 2}V${bounced ? H - 16 : H - 52}`);
  }
  for (const [name, d] of Object.entries(groups)) {
    const p = document.createElementNS(ns, "path");
    p.setAttribute("d", d.join(""));
    p.setAttribute("class", name.endsWith("Bounce") ? "tick-codex" : "tick-other");
    svg.append(p);
  }
  const sill = document.createElementNS(ns, "line");
  sill.setAttribute("x1", String(PAD)); sill.setAttribute("x2", String(W - PAD));
  sill.setAttribute("y1", String(SILL)); sill.setAttribute("y2", String(SILL));
  sill.setAttribute("class", "strip-sill");
  svg.append(sill);
  const threshold = document.createElementNS(ns, "line");
  threshold.setAttribute("class", "strip-threshold");
  threshold.setAttribute("y1", "8"); threshold.setAttribute("y2", String(H - 8));
  svg.append(threshold);
  const marker = document.createElementNS(ns, "circle");
  marker.setAttribute("r", "7");
  marker.setAttribute("class", "strip-marker");
  marker.setAttribute("visibility", "hidden");
  svg.append(marker);

  const correctByLength = cases.filter((c) => !c.incorrect).sort((a, b) => b.log_chars - a.log_chars);

  svg.addEventListener("click", (ev) => {
    const box = svg.getBoundingClientRect();
    const vx = ((ev.clientX - box.left) / box.width) * W;
    const vy = ((ev.clientY - box.top) / box.height) * H;
    const side = vy < SILL ? 1 : 0;
    let best: Case | null = null;
    let dist = Infinity;
    for (const c of cases) {
      if (c.incorrect !== side) continue;
      const d = Math.abs(x(c.log_chars) - vx);
      if (d < dist) { dist = d; best = c; }
    }
    if (best && dist < 24) onPick(best);
  });

  return {
    svg,
    setThreshold(k: number) {
      // Equal-length patches enter together, so some budgets cannot be reached exactly.
      const selected = cases.filter((c) => Math.round(c.length_rate * nCorrect) <= k);
      const correct = selected.filter((c) => !c.incorrect).length;
      const t = correct === nCorrect ? lo : correctByLength[correct].log_chars;
      const tx = x(t);
      threshold.setAttribute("x1", tx.toFixed(1));
      threshold.setAttribute("x2", tx.toFixed(1));
      shade.setAttribute("x", tx.toFixed(1));
      shade.setAttribute("width", Math.max(0, W - PAD - tx).toFixed(1));
      const incorrect = selected.filter((c) => c.incorrect).length;
      return { incorrect, correct };
    },
    mark(id: string | null) {
      const c = id ? cases.find((v) => v.id === id) : undefined;
      if (!c) { marker.setAttribute("visibility", "hidden"); return; }
      marker.setAttribute("cx", x(c.log_chars).toFixed(1));
      marker.setAttribute("cy", String(c.incorrect ? 10 : H - 10));
      marker.setAttribute("visibility", "visible");
    },
  };
}

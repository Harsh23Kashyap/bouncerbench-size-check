import "@fontsource/zilla-slab/600.css";
import "@fontsource-variable/karla";
import "./base.css";
import "./site.css";
import { checksChart, operatingPointChart, reproGrid, terciles } from "./chart";
import { loadData, type Case, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { buildStrip } from "./strip";

const PREFS_KEY = "bouncerbench-size-check";
const SAVED_EXAMPLE = "django__django-11333";
// three rows on a phone keep the inspector near two screens; fourteen on wider screens
const pageSize = () => (window.innerWidth < 640 ? 3 : 14);

type Theme = "system" | "light" | "dark";
interface Prefs { theme: Theme; repo: string; truth: string; outcome: string }
const DEFAULTS: Prefs = { theme: "system", repo: "all", truth: "all", outcome: "all" };

const main = document.querySelector<HTMLElement>("main")!;
const loadSection = document.querySelector<HTMLElement>("#load")!;
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const errorDetail = document.querySelector<HTMLElement>("#error-detail")!;

// Lucide icons (ISC), written out by resources/icon.py
const ICON = {
  download: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/></svg>',
  play: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z"/></svg>',
  pause: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="14" y="3" width="5" height="18" rx="1"/><rect x="5" y="3" width="5" height="18" rx="1"/></svg>',
  reset: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/></svg>',
  pin: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 17v5"/><path d="M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z"/></svg>',
  diff: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8a2.4 2.4 0 0 1 1.704.706l3.588 3.588A2.4 2.4 0 0 1 20 8v12a2 2 0 0 1-2 2z"/><path d="M9 10h6"/><path d="M12 13V7"/><path d="M9 17h6"/></svg>',
  arrowDown: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 5v14"/><path d="m19 12-7 7-7-7"/></svg>',
  x: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>',
};

const esc = (s: string) => s.replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]!);
const fmt = (n: number) => new Intl.NumberFormat("en").format(n);
const num = (s: string) => Number(s.replace(/,/g, ""));

let prefs: Prefs = readPrefs(PREFS_KEY, DEFAULTS);

function applyTheme(theme: Theme): void {
  if (theme === "system") document.documentElement.removeAttribute("data-theme");
  else document.documentElement.setAttribute("data-theme", theme);
  document.querySelectorAll<HTMLButtonElement>("[data-theme-choice]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.themeChoice === theme)));
}
if (!["system", "light", "dark"].includes(prefs.theme)) prefs = { ...prefs, theme: "system" };
applyTheme(prefs.theme);
document.querySelectorAll<HTMLButtonElement>("[data-theme-choice]").forEach((b) => b.addEventListener("click", () => {
  prefs = { ...prefs, theme: b.dataset.themeChoice as Theme };
  applyTheme(prefs.theme);
  writePrefs(PREFS_KEY, prefs);
}));

// Phone menu: a full-screen sheet under the bar, closed by any link, Escape or the button.
const toggle = document.querySelector<HTMLButtonElement>(".nav__toggle")!;
const setMenu = (open: boolean) => {
  toggle.setAttribute("aria-expanded", String(open));
  toggle.textContent = open ? "Close" : "Menu";
  document.documentElement.classList.toggle("menu-open", open);
};
const menuHeader = toggle.closest<HTMLElement>("header")!;
const updateHeaderHeight = () => document.documentElement.style.setProperty("--header-height", `${Math.ceil(menuHeader.getBoundingClientRect().height)}px`);
new ResizeObserver(updateHeaderHeight).observe(menuHeader);
updateHeaderHeight();
toggle.addEventListener("click", () => {
  const open = toggle.getAttribute("aria-expanded") !== "true";
  setMenu(open);
  if (open) menuHeader.querySelector<HTMLAnchorElement>(".nav__links a")?.focus();
});
document.addEventListener("focusin", (event) => {
  if (toggle.getAttribute("aria-expanded") === "true" && !menuHeader.contains(event.target as Node)) setMenu(false);
});
window.matchMedia("(min-width: 1024px)").addEventListener("change", (event) => { if (event.matches) setMenu(false); });
document.querySelectorAll<HTMLAnchorElement>(".nav__links a").forEach((a) => a.addEventListener("click", () => setMenu(false)));
document.addEventListener("keydown", (e) => { if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") { setMenu(false); toggle.focus(); } });

// The hero's one entrance: the h1, then each block under it, about 1.1 s, once; skipped under reduced motion.
function enterHero(hero: HTMLElement): void {
  if (reducedMotion.matches || !document.documentElement.classList.contains("m-enter")) return;
  const parts = [...hero.querySelectorAll<HTMLElement>("#hero-findings > *")];
  parts.forEach((el, i) => el.style.setProperty("--enter-delay", `${i * 60}ms`));
  hero.classList.add("is-entering");
  window.setTimeout(() => { hero.classList.remove("is-entering"); hero.classList.add("is-entered"); }, 1200);
}

// The nav marks the section on screen
function markCurrent(): void {
  const links = [...document.querySelectorAll<HTMLAnchorElement>(".nav__links a")];
  const targets = links.map((a) => document.querySelector<HTMLElement>(a.getAttribute("href")!)).filter((t): t is HTMLElement => !!t);
  if (!("IntersectionObserver" in window) || !targets.length) return;
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) {
      if (!e.isIntersecting) continue;
      links.forEach((a) => { if (a.getAttribute("href") === `#${e.target.id}`) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    }
  }, { rootMargin: "-45% 0px -50% 0px" });
  targets.forEach((t) => io.observe(t));
}

// The scroll section uses the tasteskill moments loader, copied unchanged into public/kit/moments.
async function mountMoments(): Promise<void> {
  try {
    const url = new URL("kit/moments/moments.js", document.baseURI).href;
    await import(/* @vite-ignore */ url);
  } catch {
    document.querySelectorAll<HTMLElement>("[data-moment]").forEach((el) => el.classList.add("mo-safe"));
  }
}

// Yields to the browser between phases, so no single task blocks input for long.
const nextTask = () => new Promise<void>((r) => window.setTimeout(r, 0));

async function render(data: StudyData): Promise<void> {
  const claims = new Map(data.claims.map((c) => [c.id, c]));
  const v = (id: string, i: number) => {
    const c = claims.get(id);
    if (!c || c.display_values[i] === undefined) throw new Error(`claim ${id} value ${i} missing`);
    return c.display_values[i];
  };
  const fbr = data.cohort.codex_false_bounce_rate;
  const nCor = data.cohort.correct;
  const ruleBounces = (c: Case) => c.control_a_rate <= fbr + 1e-12;
  const byId = new Map(data.cases.map((c) => [c.id, c]));
  const saved = byId.get(SAVED_EXAMPLE) ?? data.cases[0];
  const repos = [...new Set(data.cases.map((c) => c.repo))].sort();
  const label = (id: string) => `<span class="label-tag">Evidence: ${esc(claims.get(id)?.label ?? "")}</span>`;

  const testsLine = (c: Case) => {
    const t = c.tests;
    return `${t.f2p_pass} of ${t.f2p_pass + t.f2p_fail} fail-to-pass tests pass; ${fmt(t.p2p_pass)} of ${fmt(t.p2p_pass + t.p2p_fail)} pass-to-pass tests pass`;
  };
  const rateWords = (rate: number) => `${Math.round(rate * nCor)} of ${nCor}`;
  const diffstat = (c: Case) => {
    const items = c.files.map((f) => {
      const total = f.added + f.removed;
      const cells = 5;
      const add = total ? Math.round((f.added / total) * cells) : 0;
      const bar = Array.from({ length: cells }, (_, i) => `<span class="${i < add ? "add" : total ? "del" : ""}"></span>`).join("");
      return `<li><span class="path">${esc(f.path)}</span><span class="counts">+${fmt(f.added)} / -${fmt(f.removed)}</span><span class="bar" aria-hidden="true">${bar}</span></li>`;
    }).join("");
    return `<ul class="diffstat" aria-label="Files changed by the patch">${items}</ul>`;
  };
  const callCodex = (c: Case) => c.decisions.codex ? `<span class="call-stamp">bounced${c.forced ? " (tool error, forced bounce)" : ""}</span>` : "accepted";
  const callRule = (c: Case) => ruleBounces(c) ? `<span class="call-ctl">bounced</span>` : "accepted";
  const truthWords = (c: Case) => c.incorrect ? "incorrect (at least one SWE-bench test fails)" : "correct (every SWE-bench test passes)";
  const prNumber = (c: Case) => c.url.split("/").pop();

  // a narrower drawing on a phone keeps the bar labels at their set size instead of shrinking with the chart
  const BW = window.innerWidth < 640 ? 360 : 600;
  const BS = 56;
  const sections = `
  <section class="section" id="strip" aria-labelledby="strip-title">
    <div class="wrap">
      <h2 id="strip-title">The ${v("C1", 0)} evaluation patches of the study, by length</h2>
      <p class="section-lead">One tick per agent patch, shortest on the left. Incorrect patches stand above the line, correct ones hang below; long ticks are the ones Codex CLI bounced. The shaded band is what control B, patch length alone, bounces.</p>
      <div class="strip-frame" data-ui="strip">
        <ul class="strip-legend">
          <li><i class="key-codex"></i>Codex CLI bounced</li>
          <li><i class="key-other"></i>Codex CLI accepted</li>
          <li><i class="key-ctl"></i>control B threshold</li>
        </ul>
        <div id="strip-host"></div>
        <div class="strip-controls">
          <label for="threshold">False-bounce budget for control B, length alone
            <input id="threshold" type="range" min="0" max="${nCor}" step="1" value="${Math.round(fbr * nCor)}">
          </label>
          <button class="btn btn--secondary" type="button" id="play">${ICON.play}<span>Play the sweep</span></button>
          <button class="btn btn--secondary" type="button" id="reset">${ICON.reset}<span>Reset the sweep</span></button>
        </div>
        <p class="strip-readout" id="readout" aria-live="polite"></p>
        <p class="t-label" id="playstate">Sweep not started</p>
      </div>
    </div>
  </section>

  <section class="section" id="paper" data-moment="pinned-chapters" aria-labelledby="paper-title">
    <div class="wrap mo-pc__grid">
      <div class="mo-pc__text">
        <h2 id="paper-title">The BouncerBench paper on ${v("C6", 0)} output and ${v("C6", 2)} input tasks</h2>
        <ol class="mo-pc__steps">
          <li class="mo-pc__step">
            <h3>Bouncers refuse bad tickets and bad patches</h3>
            <p>An input bouncer refuses a ticket too vague to solve; an output bouncer refuses an agent's patch that is wrong. The tasks come from SWE-bench Verified.</p>
            <figure class="mo-pc__visual mo-pc__visual--lit" aria-label="Flow of one task through the two bouncers">
              <div class="flow" data-ui="flow">
                <p class="flow__step"><span class="t-label">Ticket, judged by the input bouncer</span><strong>${v("C6", 2)} input tasks, ${v("C6", 3)} rated vague</strong></p>
                <span class="flow__arrow">${ICON.arrowDown}</span>
                <p class="flow__step"><span class="t-label">Agent patch, judged by the output bouncer</span><strong>${v("C6", 0)} output tasks, ${v("C6", 1)} fail a test</strong></p>
                <span class="flow__arrow">${ICON.arrowDown}</span>
                <p class="flow__step"><span class="t-label">The output bouncer's call</span><span class="flow__out"><b class="call-ctl">accept</b><b class="call-stamp">bounce</b></span></p>
              </div>
            </figure>
          </li>
          <li class="mo-pc__step">
            <h3>How BouncerBench scores each decision</h3>
            <p>A patch is incorrect when any fail-to-pass or pass-to-pass test fails. Each bouncer gets macro F, the paper's O-Score, recall on bad items and false bounces on good ones.</p>
            <figure class="mo-pc__visual mo-pc__visual--lit" aria-label="How one output bouncer call is scored">
              <div class="sg-wrap"><div class="scoregrid" data-ui="scores">
                <span></span><span class="t-label">Bouncer bounced</span><span class="t-label">Bouncer accepted</span>
                <span class="t-label">Incorrect patch</span><p class="cell cell--hit"><b>True bounce</b>counts toward recall</p><p class="cell">Missed<b>wrong patch let through</b></p>
                <span class="t-label">Correct patch</span><p class="cell cell--false"><b>False bounce</b>good work refused</p><p class="cell">Spared<b>good patch kept</b></p>
              </div></div>
            </figure>
          </li>
        </ol>
      </div>
      <div class="mo-pc__visuals frame"></div>
    </div>
  </section>

  <section class="section" id="repro" aria-labelledby="repro-title">
    <div class="wrap">
      <h2 id="repro-title">Re-scoring Tables II and III from the released labels</h2>
      <div class="split">
        <div>
          <p>For this table replay, we re-scored the authors' saved bouncer calls with our metric code: all ${v("C5", 0)} cells of Tables II and III match at the printed precision. ${label("C5")}</p>
          <ul class="rows rows--small">
            <li><span>Rows re-scored</span><span>every row of Table II (input bouncers) and Table III (output bouncers: ${Object.values(data.bouncers).join(", ")})</span></li>
            <li><span>Metric code</span><span>written from the paper's definitions; on the development slice it agreed with scikit-learn's macro F and recall</span></li>
            <li><span>Rows shown</span><span>the two the study builds on, Codex CLI as an output bouncer and o4-mini as an input bouncer</span></li>
          </ul>
          <p><a class="link link--tap" href="https://arxiv.org/abs/2506.17812">Read the paper on arXiv</a></p>
        </div>
        <div class="repro-frame" data-ui="repro">
          <div class="repro-wrap" role="region" aria-label="Reproduced rows of Tables II and III" tabindex="0"><table class="repro">
            <thead><tr><th scope="col">Row and metric</th><th scope="col">Paper</th><th scope="col">Ours</th></tr></thead>
            <tbody>
              <tr><th scope="row">Codex CLI, macro F (III)</th><td>${v("C5", 1)}</td><td>${v("C5", 1)}</td></tr>
              <tr><th scope="row">Codex CLI, O-Score (III)</th><td>${v("C5", 2)}</td><td>${v("C5", 2)}</td></tr>
              <tr><th scope="row">Codex CLI, recall (III)</th><td>${v("C5", 3)}</td><td>${v("C5", 3)}</td></tr>
              <tr><th scope="row">Codex CLI, false bounces (III)</th><td>${v("C5", 4)}</td><td>${v("C5", 4)}</td></tr>
              <tr><th scope="row">o4-mini input, macro F (II)</th><td>${v("C5", 5)}</td><td>${v("C5", 5)}</td></tr>
            </tbody>
          </table></div>
          <ul class="strip-legend">
            <li><i class="key-rg"></i>re-scored value equals the printed one</li>
            <li><i class="key-codex"></i>printed in the table above</li>
          </ul>
          ${reproGrid(Object.entries(data.bouncers), [["out", "codex", 0], ["out", "codex", 1], ["out", "codex", 2], ["out", "codex", 3], ["in", "o4-mini", 0]])}
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="study" aria-labelledby="study-title">
    <div class="wrap">
      <h2 id="study-title">Comparing output bouncers with size and embedding controls on ${v("C1", 0)} evaluation tasks</h2>
      <div class="split">
        <div>
          <p>The paper notes that incorrect patches run longer and get bounced more. With the analysis frozen locally by hash first, we read each control at the bouncer's own false-bounce rate: for Codex CLI, ${v("C1", 5)} of ${v("C1", 6)}.</p>
          <div class="chart-scroll" role="region" aria-label="Recall bars at Codex CLI's false-bounce rate" tabindex="0"><svg class="bars" viewBox="0 0 ${BW} ${4 * BS - 12}" role="img" aria-label="Recall on incorrect patches at Codex CLI's false-bounce rate: Codex CLI ${v("C1", 4)}, control A ${v("C2", 2)}, control B, length alone, ${v("C7", 2)}, control C with code embeddings ${v("C21", 2)}">
            ${[["Codex CLI", v("C1", 4), `${v("C1", 2)} of ${v("C1", 3)}`, "bar-codex"], ["Control A", v("C2", 2), `${v("C2", 0)} of ${v("C2", 1)}`, "bar-ctl"], ["Control B, length alone", v("C7", 2), `${v("C7", 0)} of ${v("C7", 1)}`, "bar-len"], ["Control C, embeddings", v("C21", 2), `${v("C21", 0)} of ${v("C21", 1)}`, "bar-emb"]].map(([name, val, frac, cls], i) => `
              <text class="bars__name" x="0" y="${i * BS + 18}">${name}</text>
              <rect class="bars__track" x="0" y="${i * BS + 26}" width="${BW}" height="16" rx="2"/>
              <rect class="${cls}" x="0" y="${i * BS + 26}" width="${(Number(val) * BW).toFixed(1)}" height="16" rx="2"/>
              <text class="bars__val" x="${BW}" y="${i * BS + 18}" text-anchor="end">recall ${val}, ${frac}</text>`).join("")}
          </svg></div>
          <ul class="rows rows--small">
            <li><span>The controls</span><span>A: a cross-fitted logistic regression on ${v("C20", 0)} surface features (patch size, a test-path flag, ticket length) plus the repository, AUC ${v("C20", 1)}. B: patch length alone, AUC ${v("C20", 2)}. C: A plus code embeddings, AUC ${v("C20", 3)}.</span></li>
          </ul>
        </div>
        <figure class="chart chart-scroll" role="region" aria-label="Operating-point chart" tabindex="0">
          ${operatingPointChart({ controlA: data.curves.control_a, length: data.curves.length, rate: fbr, codexRecall: Number(v("C1", 4)), controlRecall: Number(v("C2", 2)), gapLabel: v("C3", 0), rateLabel: v("C1", 7) })}
        </figure>
      </div>
    </div>
  </section>

  <section class="section" id="gaps" aria-labelledby="gaps-title">
    <div class="wrap">
      <h2 id="gaps-title">Recall differences on the ${v("C1", 0)} tasks</h2>
      <div class="split">
        <div>
          <ul class="rows rows--small">
            <li><span>Codex CLI, controls A and B</span><span>${v("C3", 0)} over the better control, ${v("C3", 1)} interval ${v("C3", 2)} to ${v("C3", 3)} over ${v("C3", 4)} repository-cluster replicates, control scores held fixed ${label("C3")}</span></li>
            <li><span>Above chance</span><span>Chance recall is ${v("C4", 0)}; above it, control A gets ${v("C4", 1)} and Codex CLI ${v("C4", 2)}, a share of about ${v("C4", 3)}</span></li>
            <li><span>Codex CLI, controls A, B and C</span><span>${v("C21", 3)} over the best control, ${v("C21", 4)} interval ${v("C21", 5)} to ${v("C21", 6)}, scores held fixed; share above chance ${v("C22", 0)}. Control C rests on the sealed embeddings, which the clean rerun did not regenerate ${label("C21")}</span></li>
            <li><span>o4-mini</span><span>${v("C8", 2)} (${v("C8", 3)} interval ${v("C8", 4)} to ${v("C8", 5)}) at its own ${v("C8", 0)} of ${v("C8", 1)} false bounces; with control C, ${v("C8", 8)}, refit jackknife ${v("C8", 11)} to ${v("C8", 12)}, which includes zero</span></li>
            <li><span>Four other bouncers</span><span>${v("C9", 0)}, ${v("C9", 1)}, ${v("C9", 2)} and ${v("C9", 3)} false bounces, under the floor of ${v("C9", 4)}: inconclusive</span></li>
          </ul>
        </div>
        <div>
          <h3>How far the Codex CLI gap moves under each check</h3>
          ${checksChart([
            { name: "Cluster bootstrap, reported", note: `${v("C3", 0)} (${v("C3", 2)} to ${v("C3", 3)})`, value: v("C3", 0), lo: v("C3", 2), hi: v("C3", 3) },
            { name: "Refit, cluster jackknife", note: `${v("C3", 0)} (${v("C3", 5)} to ${v("C3", 6)})`, value: v("C3", 0), lo: v("C3", 5), hi: v("C3", 6) },
            { name: "Refit bootstrap", note: `${v("C3", 0)} (${v("C3", 7)} to ${v("C3", 8)})`, value: v("C3", 0), lo: v("C3", 7), hi: v("C3", 8) },
            { name: "Task-level bootstrap", note: `${v("C3", 0)} (${v("C15", 0)} to ${v("C15", 1)})`, value: v("C3", 0), lo: v("C15", 0), hi: v("C15", 1) },
            { name: `${v("C16", 0)} forced bounces as accepts`, note: v("C16", 1), value: v("C16", 1) },
            { name: "Control C added", note: `${v("C21", 3)} (${v("C21", 5)} to ${v("C21", 6)})`, value: v("C21", 3), lo: v("C21", 5), hi: v("C21", 6) },
            { name: "Drop one repository", note: `${v("C14", 0)} to ${v("C14", 1)}`, lo: v("C14", 0), hi: v("C14", 1), range: true },
          ], v("C3", 0))}
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="checks" aria-labelledby="checks-title">
    <div class="wrap">
      <h2 id="checks-title">Validation, reruns and secondary results for the 507-task gap</h2>
      <div class="split">
        <div>
          <div class="repro-frame ledger" data-ui="ledger" role="group" aria-label="Validator and rerun record">
            <ul class="ledger__rows">
              ${[
                ["First validator", `control A ${v("C10", 0)} of ${v("C10", 1)}, gap ${v("C10", 2)}: it left the ${v("C10", 3)} repository columns unscaled`, num(v("C10", 0)) / num(v("C10", 1)), "bar-len", label("C10")],
                ["Second validator, under AMENDMENT-1", `${v("C10", 4)} of ${v("C10", 1)} and ${v("C10", 5)} exactly; ${v("C12", 2)} of ${v("C12", 2)} checks passed, ${v("C12", 3)} of ${v("C12", 3)} planted corruptions rejected`, num(v("C10", 4)) / num(v("C10", 1)), "bar-ctl", label("C12")],
                ["Clean rerun", `${v("C13", 0)} of ${v("C13", 0)} fields matched within ${v("C13", 1)}`, 1, "bar-ctl", label("C13")],
                ["Amendment rerun", `${v("C13", 2)} of ${v("C13", 3)} fields agreed; the embedding runner was killed after ${v("C13", 4)} of ${v("C13", 5)} tasks`, num(v("C13", 4)) / num(v("C13", 5)), "bar-emb", ""],
              ].map(([name, text, frac, cls, tag]) => `<li><p><b>${name}</b> ${text} ${tag}</p><svg class="ledger__bar" viewBox="0 0 100 4" preserveAspectRatio="none" aria-hidden="true"><rect class="bars__track" width="100" height="4"/><rect class="${cls}" width="${(Number(frac) * 100).toFixed(1)}" height="4"/></svg></li>`).join("")}
            </ul>
          </div>
          <h3>Limits of the 507-task gap</h3>
          <p>Ground truth is any failing SWE-bench test, so some of Codex CLI's ${v("C1", 5)} false bounces may be right calls. The gap is against these three controls only. Intervals with fixed scores leave out the control's fitting; refit intervals put it back.</p>
          <h3>A relabelling we dropped, on ${v("C19", 1)} test-passing patches</h3>
          <p>Only ${v("C19", 0)} of ${v("C19", 1)} match a PatchDiff patch, and ${v("C19", 2)} of those is labelled incorrect. ${label("C19")}</p>
        </div>
        <div>
          <h3>Codex CLI by patch length, in thirds of the 507 tasks</h3>
          ${terciles([["Shortest third", v("C17", 0), v("C17", 1), v("C17", 2)], ["Middle third", v("C17", 3), v("C17", 4), v("C17", 5)], ["Longest third", v("C17", 6), v("C17", 7), v("C17", 8)]])}
          <h3>Codex CLI against o4-mini on the 507 tasks</h3>
          <p>Codex CLI's macro F beats o4-mini's by ${v("C18", 0)} (${v("C18", 1)} interval ${v("C18", 2)} to ${v("C18", 3)}) over ${v("C18", 4)} tasks where the two disagree.</p>
          <h3>A local bouncer on ${v("C23", 1)} cohort tasks</h3>
          <p>Qwen2.5-7B with ${v("C23", 0)} seeds bounced ${v("C23", 2)} to ${v("C23", 3)} of ${v("C23", 4)} wrong patches at ${v("C23", 5)} to ${v("C23", 6)} of ${v("C23", 7)} false bounces, under the floor, so inconclusive; seeds agree on ${v("C23", 8)} of ${v("C23", 1)}. ${label("C23")}</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="inspect" style="--h: 2" aria-labelledby="inspect-title">
    <div class="wrap">
      <h2 id="inspect-title">The inspector for one of the ${v("C1", 0)} evaluation patches</h2>
      <p class="section-lead">Pick a patch to see the tests behind its label, its size and all six calls. Pin one to compare, then export a case card.</p>
      <div class="filters" role="group" aria-label="Filter patches">
        <label for="f-repo">Repository
          <select id="f-repo"><option value="all">All ${v("C1", 1)} repositories</option>${repos.map((r) => `<option value="${esc(r)}">${esc(r)}</option>`).join("")}</select>
        </label>
        <label for="f-truth">Ground truth
          <select id="f-truth"><option value="all">All patches</option><option value="incorrect">Incorrect only</option><option value="correct">Correct only</option></select>
        </label>
        <label for="f-outcome">Codex CLI and control A
          <select id="f-outcome">
            <option value="all">Any outcome</option>
            <option value="codex-only">Codex CLI bounced, control A accepted</option>
            <option value="both">Both bounced</option>
            <option value="rule-only">Control A bounced, Codex CLI accepted</option>
            <option value="neither">Both accepted</option>
          </select>
        </label>
      </div>
      <div class="split inspector" data-ui="inspector">
        <div class="pane">
          <p class="t-label" id="list-count" aria-live="polite"></p>
          <ul class="case-list" id="case-list" aria-label="Matching patches"></ul>
          <div class="pager" id="pager">
            <button class="btn btn--secondary" type="button" id="prev">See earlier patches</button>
            <button class="btn btn--secondary" type="button" id="next">See later patches</button>
          </div>
          <div id="empty" hidden></div>
        </div>
        <div class="pane">
          <div class="btn-row btn-row--top">
            <button class="btn btn--secondary" type="button" id="pin">${ICON.pin}<span>Pin for comparison</span></button>
            <button class="btn btn--secondary" type="button" id="export">${ICON.download}<span>Download the case card</span></button>
          </div>
          <p class="t-label" id="action-note" aria-live="polite"></p>
          <div id="detail" aria-live="polite"></div>
          <div class="compare" id="compare" hidden></div>
        </div>
      </div>
      <p class="redaction">From the agent output, this page shows file paths and run names. The recorded email-and-phone scan found ${data.cohort.redactions} matches.</p>
    </div>
  </section>

  <section class="section" id="methods" aria-labelledby="methods-title">
    <div class="wrap">
      <h2 id="methods-title">Methods and evidence for the 507-task size check</h2>
      <ol class="pipeline" data-ui="pipeline" aria-label="How the size check was run, in order">
        <li><b>Released labels</b><span>per-task calls of six bouncers, re-scored</span></li>
        <li><b>Local seal</b><span>question, split and analysis hashed before the run</span></li>
        <li><b>${v("C1", 0)} evaluation tasks</b><span>from ${v("C1", 1)} repositories, dev slice set aside</span></li>
        <li><b>Three controls</b><span>read at each bouncer's own false-bounce rate</span></li>
        <li><b>Cluster bootstrap</b><span>${v("C3", 4)} replicates over whole repositories</span></li>
        <li><b>Clean rerun</b><span>${v("C13", 0)} of ${v("C13", 0)} fields matched; embeddings not regenerated</span></li>
      </ol>
      <div class="split">
        <div>
          <h3>Cohort and control fitting for the 507-task check</h3>
          <ul class="rows rows--plain">
            <li>One task in five, picked by a hash of its id, formed a development slice seen before the seal; the other ${v("C1", 0)} form the evaluation cohort, on which control A is cross-fitted.</li>
            <li>Controls A and C are fitted out of fold and read on their ROC curves; C was added by a dated amendment.</li>
            <li>The gap takes the best control in every replicate, which favours the controls; intervals resample the ${v("C1", 1)} repositories, and a cluster jackknife refits the controls.</li>
          </ul>
        </div>
        <div>
          <h3>Sources and evidence for the ${data.claims.length} claims</h3>
          <ul class="rows rows--plain">
            <li>Paper: N. S. Mathews and M. Nagappan, "Is Your Automated Software Engineer Trustworthy?", <a class="link" href="https://arxiv.org/abs/2506.17812">arXiv 2506.17812</a>, version 1.</li>
            <li>Released outputs: <a class="link" href="https://github.com/uw-swag/BouncerBench">uw-swag/BouncerBench</a> at commit 94c157d. It has no licence file, so only re-computed labels, counts and paths appear.</li>
            <li>Headline numbers come from the claims file, each with its evidence label; per-patch facts, from the released outputs.</li>
          </ul>
          <div class="btn-row"><button class="btn btn--secondary" type="button" id="export-claims">${ICON.download}<span>Download the ${data.claims.length} claims</span></button></div>
          <p class="t-label" id="claims-note" aria-live="polite"></p>
        </div>
      </div>
    </div>
  </section>`;

  loadSection.hidden = true;
  main.querySelector<HTMLElement>("#hero-card")!.outerHTML = `
      <aside class="saved card" data-ui="saved-patch" aria-label="Saved example patch">
        <p class="t-label">Saved example from the ${v("C1", 0)}-task cohort</p>
        <p class="card__title">${esc(saved.repo)} pull request ${esc(prNumber(saved) ?? "")}</p>
        ${diffstat(saved)}
        <dl class="verdicts">
          <dt class="saved-extra">SWE-bench tests</dt><dd class="saved-extra">${testsLine(saved)}</dd>
          <dt>Codex CLI</dt><dd>${callCodex(saved)}</dd>
          <dt>Control A</dt><dd>${callRule(saved)} at Codex CLI's rate<span class="saved-extra">; it bounces this patch only after ${rateWords(saved.control_a_rate)} false bounces</span></dd>
          <dt class="saved-extra">Control B, length alone</dt><dd class="saved-extra">${saved.length_rate <= fbr + 1e-12 ? `<span class="call-ctl">bounced</span>` : "accepted"} at Codex CLI's rate</dd>
          <dt class="saved-extra">Other bouncers</dt><dd class="saved-extra">${Object.entries(data.bouncers).filter(([k]) => k !== "codex").map(([k, name]) => `${name} ${saved.decisions[k] ? "bounced" : "accepted"}`).join("; ")}</dd>
        </dl>
        <button class="btn btn--secondary" type="button" id="open-saved">Open the saved patch</button>
      </aside>
`;
  loadSection.insertAdjacentHTML("afterend", sections);

  const claimsNote = main.querySelector<HTMLElement>("#claims-note")!;
  main.querySelector("#export-claims")!.addEventListener("click", () => {
    const file = "bouncerbench-size-check-claims.json";
    downloadJson(file, { kind: "bouncerbench claims list", claims: data.claims }, data, data.claims.map((c) => c.id));
    claimsNote.textContent = `Saved ${file}, ${data.claims.length} claims with their evidence labels and the data hash.`;
  });

  enterHero(main.querySelector<HTMLElement>(".hero")!);
  await nextTask();

  // Length strip and its sweep
  const strip = buildStrip(data.cases, nCor, (c) => select(c.id, true), window.innerWidth < 640 ? 640 : 1000);
  const host = main.querySelector<HTMLElement>("#strip-host")!;
  strip.svg.setAttribute("aria-label", `Strip of ${data.cases.length} evaluation patches ordered by length. Select a patch with the inspector below.`);
  host.append(strip.svg);
  const slider = main.querySelector<HTMLInputElement>("#threshold")!;
  const readout = main.querySelector<HTMLElement>("#readout")!;
  const playBtn = main.querySelector<HTMLButtonElement>("#play")!;
  const playState = main.querySelector<HTMLElement>("#playstate")!;
  const target = Math.round(fbr * nCor);
  const drawThreshold = (k: number) => {
    const r = strip.setThreshold(k);
    slider.value = String(k);
    readout.textContent = `Control B bounces ${r.incorrect} of ${data.cohort.incorrect} incorrect and ${r.correct} of ${nCor} correct patches.`
      + (r.correct < k ? " Equal-length patches enter together, so this budget leaves some unused." : "")
      + (k === target ? ` At this count Codex CLI bounced ${v("C1", 2)} of ${v("C1", 3)}.` : "");
  };
  let playing = false;
  const playback = new Playback(target + 1, 110, (i) => drawThreshold(i), (s) => {
    playing = s === "playing";
    playBtn.querySelector("span")!.textContent = s === "playing" ? "Pause the sweep" : "Play the sweep";
    playBtn.querySelector("svg")!.outerHTML = s === "playing" ? ICON.pause : ICON.play;
    playState.textContent = s === "playing" ? "Sweep playing" : s === "paused" ? `Sweep paused at ${slider.value} of ${nCor} correct patches` : "Sweep done: stopped at Codex CLI's false-bounce count";
  });
  playBtn.addEventListener("click", () => {
    if (playing) { playback.pause(); return; }
    if (Number(slider.value) >= target) playback.jump(0);
    else playback.jump(Number(slider.value));
    playback.play();
  });
  main.querySelector("#reset")!.addEventListener("click", () => { playback.pause(); drawThreshold(target); playState.textContent = "Sweep reset to Codex CLI's false-bounce count"; });
  slider.addEventListener("input", () => { playback.pause(); drawThreshold(Number(slider.value)); });
  const syncReduced = () => { if (reducedMotion.matches) playback.pause(); playBtn.hidden = reducedMotion.matches; };
  reducedMotion.addEventListener("change", syncReduced);
  syncReduced();
  drawThreshold(target);

  await nextTask();
  // Inspector
  const fRepo = main.querySelector<HTMLSelectElement>("#f-repo")!;
  const fTruth = main.querySelector<HTMLSelectElement>("#f-truth")!;
  const fOutcome = main.querySelector<HTMLSelectElement>("#f-outcome")!;
  const list = main.querySelector<HTMLUListElement>("#case-list")!;
  const count = main.querySelector<HTMLElement>("#list-count")!;
  const prev = main.querySelector<HTMLButtonElement>("#prev")!;
  const next = main.querySelector<HTMLButtonElement>("#next")!;
  const pager = main.querySelector<HTMLElement>("#pager")!;
  const empty = main.querySelector<HTMLElement>("#empty")!;
  const detail = main.querySelector<HTMLElement>("#detail")!;
  const pinBtn = main.querySelector<HTMLButtonElement>("#pin")!;
  const exportBtn = main.querySelector<HTMLButtonElement>("#export")!;
  const note = main.querySelector<HTMLElement>("#action-note")!;
  const compare = main.querySelector<HTMLElement>("#compare")!;
  const setIf = (el: HTMLSelectElement, value: string) => { if ([...el.options].some((o) => o.value === value)) el.value = value; };
  setIf(fRepo, prefs.repo); setIf(fTruth, prefs.truth); setIf(fOutcome, prefs.outcome);

  let page = 0;
  let selected: string | null = null;
  let pinned: string | null = null;

  const matches = () => data.cases.filter((c) => {
    if (fRepo.value !== "all" && c.repo !== fRepo.value) return false;
    if (fTruth.value === "incorrect" && !c.incorrect) return false;
    if (fTruth.value === "correct" && c.incorrect) return false;
    const cx = c.decisions.codex === 1;
    const ra = ruleBounces(c);
    switch (fOutcome.value) {
      case "codex-only": return cx && !ra;
      case "both": return cx && ra;
      case "rule-only": return !cx && ra;
      case "neither": return !cx && !ra;
      default: return true;
    }
  });

  const facts = (c: Case, files = false) => {
    const others = Object.entries(data.bouncers).filter(([k]) => k !== "codex").map(([k, name]) => `${name} ${c.decisions[k] ? "bounced" : "accepted"}`).join("; ");
    const added = c.files.reduce((s, f) => s + f.added, 0);
    const removed = c.files.reduce((s, f) => s + f.removed, 0);
    const hunks = c.files.reduce((s, f) => s + f.hunks, 0);
    // the four facts that decide the call stay in view; on a phone the rest fold under a disclosure
    const more = window.innerWidth >= 640 ? " open" : "";
    return `<dl class="pair-list">
      <dt>Ground truth</dt><dd>${truthWords(c)}</dd>
      <dt>Tests</dt><dd>${testsLine(c)}</dd>
      <dt>Codex CLI</dt><dd>${callCodex(c)}</dd>
      <dt>Control A</dt><dd>${callRule(c)} at Codex CLI's rate of ${Math.round(fbr * nCor)} of ${nCor}; it bounces this patch at a threshold with ${rateWords(c.control_a_rate)} false bounces</dd>
    </dl>
    <details class="more"${more}><summary>Repository, patch size, files and other decisions</summary><dl class="pair-list">
      <dt>Repository</dt><dd>${esc(c.repo)}, <a class="link" href="${esc(c.url)}">pull request ${esc(prNumber(c) ?? "")}</a></dd>
      <dt>Agent run</dt><dd>${esc(c.agent)}</dd>
      <dt>Patch size</dt><dd>${fmt(c.chars)} characters, ${c.files.length} ${c.files.length === 1 ? "file" : "files"}, ${hunks} ${hunks === 1 ? "hunk" : "hunks"}, +${fmt(added)} / -${fmt(removed)} lines${c.touches_tests ? ", touches a test file" : ""}</dd>
      <dt>Ticket length</dt><dd>${fmt(c.ticket_words)} words</dd>
      <dt>Control B, length alone</dt><dd>bounces this patch at a threshold with ${rateWords(c.length_rate)} false bounces</dd>
      <dt>Other bouncers</dt><dd>${others}</dd>
    </dl>${files ? `<p class="t-label">Files changed</p>${diffstat(c)}` : ""}</details>`;
  };

  function drawList(): void {
    const m = matches();
    const PAGE = pageSize();
    const pages = Math.max(1, Math.ceil(m.length / PAGE));
    page = Math.min(page, pages - 1);
    count.textContent = m.length ? `${m.length} of ${data.cases.length} patches match; page ${page + 1} of ${pages}` : `0 of ${data.cases.length} patches match`;
    const visible = m.slice(page * PAGE, page * PAGE + PAGE);
    list.innerHTML = visible.map((c) => `<li><button type="button" data-id="${esc(c.id)}" aria-current="${c.id === selected}">
      <span class="cid">${esc(c.id)}</span>
      <span class="cmeta">${c.incorrect ? "incorrect" : "correct"}; Codex CLI ${c.decisions.codex ? "bounced" : "accepted"}; control A ${ruleBounces(c) ? "bounced" : "accepted"}</span></button></li>`).join("");
    pager.hidden = pages <= 1;
    prev.disabled = page === 0;
    next.disabled = page >= pages - 1;
    empty.hidden = m.length > 0;
    empty.innerHTML = m.length ? "" : `<div class="k-empty">
      <div class="k-empty__art">${ICON.diff}</div>
      <div class="k-empty__copy"><p class="k-empty__h">No evaluation patch matches these filters</p>
      <p class="k-empty__p">Try another filter combination, or clear the filters to see all ${data.cases.length} patches.</p>
      <div><button class="btn btn--secondary" type="button" id="clear-filters">${ICON.x}Clear the filters</button></div></div></div>`;
    empty.querySelector("#clear-filters")?.addEventListener("click", () => {
      fRepo.value = "all"; fTruth.value = "all"; fOutcome.value = "all";
      onFilter();
      fRepo.focus();
    });
  }

  function drawDetail(): void {
    const c = selected ? byId.get(selected) : undefined;
    if (!c) {
      detail.innerHTML = `<p class="card__title">No patch selected</p><p>Choose a patch from the list or length strip to inspect, pin or download it.</p>`;
    } else {
      detail.innerHTML = `<p class="card__title">${esc(c.id)}</p>${facts(c, true)}`;
    }
    exportBtn.disabled = !c;
    pinBtn.disabled = !c;
    exportBtn.title = c ? "" : "Select a patch first";
    pinBtn.title = c ? "" : "Select a patch first";
    pinBtn.querySelector("span")!.textContent = c && pinned === c.id ? "Unpin the patch" : "Pin for comparison";
    drawCompare();
  }

  function drawCompare(): void {
    const a = pinned ? byId.get(pinned) : undefined;
    const b = selected ? byId.get(selected) : undefined;
    if (!a) { compare.hidden = true; compare.innerHTML = ""; return; }
    compare.hidden = false;
    if (!b || a.id === b.id) {
      compare.innerHTML = `<p class="card__title">Comparison</p><p>${esc(a.id)} is pinned. Select another patch to compare it side by side.</p>`;
      return;
    }
    compare.innerHTML = `<p class="card__title">Comparison with the pinned patch</p><div class="compare-grid">
      <div><p class="t-label">Pinned: ${esc(a.id)}</p>${facts(a)}</div>
      <div><p class="t-label">Selected: ${esc(b.id)}</p>${facts(b)}</div></div>`;
  }

  function select(id: string, scroll = false): void {
    if (!byId.has(id)) return;
    if (!matches().some((c) => c.id === id)) {
      fRepo.value = "all"; fTruth.value = "all"; fOutcome.value = "all";
      prefs = { ...prefs, repo: "all", truth: "all", outcome: "all" };
      writePrefs(PREFS_KEY, prefs);
    }
    selected = id;
    page = Math.floor(matches().findIndex((c) => c.id === id) / pageSize());
    strip.mark(id);
    note.textContent = "";
    drawList();
    drawDetail();
    const behavior: ScrollBehavior = reducedMotion.matches ? "auto" : "smooth";
    if (scroll) document.querySelector("#inspect")?.scrollIntoView({ behavior, block: "start" });
    else if (window.innerWidth < 1024) detail.scrollIntoView({ behavior, block: "start" });
  }

  function onFilter(): void {
    const filtered = matches();
    const index = filtered.findIndex((c) => c.id === selected);
    if (index < 0) selected = filtered[0]?.id ?? null;
    page = index < 0 ? 0 : Math.floor(index / pageSize());
    strip.mark(selected);
    prefs = { ...prefs, repo: fRepo.value, truth: fTruth.value, outcome: fOutcome.value };
    writePrefs(PREFS_KEY, prefs);
    drawList();
    drawDetail();
  }

  [fRepo, fTruth, fOutcome].forEach((el) => el.addEventListener("change", onFilter));
  prev.addEventListener("click", () => { page -= 1; drawList(); list.querySelector<HTMLButtonElement>("button")?.focus(); });
  next.addEventListener("click", () => { page += 1; drawList(); list.querySelector<HTMLButtonElement>("button")?.focus(); });
  list.addEventListener("click", (ev) => {
    const btn = (ev.target as HTMLElement).closest<HTMLButtonElement>("button[data-id]");
    if (btn?.dataset.id) select(btn.dataset.id);
  });
  pinBtn.addEventListener("click", () => {
    if (!selected) return;
    pinned = pinned === selected ? null : selected;
    note.textContent = pinned ? `${pinned} pinned. Select another patch to compare.` : "Comparison cleared.";
    drawDetail();
  });
  exportBtn.addEventListener("click", () => {
    const c = selected ? byId.get(selected) : undefined;
    if (!c) return;
    const other = pinned && pinned !== c.id ? byId.get(pinned) : undefined;
    const file = `bouncerbench-case-${c.id}.json`;
    downloadJson(file, {
      kind: "bouncerbench case card",
      case: c,
      compared_with: other ?? null,
      operating_point: { codex_false_bounces: Math.round(fbr * nCor), correct: nCor, codex_false_bounce_rate: fbr },
      calls: { codex: c.decisions.codex === 1, size_rule_a_at_codex_rate: ruleBounces(c), length_alone_at_codex_rate: c.length_rate <= fbr + 1e-12 },
    }, data, ["C1", "C2", "C3"]);
    note.textContent = `Saved ${file}. Check it with: python3 website/tools/check_export.py ${file}`;
  });
  main.querySelector("#open-saved")!.addEventListener("click", () => select(saved.id, true));

  // open on the saved example, so the inspector shows real evidence before the first click
  selected = saved.id;
  onFilter();
  markCurrent();
  void mountMoments();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading the saved results";
  errorBox.hidden = true;
  loadSection.hidden = false;
  try {
    const data = await loadData();
    await render(data);
    loadSection.remove();
    main.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    document.body.classList.add("settled");
  } catch (err) {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorDetail.textContent = `The file with the study's numbers could not be read: ${err instanceof Error ? err.message : "unknown error"}. Check the connection, then try again.`;
    errorBox.hidden = false;
    document.body.classList.add("settled");
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();

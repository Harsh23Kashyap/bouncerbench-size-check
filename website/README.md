# BouncerBench size check: website

A Vite and TypeScript site for the study. It shows the paper's question and scoring, the re-scored rows of Tables II and III, the size-only control results with their checks, and an inspector for the 507 evaluation patches with a case-card export.

- `npm install`, then `npm run build` writes `dist/`. `npm run check` ties every aggregate in `public/data.json` back to the sealed results and `claims.json`.
- `npm run data` rebuilds `public/data.json` from the released outputs and the sealed results (needs the package environment).
- `python3 tools/check_export.py <file>` checks an exported case card against the site data and the claims.
- `SITE_URL` sets the public address used by the Open Graph image and the canonical link. The build emits no sitemap and the page remains noindex. It defaults to `https://bouncerbench-size-check.pages.dev/`, the intended Cloudflare Pages project name, which has not been created yet; set it at deploy if the address differs.
- Headline numbers come from `../claims.json` (written into `index.html` at build time and read from `data.json` at run time); `claims-allow.txt` lists the one structural number (a licence version).

`SITE_BASE` defaults to `/` for a separate hosting domain. Set an absolute path prefix when hosting beneath one. The not-found page uses that same base for its home link and assets.

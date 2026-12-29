# BouncerBench size check: website

The site presents the paper’s scoring, the re-scored table rows, the size-control comparison and an inspector for 507 evaluation patches. Pin two saved cases to compare them, or download a case card for checking locally.

From the repository root:

```sh
npm --prefix website ci
SITE_URL=https://harsh-bouncerbench-size-check.dhruv249983.chatgpt.site/ npm --prefix website run build
npm --prefix website run check
npm --prefix website run preview
python3 -B website/tools/check_export.py /absolute/path/to/case-card.json
```

`npm run build` uses the bundled `public/data.json`; it does not fit controls or call a model. `npm run check` verifies its data hash, claims and saved aggregate counts. The case-card checker verifies the selected and compared cases, decisions and operating point against that saved data.

`SITE_URL` sets the canonical link and Open Graph image URL. The example uses the current hosted address; the retained build configuration otherwise defaults to the old proposed Cloudflare Pages address. No sitemap is emitted, and noindex is intentional. `SITE_BASE` defaults to `/`; use an absolute path prefix only when hosting beneath one. The not-found page uses that base for its home link and assets.

The optional `npm run data` command is a research-data projector. It requires the original Python environment, upstream clone, paper source and validation inputs, and refits controls. `build/check_projection.py --full` also invokes that projector. Neither is needed for a saved-data website build or the ordinary projection check.

Headline values are read from `../claims.json` at build time and `data.json` at runtime. `claims-allow.txt` records the permitted structural licence number. Model names in the results identify the paper’s evaluated systems.

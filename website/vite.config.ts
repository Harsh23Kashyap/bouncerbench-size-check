import { readFileSync } from "node:fs";
import { defineConfig, type Plugin } from "vite";

// The first screen's numbers are written into index.html at build time from claims.json, so they paint before
// data.json arrives. {{C3.2}} is display value 2 of claim C3; {{C3.label}} is its evidence label.
function claimsIntoHtml(): Plugin {
  return {
    name: "claims-into-html",
    transformIndexHtml(html) {
      const claims = JSON.parse(readFileSync(new URL("../claims.json", import.meta.url), "utf8")).claims as { id: string; label: string; display_values: string[] }[];
      const byId = new Map(claims.map((c) => [c.id, c]));
      return html.replace(/\{\{(C\d+)\.(\w+)\}\}/g, (_m, id: string, key: string) => {
        const c = byId.get(id);
        const value = c && (key === "label" ? c.label : c.display_values[Number(key)]);
        if (value === undefined) throw new Error(`claims.json has no ${id}.${key}`);
        return value;
      });
    },
  };
}

// SITE_URL: the public address for og:image, canonical and dist/sitemap.xml (kept for verify.mjs; PUBLIC_RELEASE and the deploy carry no sitemap); defaults to the intended, not yet created, Pages name
const SITE_URL = (process.env.SITE_URL ?? "https://bouncerbench-size-check.pages.dev/").replace(/\/?$/, "/");

function publicUrl(): Plugin {
  return {
    name: "public-url",
    transformIndexHtml(html, ctx) {
      if (!ctx.filename.endsWith("index.html")) return html;
      return html
        .replace('content="og-card.png"', `content="${SITE_URL}og-card.png"`)
        .replace("</head>", `  <link rel="canonical" href="${SITE_URL}">\n</head>`);
    },
  };
}

export default defineConfig({
  base: process.env.SITE_BASE ?? "./",
  plugins: [claimsIntoHtml(), publicUrl()],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});

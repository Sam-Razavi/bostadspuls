import { mkdirSync, readFileSync, writeFileSync } from "fs";
import { join, resolve } from "path";
import vue from "@vitejs/plugin-vue";
import { defineConfig, type Plugin, type ResolvedConfig } from "vite";
import { PAGES } from "./src/pages";

/**
 * GitHub Pages can't rewrite addresses, so a link such as /map only opens with status 200 if
 * there is a file for it. Every page gets a copy of index.html, both as map.html and as
 * map/index.html (for links ending in a slash). 404.html is shown for unknown addresses.
 */
function staticPages(): Plugin {
  let config: ResolvedConfig;
  return {
    name: "static-pages",
    apply: "build",
    configResolved(resolved) {
      config = resolved;
    },
    writeBundle() {
      if (config.env.VITE_STATIC_DATA !== "true") return;
      const out = resolve(config.root, config.build.outDir);
      const html = readFileSync(join(out, "index.html"));
      const municipalities: { region_code: string }[] = JSON.parse(
        readFileSync(join(config.publicDir, "data", "municipalities.json"), "utf-8")
      );
      const paths = new Set([
        ...PAGES.map((page) => page.path).filter((path) => path !== "/"),
        ...municipalities.map((m) => `/municipalities/${m.region_code}`),
      ]);
      for (const path of paths) {
        mkdirSync(join(out, path), { recursive: true });
        writeFileSync(join(out, `${path}.html`), html);
        writeFileSync(join(out, path, "index.html"), html);
      }
      writeFileSync(join(out, "404.html"), html);
    },
  };
}

export default defineConfig({
  // GitHub Pages serves the site from /<repository>/
  base: process.env.BASE_PATH || "/",
  plugins: [vue(), staticPages()],
  resolve: {
    alias: {
      "@": resolve(__dirname, "src"),
    },
  },
  server: {
    port: 5173,
  },
});

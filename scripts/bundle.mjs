import { build } from "esbuild";
import {
  readdirSync,
  mkdirSync,
  copyFileSync,
  readFileSync,
  writeFileSync,
} from "node:fs";
const out = "website/vendor/";
mkdirSync(out, { recursive: true });
const assets = {
  "inter.woff2":
    "@fontsource-variable/inter/files/inter-latin-wght-normal.woff2",
  "mono.woff2":
    "@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2",
  "worker.js": "@duckdb/duckdb-wasm/dist/duckdb-browser-mvp.worker.js",
  "db.wasm": "@duckdb/duckdb-wasm/dist/duckdb-mvp.wasm",
};
for (const [dst, src] of Object.entries(assets))
  copyFileSync("node_modules/" + src, out + dst);
for (const name of [
  "@fontsource-variable/inter",
  "@fontsource/ibm-plex-mono",
  "lucide-static",
  "highlight.js",
  "@duckdb/duckdb-wasm",
]) {
  const p =
    name === "@duckdb/duckdb-wasm"
      ? "assets/licenses/duckdb-wasm.txt"
      : "node_modules/" + name + "/LICENSE";
  copyFileSync(p, out + name.split("/").pop() + ".txt");
}
const icons =
  "moon sun bookmark bookmark-check dice-5 search arrow-right clock-3 chevron-right chevron-down arrow-left copy check terminal lightbulb play panel-top database files activity chart-no-axes-column refresh-ccw x code-xml radio shuffle share-2 book-open circle-check notebook-text list-filter arrow-up-right".split(
    " ",
  );
writeFileSync(
  out + "icons.js",
  "export default " +
    JSON.stringify(
      Object.fromEntries(
        icons.map((name) => [
          name,
          readFileSync(
            "node_modules/lucide-static/icons/" + name + ".svg",
            "utf8",
          ).replace("<svg", '<svg aria-hidden="true"'),
        ]),
      ),
    ),
);
for (const [file, contents] of [
  ["db", 'export * from "@duckdb/duckdb-wasm"'],
  [
    "syntax",
    'import hl from "highlight.js/lib/core"; import sql from "highlight.js/lib/languages/sql";hl.registerLanguage("sql",sql);export default hl;',
  ],
]) {
  const built = await build({
    metafile: true,
    stdin: { contents, resolveDir: process.cwd() },
    outfile: out + file + ".js",
    bundle: true,
    format: "esm",
    minify: true,
    legalComments: "linked",
  });

  const packages = new Set(
    Object.keys(built.metafile.inputs)
      .map((path) => path.match(/^node_modules\/(?:@[^/]+\/)?[^/]+/)?.[0])
      .filter(Boolean),
  );
  const notices = [];
  for (const pkg of [...packages].sort()) {
    const dir = readdirSync(pkg);
    for (const entry of dir.filter((n) =>
      /^(license|licence|notice)(\.txt|\.md)?$/i.test(n),
    )) {
      notices.push(
        pkg.slice("node_modules/".length) +
          " / " +
          entry +
          "\n" +
          readFileSync(pkg + "/" + entry, "utf8"),
      );
    }
  }
  writeFileSync(out + file + "-notices.txt", notices.join("\n\n"));
}

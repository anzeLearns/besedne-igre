// Gives every file in assets/ an address that changes with its content, so that
// no browser can mix new code with a picture or model it saved earlier.
// Run after changing anything in assets/:  npm run stamp
import { createHash } from "node:crypto";
import { readFileSync, readdirSync, writeFileSync } from "node:fs";

const root = new URL("../", import.meta.url);
const read = (path) => readFileSync(new URL(path, root), "utf8");

export function stamps() {
  const files = readdirSync(new URL("assets/", root), { recursive: true, withFileTypes: true }).filter((entry) => entry.isFile());
  const base = new URL("assets/", root).pathname;
  return Object.fromEntries(files
    .map((entry) => `${entry.parentPath}/${entry.name}`.replace(/\/+/g, "/").slice(base.length))
    .sort()
    .map((path) => [path, createHash("sha256").update(readFileSync(new URL(`assets/${path}`, root))).digest("hex").slice(0, 8)]));
}

// What the stamped files should contain.
export function stamped(marks = stamps()) {
  const mark = (text) => text.replace(/\.\/assets\/([\w./-]+)(\?[0-9a-f]+)?/g, (all, path) => (marks[path] ? `./assets/${path}?${marks[path]}` : all));
  const list = Object.entries(marks).map(([path, hash]) => `  "${path}": "${hash}"`).join(",\n");
  return {
    "src/assets.js": `// Written by tools/stamp.mjs (npm run stamp).\nconst STAMPS = {\n${list}\n};\n\nexport const asset = (path) => \`./assets/\${path}\${STAMPS[path] ? \`?\${STAMPS[path]}\` : ""}\`;\nexport const hasAsset = (path) => path in STAMPS;\n`,
    "styles.css": mark(read("styles.css")),
    "index.html": mark(read("index.html")),
    "manifest.webmanifest": mark(read("manifest.webmanifest"))
  };
}

if (process.argv[1] === new URL(import.meta.url).pathname) {
  for (const [path, text] of Object.entries(stamped())) writeFileSync(new URL(path, root), text);
  console.log("Assets are stamped.");
}

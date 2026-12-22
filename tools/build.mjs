// Copies the static site to /www for the iOS and Android shells.
import { cpSync, readFileSync, rmSync, writeFileSync } from "node:fs";

rmSync("www", { recursive: true, force: true });
for (const path of ["index.html", "styles.css", "manifest.webmanifest", "src", "vendor", "assets"]) {
  cpSync(path, `www/${path}`, { recursive: true });
}
// Web analytics stay on the website; the store apps make no network requests.
const html = readFileSync("www/index.html", "utf8");
writeFileSync("www/index.html", html.replace(/\s*<!-- web-only:start -->[\s\S]*?<!-- web-only:end -->/g, ""));
console.log("www/ is ready");

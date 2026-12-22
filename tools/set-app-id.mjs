// npm run app-id -- si.mojaigra.vislice
// Replaces the placeholder id everywhere. Do this before the first store upload;
// the id cannot be changed afterwards.
import { existsSync, mkdirSync, readdirSync, readFileSync, renameSync, rmdirSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";

const next = process.argv[2];
if (!/^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*)+$/.test(next || "")) {
  console.error("Uporaba: npm run app-id -- si.mojaigra.vislice  (male črke in številke, ločene s pikami)");
  process.exit(1);
}
const config = JSON.parse(readFileSync("capacitor.config.json", "utf8"));
const old = config.appId;
const java = (id) => `android/app/src/main/java/${id.replaceAll(".", "/")}/MainActivity.java`;

for (const file of [
  "capacitor.config.json",
  "android/app/build.gradle",
  "android/app/src/main/res/values/strings.xml",
  "ios/App/App.xcodeproj/project.pbxproj",
  java(old)
]) {
  if (existsSync(file)) writeFileSync(file, readFileSync(file, "utf8").replaceAll(old, next));
}
if (old !== next && existsSync(java(old))) {
  mkdirSync(dirname(java(next)), { recursive: true });
  renameSync(java(old), java(next));
  // Remove the folders of the old package if nothing else is left in them.
  for (let dir = dirname(java(old)); !dir.endsWith("/java") && !readdirSync(dir).length; dir = dirname(dir)) rmdirSync(dir);
}
console.log(`${old} -> ${next}`);

import assert from "node:assert/strict";
import { readFileSync, readdirSync } from "node:fs";
import { test } from "node:test";
import { asset } from "../src/assets.js";
import { stamped, stamps } from "../tools/stamp.mjs";

test("every asset address carries the mark of its content", () => {
  for (const [path, text] of Object.entries(stamped())) assert.equal(readFileSync(path, "utf8"), text, `${path} is out of date: npm run stamp`);
  for (const [path, mark] of Object.entries(stamps())) assert.equal(asset(path), `./assets/${path}?${mark}`);
});

test("the scripts never name an asset without its mark", () => {
  const files = readdirSync("src", { recursive: true }).filter((file) => file.endsWith(".js") && file !== "assets.js");
  for (const file of files) assert.ok(!readFileSync(`src/${file}`, "utf8").includes("./assets/"), file);
});

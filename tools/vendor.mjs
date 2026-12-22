// Bundles third-party code into /vendor so the site itself needs no build step.
import { build } from "esbuild";
import { copyFileSync, mkdirSync } from "node:fs";

mkdirSync("vendor", { recursive: true });
mkdirSync("assets/fonts", { recursive: true });

const common = { bundle: true, format: "esm", minify: true, target: "es2020", legalComments: "inline" };
await build({
  ...common,
  outfile: "vendor/three.js",
  stdin: {
    resolveDir: ".",
    contents: `
      export * from "three";
      export { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
      export { MeshoptDecoder } from "three/examples/jsm/libs/meshopt_decoder.module.js";
    `
  }
});
await build({
  ...common,
  outfile: "vendor/native.js",
  stdin: {
    resolveDir: ".",
    contents: `
      export { App } from "@capacitor/app";
      export { StatusBar, Style } from "@capacitor/status-bar";
      export { SplashScreen } from "@capacitor/splash-screen";
    `
  }
});

const fonts = [
  ["@fontsource/titan-one", "titan-one-latin-400-normal"],
  ["@fontsource/titan-one", "titan-one-latin-ext-400-normal"],
  ["@fontsource-variable/nunito", "nunito-latin-wght-normal"],
  ["@fontsource-variable/nunito", "nunito-latin-ext-wght-normal"]
];
for (const [pkg, file] of fonts) copyFileSync(`node_modules/${pkg}/files/${file}.woff2`, `assets/fonts/${file}.woff2`);

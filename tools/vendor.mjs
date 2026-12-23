// Bundles third-party code into /vendor so the site itself needs no build step.
import { build } from "esbuild";
import { copyFileSync, mkdirSync, readFileSync } from "node:fs";

mkdirSync("vendor", { recursive: true });
mkdirSync("assets/fonts", { recursive: true });

// The reflections come from skies with two or three plain colours. three.js filters
// them as if they were photographs, which stops the game for a moment in every world.
const LIGHTER = [["const MIN_SIZE = 256;", "const MIN_SIZE = 64;"], ["const GGX_SAMPLES = 256;", "const GGX_SAMPLES = 48;"]];
const lighterReflections = {
  name: "lighter-reflections",
  setup(bundler) {
    bundler.onLoad({ filter: /three\.module\.js$/ }, ({ path }) => {
      let contents = readFileSync(path, "utf8");
      for (const [from, to] of LIGHTER) {
        if (contents.split(from).length !== 2) throw new Error(`three.js has changed: "${from}" was not found once.`);
        contents = contents.replace(from, to);
      }
      return { contents, loader: "js" };
    });
  }
};

const common = { bundle: true, format: "esm", minify: true, target: "es2020", legalComments: "inline" };
await build({
  ...common,
  plugins: [lighterReflections],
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

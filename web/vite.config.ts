import { paraglideVitePlugin } from "@inlang/paraglide-js";
import { preact } from "@preact/preset-vite";
import { defineConfig } from "vite";
import { viteStaticCopy } from "vite-plugin-static-copy";
import { guides } from "./content.ts";

export default defineConfig({
  base: "./",
  publicDir: false,
  plugins: [
    preact(),
    paraglideVitePlugin({
      project: "../project.inlang",
      outdir: "../.cache/paraglide",
      strategy: ["baseLocale"],
      outputStructure: "locale-modules",
      emitTsDeclarations: true,
    }),
    guides(),
    // Keep the same relative URLs for downloads and the standalone examples.
    viteStaticCopy({
      targets: [
        "../fonts/maa4zoek3.ttf",
        "../fonts/maa4zoek3.woff2",
        "../fonts/maa4zoek3.css",
        "../examples/Styles.rtf",
        "../examples/Shuffled.rtf",
        "../examples/play.html",
        "../examples/record.html",
        "../examples/tiles.js",
        "../examples/web.html",
        "../experiments/table/index.html",
        "../experiments/table/maa4zoek3Table.ttf",
        "../experiments/table/maa4zoek3Table.woff2",
        "../licenses/I.Mahjong-LICENSE.md",
        "../licenses/OFL.txt",
        ...["commands", "installation", "playing", "scoring"].flatMap((page) => [
          `../docs/${page}.md`,
          `../docs/en/${page}.md`,
        ]),
      ].map((src) => ({ src, dest: "." })),
    }),
  ],
});

import { paraglideVitePlugin } from "@inlang/paraglide-js";
import { preact } from "@preact/preset-vite";
import { defineConfig } from "vite";
import { viteStaticCopy } from "vite-plugin-static-copy";
import { guides } from "./content";
import { discovery } from "./discovery";
import { fontDelivery } from "./font";

export default defineConfig({
  base: "./",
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
    discovery(),
    fontDelivery(),
    // Keep the same relative URLs for downloads and the standalone examples.
    viteStaticCopy({
      targets: [
        "../fonts/maa4zoek3.ttf",
        "../fonts/maa4zoek3.woff2",
        "../fonts/maa4zoek3.css",
        "../examples/web.html",
        "../licenses/I.Mahjong-LICENSE.md",
        "../licenses/OFL.txt",
        "../licenses/site-icons.txt",
      ].map((src) => ({ src, dest: "." })),
    }),
  ],
});

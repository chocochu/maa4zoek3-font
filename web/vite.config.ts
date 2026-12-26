import { paraglideVitePlugin } from "@inlang/paraglide-js";
import { preact } from "@preact/preset-vite";
import { defineConfig } from "vite";
import { viteStaticCopy } from "vite-plugin-static-copy";
import { guides } from "./content.ts";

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
    // Keep the same relative URLs for downloads and the standalone examples.
    viteStaticCopy({
      targets: [
        {
          src: [
            "../fonts/maa4zoek3.*",
            "../examples/*.{html,js,rtf}",
            "../experiments/table/*.{html,ttf,woff2}",
            "../licenses/*",
            "../docs/{,en/}*.md",
          ],
          dest: ".",
        },
      ],
    }),
  ],
});

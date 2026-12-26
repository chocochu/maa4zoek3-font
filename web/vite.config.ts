import { paraglideVitePlugin } from "@inlang/paraglide-js";
import { preact } from "@preact/preset-vite";
import { defineConfig } from "vite";
import { viteStaticCopy } from "vite-plugin-static-copy";
import { guides } from "./content.ts";
import { fontDelivery } from "./font.ts";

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
    fontDelivery(),
    // Keep the same relative URLs for downloads and the standalone examples.
    viteStaticCopy({
      targets: [
        ...[
          "../fonts/maa4zoek3.ttf",
          "../fonts/maa4zoek3.woff2",
          "../fonts/maa4zoek3.css",
          "../examples/Styles.rtf",
          "../examples/Shuffled.rtf",
          "../examples/web.html",
          "../licenses/I.Mahjong-LICENSE.md",
          "../licenses/OFL.txt",
        ].map((src) => ({ src, dest: "." })),
        ...["commands", "installation", "playing", "scoring"].flatMap((page) =>
          ["", "en/"].map((folder) => ({
            src: `../docs/${folder}${page}.md`,
            dest: ".",
            // Point the plain Markdown guides back to the deployed playground.
            transform: (text: string) =>
              text.replaceAll(/README(?:\.en)?\.md#playground/g, "index.html#playground"),
          })),
        ),
      ],
    }),
  ],
});

import { readdirSync } from "node:fs";
import { basename, resolve } from "node:path";
import type { Plugin } from "vite";

const cache = "public, max-age=31536000, immutable";
const isFont = (name: string) => name.startsWith("maa4zoek3-") && name.endsWith(".woff2");

export function fontDelivery(): Plugin {
  return {
    name: "mahjong-font-delivery",
    transformIndexHtml: {
      order: "pre",
      handler(_, { server }) {
        // Let Vite fingerprint the preload and @font-face together. In dev,
        // CSS uses an /@fs/ URL and a relative preload would download twice.
        if (server) return [];
        return [
          {
            tag: "link",
            injectTo: "head-prepend",
            attrs: {
              rel: "preload",
              href: "../fonts/maa4zoek3.woff2",
              as: "font",
              type: "font/woff2",
              crossorigin: true,
            },
          },
        ];
      },
    },
    generateBundle(_, bundle) {
      // Only the fingerprinted asset is immutable. The download URL is stable.
      const fonts = Object.keys(bundle).filter((file) => isFont(basename(file)));
      if (fonts.length !== 1) this.error("Expected one fingerprinted maa4zoek3 web font");
      this.emitFile({
        type: "asset",
        fileName: "_headers",
        source: `/${fonts[0]}\n  Cache-Control: ${cache}\n`,
      });
    },
    configurePreviewServer({ config, middlewares }) {
      const { outDir, assetsDir } = config.build;
      const files = readdirSync(resolve(config.root, outDir, assetsDir)).filter(isFont);
      middlewares.use(`/${assetsDir}`, (request, response, next) => {
        const path = request.url?.split("?")[0];
        if (files.some((file) => path === "/" + file)) response.setHeader("Cache-Control", cache);
        next();
      });
    },
  };
}

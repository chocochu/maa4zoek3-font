import { readFileSync } from "node:fs";
import type { Plugin } from "vite";
import { guidePages, guideText } from "./content";
import { pageInfo, pages, repository, site } from "./site";
import en from "./messages/en.json" with { type: "json" };
import zh from "./messages/zh-HK.json" with { type: "json" };

const languages = ["zh-HK", "en"] as const;
const catalogs = { "zh-HK": zh, en };
const image = site + "og.png";
const licenses = ["licenses/MIT.txt", "licenses/Apache-2.0.txt"] as const;

export function localize(html: string, locale: keyof typeof catalogs) {
  const copy = catalogs[locale];
  const page = pageInfo(locale, copy.page_title, copy.page_description, copy.page_image);
  const tags = {
    "og:type": "website",
    "og:site_name": "麻雀體 · maa4zoek3",
    "og:image": image,
    "og:image:type": "image/png",
    "og:image:width": "1200",
    "og:image:height": "630",
    "twitter:card": "summary_large_image",
    "twitter:image": image,
    ...page.meta,
  };
  const structured = {
    "@context": "https://schema.org",
    "@type": "WebSite",
    name: "麻雀體",
    alternateName: "maa4zoek3",
    url: site,
    inLanguage: languages,
    image,
    about: {
      "@type": "SoftwareSourceCode",
      name: "maa4zoek3",
      codeRepository: repository,
      programmingLanguage: ["Python", "TypeScript"],
      license: licenses.map((path) => site + path),
    },
  };
  const head = [
    `<title>${Bun.escapeHTML(page.title)}</title>`,
    `<link rel="canonical" href="${page.url}">`,
    ...languages.map(
      (lang) =>
        `<link rel="alternate" hreflang="${lang}" href="${new URL(pages[lang], site).href}">`,
    ),
    `<link rel="alternate" hreflang="x-default" href="${site}">`,
    ...Object.entries(tags).map(
      ([key, value]) =>
        `<meta ${key.startsWith("og:") ? "property" : "name"}="${key}" content="${Bun.escapeHTML(value)}">`,
    ),
    `<script type="application/ld+json">${JSON.stringify(structured)}</script>`,
  ];
  return html
    .replace('lang="zh-HK"', `lang="${locale}"`)
    .replace("<!-- page metadata -->", () => head.join("\n    "))
    .replace("<!-- page description -->", () => Bun.escapeHTML(copy.page_description))
    .replace("<!-- playground notice -->", () => Bun.escapeHTML(copy.page_noscript));
}

const read = (path: string) => readFileSync(new URL(path, import.meta.url), "utf8");

export function resources() {
  const files = new Map<string, string>();
  files.set(licenses[0], read("../LICENSE-MIT"));
  files.set(licenses[1], read("../LICENSE-APACHE"));
  files.set("robots.txt", `User-agent: *\nAllow: /\n\nSitemap: ${site}sitemap.xml\n`);
  const urls = languages.map(
    (locale) => `  <url><loc>${new URL(pages[locale], site).href}</loc></url>`,
  );
  files.set(
    "sitemap.xml",
    `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.join("\n")}
</urlset>
`,
  );

  const introduction = `# 麻雀體 · maa4zoek3

> ${zh.page_description}
> ${en.page_description}

Base URL: ${site}

- Regular · \`10k2p3s\` → 一萬、二筒、三索
- Wide / Board · \`開枱[852]摸\` / \`play[852] d\`

## 文件合集 · Complete guides

- [完整文件 · Full bilingual documentation](${site}llms-full.txt)`;
  const index = [introduction];
  const full = ["# 麻雀體 · maa4zoek3"];
  for (const locale of languages) {
    const folder = locale === "en" ? "docs/en/" : "docs/";
    const heading = locale === "en" ? "## English" : "## 廣東話";
    const links = [];
    full.push(heading);
    for (const name of [...guidePages, "compiler"]) {
      const path = folder + name + ".md";
      const url = site + path;
      // Source links in the compiler notes point outside the published docs.
      const source = read("../" + path).replaceAll(
        /\]\((?:\.\.\/)+(maa4zoek3\/[^)]+|CONTRIBUTING[^)]*\.md)\)/g,
        `](${repository}/blob/main/$1)`,
      );
      files.set(path, source);
      const text = guideText(source)
        .trim()
        .replaceAll(/^<!-- maa4zoek3:\w+ -->\n/gm, "")
        .replaceAll(/\]\(([^)\n]+)\)/g, (_, href: string) => `](${new URL(href, url).href})`);
      const [first, intro] = text.split("\n\n", 2);
      if (!first?.startsWith("# ") || !intro)
        throw new Error(`Missing title or summary in ${path}`);
      const title = first.replace(/^# (?:麻雀體 · )?/, "");
      const summary = intro.replaceAll(/\[([^\]]+)\]\([^)]+\)/g, "$1");
      links.push(`- [${title}](${url}) — ${summary}`);
      full.push(text.replaceAll(/^#(?=#* )/gm, "###"));
    }
    index.push(heading + "\n\n" + links.join("\n"));
  }
  index.push(`## Downloads and source

- [TTF](${site}fonts/maa4zoek3.ttf)
- [WOFF2](${site}fonts/maa4zoek3.woff2)
- [CSS](${site}fonts/maa4zoek3.css)
- [Source code](${repository}) (MIT OR Apache-2.0)
- [MIT](${site}${licenses[0]})
- [Apache 2.0](${site}${licenses[1]})
- [SIL Open Font License](${site}licenses/OFL.txt)
- [M+ Fonts License](${site}licenses/I.Mahjong-LICENSE.md)`);
  files.set("llms.txt", index.join("\n\n") + "\n");
  files.set("llms-full.txt", full.join("\n\n") + "\n");
  return files;
}

export function discovery(): Plugin {
  return {
    name: "mahjong-discovery",
    enforce: "post",
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const file = req.url?.split("?")[0]?.slice(1);
        if (file === pages.en) {
          req.url = "/index.html";
        } else if (file?.endsWith(".txt") || file?.endsWith(".xml") || file?.startsWith("docs/")) {
          const text = resources().get(file);
          if (text !== undefined) {
            const mime = file.endsWith(".xml")
              ? "application/xml"
              : file.endsWith(".md")
                ? "text/markdown"
                : "text/plain";
            res.setHeader("Content-Type", mime + "; charset=utf-8");
            res.end(text);
            return;
          }
        }
        next();
      });
    },
    transformIndexHtml(html, context) {
      if (!context.server) return undefined;
      return localize(html, context.originalUrl?.split("?")[0] === "/" + pages.en ? "en" : "zh-HK");
    },
    generateBundle(_, bundle) {
      const index = bundle["index.html"];
      if (index?.type !== "asset" || typeof index.source !== "string")
        throw new Error("Missing HTML entry");
      const template = index.source;
      index.source = localize(template, "zh-HK");
      const files = resources();
      files.set(pages.en, localize(template, "en"));
      for (const [fileName, source] of files) this.emitFile({ type: "asset", fileName, source });
    },
  };
}

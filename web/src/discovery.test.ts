import { expect, test } from "bun:test";
import { localize, resources } from "../discovery";
import { pages, site } from "../site";

const files = resources();

test("both languages have static metadata, reciprocal links and a shared preview", async () => {
  const template = await Bun.file("web/index.html").text();
  const image = new DataView(await Bun.file("web/public/og.png").arrayBuffer());
  const sitemap = files.get("sitemap.xml")!;
  expect(files.get("robots.txt")).toContain(site + "sitemap.xml");
  for (const locale of ["zh-HK", "en"] as const) {
    const html = localize(template, locale);
    const url = new URL(pages[locale], site).href;
    expect(html).toContain(`<html lang="${locale}">`);
    expect(html).toContain(`rel="canonical" href="${url}"`);
    expect(html).toContain(`property="og:url" content="${url}"`);
    expect(html).toContain(`property="og:image" content="${site}og.png"`);
    expect(html).toContain(`property="og:image:width" content="${image.getUint32(16)}"`);
    expect(html).toContain(`property="og:image:height" content="${image.getUint32(20)}"`);
    expect(sitemap).toContain(`<loc>${url}</loc>`);
    for (const [lang, path] of Object.entries(pages)) {
      expect(html).toContain(`hreflang="${lang}" href="${new URL(path, site).href}"`);
    }
  }
});

test("each guide is published, indexed and bundled with absolute links", () => {
  const index = files.get("llms.txt")!;
  const full = files.get("llms-full.txt")!;
  expect(index).toContain(site + "llms-full.txt");
  for (const path of new Bun.Glob("docs/**/*.md").scanSync(".")) {
    const source = files.get(path)!;
    expect(source).toBeDefined();
    expect(index).toContain(site + path);
    expect(full).toContain("##" + source.split("\n", 1)[0]);
  }
  expect(full).not.toContain("<!-- maa4zoek3:");
  for (const [, href] of (index + full).matchAll(/\]\(([^)\n]+)\)/g)) {
    const url = new URL(href!);
    if (
      url.href.startsWith(site) &&
      url.pathname.endsWith(".md") &&
      url.pathname.startsWith("/docs/")
    ) {
      expect(files.has(url.pathname.slice(1))).toBe(true);
    }
  }
});

import { m } from "../.cache/paraglide/messages.js";
import type { Locale } from "../.cache/paraglide/runtime.js";

// Include both languages locally so file:// and offline installs work.
const result = await Bun.build({
  entrypoints: ["web/playground.tsx"],
  target: "browser",
  format: "iife",
  minify: true,
});
if (!result.success) throw new AggregateError(result.logs, "Playground build failed");

async function guide(path: string) {
  // The site already has a language switch in its header.
  const markdown = (await Bun.file(path).text()).replace(
    /^\[(?:English|廣東話)\]\(.+?\.md\)\n\n/m,
    "",
  );
  return (
    Bun.markdown
      .html(markdown, { headings: { ids: true } })
      .replace(/^<h1 .*? · (.*?)<\/h1>/, "<h2>$1</h2>")
      // Cantonese headings carry explicit anchors shared with the English guide.
      .replaceAll(/<h([23]) id="[^"]*"><a id="([^"]+)"><\/a>/g, '<h$1 id="$2">')
      .replaceAll(/href="(?:\w+\.md)?#([^"]+)"/g, 'href="#$1"')
      .replaceAll(/href="(\w+)\.md"/g, 'href="#$1"')
      .replaceAll(/href="(?:\.\.\/)+/g, 'href="')
      .replaceAll(
        /href="((?:fonts|examples)\/[^"]+\.(?:ttf|woff2|css|rtf))"/g,
        'href="$1" download',
      )
      .replaceAll('href="index.html#', 'href="#')
      .replaceAll('href="index.html"', 'href="#playground"')
      .replaceAll("#counting-%E7%95%AA", "#counting")
      .replaceAll(
        /<h2 id="([^"]+)">(.+?)<\/h2>([\s\S]*?)(?=<h2 |$)/g,
        '<details id="$1"><summary>$2</summary>$3</details>',
      )
      .replaceAll("<table>", '<div class="scroll"><table>')
      .replaceAll("</table>", "</table></div>")
  );
}

// A cached font without the current stylistic sets can render a second rack
// in the warning row. Keep the page and its shaping assets in sync.
const webfont = await Bun.file("fonts/maa4zoek3.css").text();
let template = (await Bun.file("web/home.html").text()).replace(
  "/* webfont */",
  webfont.replace('url("maa4zoek3.woff2")', 'url("fonts/maa4zoek3.woff2")'),
);
for (const asset of ["fonts/maa4zoek3.woff2", "web/style.css", "examples/tiles.js"]) {
  const version = Bun.hash(await Bun.file(asset).arrayBuffer()).toString(16);
  template = template.replace(asset, `${asset}?v=${version}`);
}
const layout = template.slice(
  template.indexOf('<div id="site">'),
  template.lastIndexOf("</div>") + 6,
);
function isPageKey(key: string): key is Extract<keyof typeof m, `home_${string}`> {
  return key.startsWith("home_") && Object.hasOwn(m, key);
}
function sample(style: "Regular" | "Wide" | "Board", record: string, note: string, action: string) {
  // Keep English commands in one shaping run in WebKit, including offline.
  const ink = record.replaceAll(" ", "\u202f");
  const fontClass = style === "Regular" ? "maa4zoek3" : `maa4zoek3-${style.toLowerCase()}`;
  return `<section>
      <h3>${style}</h3>
      <p>${note}</p>
      <div class="sample" aria-hidden="true"><div class="${fontClass}">${ink}</div></div>
      <div class="sample-actions">
        <code>${record}</code>
        <a href="#playground" data-play="${record}" data-style="${style}">${action} ↑</a>
      </div>
    </section>`;
}
function specimens(locale: Locale) {
  const options = { locale };
  const deal = m.home_record({}, options) + m.home_order({}, options);
  return [
    sample(
      "Regular",
      m.home_sortedHand({}, options),
      m.home_regularNote({}, options),
      m.home_trySort({}, options),
    ),
    sample("Wide", deal, m.home_wideNote({}, options), m.home_tryWide({}, options)),
    sample("Board", deal, m.home_boardNote({}, options), m.home_tryBoard({}, options)),
  ].join("\n");
}
async function site(locale: Locale) {
  const folder = locale === "en" ? "docs/en" : "docs";
  const installation = await guide(`${folder}/installation.md`);
  const firstPlatform = installation.indexOf("<details ");
  if (firstPlatform < 0) throw new Error(`Missing installation steps for ${locale}`);
  const guides: string[] = [];
  for (const name of ["commands", "playing", "scoring"]) {
    guides.push(`<article id="${name}">${await guide(`${folder}/${name}.md`)}</article>`);
  }
  const html = layout
    .replaceAll(/{{(\w+)}}/g, (_, key: string) => {
      const message = `home_${key}`;
      if (!isPageKey(message)) throw new Error(`Missing translation: ${key}`);
      return m[message]({}, { locale });
    })
    .replace("<!-- specimens -->", () => specimens(locale))
    .replace("<!-- install intro -->", () => installation.slice(0, firstPlatform))
    .replace("<!-- install steps -->", () => installation.slice(firstPlatform))
    .replace("<!-- guides -->", () => guides.join("\n"));
  for (const [, id] of html.matchAll(/href="#([^"]+)"/g)) {
    if (id !== "top" && !html.includes(`id="${id}"`)) throw new Error(`Missing anchor #${id}`);
  }
  return html;
}
const hk = await site("zh-HK");
const en = await site("en");
const script = await result.outputs[0]!.text();
await Bun.write(
  "index.html",
  template
    .replace(layout, () => hk)
    .replace(
      "<!-- playground -->",
      () => `<template id="alternate">${en}</template>\n<script>${script}</script>`,
    ),
);

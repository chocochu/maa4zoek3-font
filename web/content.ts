import type { Plugin } from "vite";

function isCatalog(data: unknown): data is Record<string, string> {
  return (
    !!data &&
    typeof data === "object" &&
    !Array.isArray(data) &&
    Object.values(data).every((value) => typeof value === "string")
  );
}

async function messages(locale: string) {
  const data: unknown = await Bun.file(
    new URL(`./messages/${locale}.json`, import.meta.url),
  ).json();
  if (!isCatalog(data)) {
    throw new Error(`Expected a message catalog for ${locale}`);
  }
  return data;
}

// Paraglide falls back to the base language for missing translations.
const fields = (value: string) =>
  value
    .match(/\{\w+\}/g)
    ?.toSorted()
    .join();
function checkMessages(base: Record<string, string>, translation: Record<string, string>) {
  for (const key of new Set([...Object.keys(base), ...Object.keys(translation)])) {
    const a = base[key];
    const b = translation[key];
    if (!a?.trim() || !b?.trim() || fields(a) !== fields(b)) {
      throw new Error(`Check zh-HK and en translations and placeholders for ${key}`);
    }
  }
}

function guide(source: string) {
  // The site already has a language switch in its header.
  const markdown = source.replace(/^\[(?:English|廣東話)\]\(.+?\.md\)\n\n/m, "");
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
      .replaceAll(/href="README(?:\.en)?\.md#playground"/g, 'href="#playground"')
      .replaceAll('href="examples/web.html"', 'href="#styles"')
      .replaceAll("#counting-%E7%95%AA", "#counting")
      .replaceAll(
        /<h2 id="([^"]+)">(.+?)<\/h2>([\s\S]*?)(?=<h2 |$)/g,
        '<details id="$1"><summary>$2</summary>$3</details>',
      )
      .replaceAll("<table>", '<div class="scroll"><table>')
      .replaceAll("</table>", "</table></div>")
  );
}

// Imports stay in Vite's module graph so editing a guide updates the page.
export function guides(): Plugin {
  return {
    name: "mahjong-guides",
    enforce: "pre",
    async buildStart() {
      checkMessages(await messages("zh-HK"), await messages("en"));
    },
    transform(source, id) {
      if (!id.endsWith(".md")) return null;
      const html = guide(source);
      if (id.endsWith("/installation.md") && !html.includes("<details ")) {
        throw new Error(`Missing installation steps in ${id}`);
      }
      return `export default ${JSON.stringify(html)}`;
    },
  };
}

import type { Plugin } from "vite";

export const guidePages = [
  "tiles-and-hand-records",
  "playing",
  "commands",
  "house-rules",
  "scoring",
  "installation",
];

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

// A marked table is also a readable reference in the standalone Markdown.
// Only the input column is shaped. The other two columns stay plain text.
function illustration(kind: string, table: string) {
  const style = kind === "steps" ? "wide" : kind;
  if (style !== "wide" && style !== "score" && style !== "tiles") {
    throw new Error(`Unknown guide illustration: ${style}`);
  }
  const [header, , ...rows] = table.trim().split("\n");
  const title = header?.split("|")[1]?.trim();
  if (!title || !rows.length) throw new Error(`Empty guide illustration: ${table}`);
  const steps: string[] = [];
  const examples = rows.map((row) => {
    const match = row.match(/^\| ([^|]+) \| `([^`]+)` \| ([^|]+) \|$/);
    if (!match) throw new Error(`Expected a label, input and caption: ${row}`);
    const input = match[2]!;
    // Keep Cantonese moves together so the browser shapes the whole game in one run.
    if (kind === "steps") steps.push(input);
    const record = steps.length ? steps.join(/\p{Script=Han}/u.test(input) ? "" : " ") : input;
    return { label: match[1]!, record, caption: match[3]! };
  });
  return { style, title, examples };
}

export type Illustration = ReturnType<typeof illustration>;
export type GuideBlock = string | Illustration;

// The standalone guides link to each other. Each combined edition has its own navigation.
export function guideText(source: string) {
  return source.replaceAll("\r\n", "\n").replace(/^\[(?:English|廣東話)\]\(.+?\.md\)\n\n/m, "");
}

export function guide(source: string) {
  const figures: Illustration[] = [];
  const markdown = guideText(source).replaceAll(
    /^<!-- maa4zoek3:(\w+) -->\n((?:\|.*\|\n?)+)/gm,
    (_, style: string, table: string) => {
      const index = figures.push(illustration(style, table)) - 1;
      return `<!-- figure:${index} -->\n`;
    },
  );
  if (markdown.includes("<!-- maa4zoek3:")) throw new Error("Expected a guide example table");

  const html = Bun.markdown
    .html(markdown, { headings: { ids: true } })
    .replace(/^<h1 .*? · (.*?)<\/h1>/, "<h2>$1</h2>")
    // Cantonese headings carry explicit anchors shared with the English guide.
    .replaceAll(/<h([23]) id="[^"]*"><a id="([^"]+)"><\/a>/g, '<h$1 id="$2">')
    .replaceAll(/href="(?:[\w-]+\.md)?#([^"]+)"/g, 'href="#$1"')
    .replaceAll(/href="([\w-]+)\.md"/g, 'href="#$1"')
    .replaceAll(/href="(?:\.\.\/)+/g, 'href="')
    .replaceAll(/href="(fonts\/[^"]+\.(?:ttf|woff2|css))"/g, 'href="$1" download')
    .replaceAll('href="examples/web.html"', 'href="#styles"')
    .replaceAll("#counting-%E7%95%AA", "#counting")
    .replaceAll("<table>", '<div class="scroll"><table>')
    .replaceAll("</table>", "</table></div>");

  function blocks(body: string): GuideBlock[] {
    return body
      .split(/<!-- figure:(\d+) -->/)
      .map((part, index) => (index % 2 ? figures[Number(part)]! : part.trim()))
      .filter(Boolean);
  }
  const [intro, ...parts] = html.split(/<h2 id="([^"]+)">(.+?)<\/h2>/g);
  const sections = [];
  for (let i = 0; i < parts.length; i += 3) {
    sections.push({ id: parts[i]!, title: parts[i + 1]!, body: blocks(parts[i + 2]!) });
  }
  return { intro: blocks(intro!), sections };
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
      const page = guide(source);
      if (id.endsWith("/installation.md") && !page.sections.length) {
        throw new Error(`Missing installation steps in ${id}`);
      }
      return `export default ${JSON.stringify(page)}`;
    },
  };
}

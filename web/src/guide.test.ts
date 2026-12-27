import { expect, test } from "bun:test";
import { guide, guidePages } from "../content";
import { isGame } from "./rack";
import { keyParts } from "./keybinds";

async function readGuide(path: string) {
  const source = await Bun.file(path).text();
  const { intro, sections } = guide(source);
  const blocks = [...intro, ...sections.flatMap((section) => section.body)];
  const figures = blocks.filter((block) => typeof block !== "string");
  expect(figures.length).toBe(source.split("<!-- maa4zoek3:").length - 1);
  for (const { style, examples } of figures) {
    for (const { record } of examples) {
      expect(isGame(record)).toBe(style === "wide");
      const parts = keyParts(record, style === "wide" ? "game" : "hand");
      expect(parts.map((part) => part.text).join("")).toBe(record);
      expect(parts.filter((part) => !part.key && part.text.trim())).toEqual([]);
    }
  }
  return {
    anchors: sections.map((section) => section.id),
    examples: figures.map(({ style, examples }) => [style, examples.length]),
    figures,
  };
}

test("switching language preserves guide anchors and example choices", async () => {
  for (const page of guidePages) {
    const en = await readGuide(`docs/en/${page}.md`);
    const zh = await readGuide(`docs/${page}.md`);
    expect(en.anchors).toEqual(zh.anchors);
    expect(en.examples).toEqual(zh.examples);
  }
});

test("each step extends the same line through the recorded discard", async () => {
  for (const locale of ["zh-HK", "en"] as const) {
    const { figures } = await readGuide(locale === "en" ? "docs/en/playing.md" : "docs/playing.md");
    const records = figures[0]!.examples.map(({ record }) => record);
    expect(records.at(-1)).toBe(
      locale === "en" ? "play[205854] d x1m sp x9p" : "開枱[205854]摸打一萬南碰打九筒",
    );
    for (const [index, record] of records.entries()) {
      expect(record.startsWith(records[index - 1] ?? "")).toBe(true);
    }
  }
});

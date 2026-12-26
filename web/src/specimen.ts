import { append, newDeal, sortHand } from "./rack.ts";
import { move } from "./inputs.ts";

export type Example = { record: string; style: "Regular" | "Wide" | "Board" };

export function fontClass(style: Example["style"]) {
  return style === "Regular" ? "maa4zoek3" : "maa4zoek3-" + style.toLowerCase();
}

// The walkthrough needs a hand where South offers 五索.
function sampleGame(latin: boolean) {
  const draw = move(latin, true, "摸");
  return {
    continued: append(
      newDeal(latin, "205854"),
      latin,
      draw,
      move(latin, true, "打", ["一萬"]),
      move(latin, true, "碰", [], "南"),
      move(latin, true, "打", ["九筒"]),
    ),
    sorted: sortHand(append(newDeal(latin, "12345"), latin, draw), latin),
  };
}

export const demos = { "zh-HK": sampleGame(false), en: sampleGame(true) };

// U+202F maps to the same glyph as space, but WebKit keeps the words in
// one shaping run. Keep this substitution out of the source and saved URL.
export const joinedSpace = "\u202f";
export function displayText(text: string, joinWords: boolean) {
  return joinWords ? text.replaceAll(" ", joinedSpace) : text;
}

import { append, newDeal, sortHand } from "./rack";
import { move } from "./inputs";

export type Example = { record: string; style: "Regular" | "Wide" | "Board" };

export function fontClass(style: Example["style"]) {
  return style === "Regular" ? "maa4zoek3" : "maa4zoek3-" + style.toLowerCase();
}

export function sampleGame(latin: boolean) {
  const record = append(newDeal(latin, "12345"), latin, move(latin, true, "摸"));
  return sortHand(record, latin);
}

// U+202F maps to the same glyph as space, but WebKit keeps the words in
// one shaping run. Keep this substitution out of the source and saved URL.
export const joinedSpace = "\u202f";
export function displayText(text: string, joinWords: boolean) {
  return joinWords ? text.replaceAll(" ", joinedSpace) : text;
}

import { gameCodes, syntax, gameWords, ruleCodes, tileCodes } from "./tiles.ts";

export const tiles = Object.keys(tileCodes).slice(0, 34);
export const codes = tileCodes;
const hanCodes: Record<string, string> = {
  ...tileCodes,
  ...ruleCodes,
  計番: "score",
  排牌: "sort",
};
const rulePrefix = new RegExp(
  "^(?:" +
    Object.entries(ruleCodes)
      .map(([han, en]) => han + " ?|" + en + " ")
      .join("|") +
    ")+",
  "i",
);
export const hanNames = new RegExp(
  Object.keys(hanCodes)
    .toSorted((a, b) => b.length - a.length)
    .join("|"),
  "gu",
);
// Chrome splits 一萬3s into two shaping runs, 一萬3 and s. For mixed
// input, give the font one Latin run. Remember the source span of
// each translated tile so editing the rack preserves the user's text.
export function rackText(raw: string, caret: number) {
  const spans: { start: number; stop: number; index: number; end: number }[] = [];
  let text = "";
  let end = 0;
  let cursor = caret;
  if (/[a-z]/i.test(raw)) {
    for (const match of raw.matchAll(hanNames)) {
      const index = match.index;
      text += raw.slice(end, index);
      const start = text.length;
      if (text && !/\s$/.test(text)) text += " ";
      text += hanCodes[match[0]];
      end = index + match[0].length;
      if (end < raw.length && !/\s/.test(raw[end]!)) text += " ";
      spans.push({ start, stop: text.length, index, end });
      if (end <= caret) cursor = caret + text.length - end;
    }
  }
  text += raw.slice(end);
  // A displayed word like "green" is one source tile, 發. Edits
  // inside a translated tile replace the whole tile.
  function source(pos: number, edge = 0) {
    let offset = 0;
    for (const span of spans) {
      if (pos <= span.start) break;
      if (pos < span.stop) {
        if (edge === 0) edge = pos - span.start < span.stop - pos ? -1 : 1;
        return edge < 0 ? span.index : span.end;
      }
      offset = span.end - span.stop;
    }
    return pos + offset;
  }
  function range(start: number, stop: number): [number, number] {
    return start === stop ? [source(start), source(start)] : [source(start, -1), source(stop, 1)];
  }
  return { text, cursor, range };
}
export const handMove = new RegExp(
  Object.keys(syntax.handMoves).join("|") +
    "|\\b(?:" +
    Object.values(syntax.handMoves).join("|") +
    ")\\b",
  "i",
);
const latinOpening = syntax.play.join("|");
const opener = new RegExp(`(?:${latinOpening}) ?|${syntax.deals.join("|")}`);
const ticketOpener = new RegExp(`^(?:${latinOpening}|${syntax.deals[0]})`);
const digit = `[${syntax.digits}]`;
const lengths = syntax.lengths.map((n) => `${digit}{${n}}`).join("|");
const deal = new RegExp(`^(?:${opener.source})(?:${lengths})(?!${digit})`);
const handSort = new RegExp(
  `${syntax.handSort[0]}| (?:${syntax.handSort.slice(1).join("|")})\\b`,
  "gi",
);
export function isGame(raw: string) {
  const opening = raw.replace(rulePrefix, "");
  const ticket = opening.match(/^#[0-9]{6}#/);
  if (ticket) return ticketOpener.test(opening.slice(ticket[0].length).replace(rulePrefix, ""));
  return deal.test(opening);
}

const pending = [false, true].map((latin) => {
  const key = (han: string) => (latin ? gameCodes[han] : han);
  const suits = tiles.slice(0, 27).map((tile) => (latin ? codes[tile] : tile));
  const singles = ["打", "暗槓", "加槓"].map(key).join("|");
  return new RegExp(`(?:${singles}|${key("上")}(?:${suits.join("|")}){0,2})$`, "i");
});

export function needsTile(raw: string, latin: boolean) {
  return pending[Number(latin)]!.test(raw);
}

// Match the font's longest commands first, including unspaced records.
// Remove only sorts still on the stack. Removing a cancelled sort would
// redirect its undo to a real move.
const gameCommand = new RegExp(gameWords, "gi");
export function withoutSort(raw: string, board: boolean) {
  if (!board) return raw.replace(handSort, "");
  // GameSpace drops spaces before tokenizing. Map each command boundary
  // back to the source so a toggle preserves spacing and rule prefixes.
  const opening = opener.exec(raw);
  if (!opening) return raw;
  const start = opening.index + opening[0].length;
  const log = raw.slice(start);
  const offsets = [start];
  for (const char of log.matchAll(/\S/g)) offsets.push(start + char.index + 1);
  const stack: RegExpMatchArray[] = [];
  for (const match of log.replace(/\s/g, "").matchAll(gameCommand)) {
    if (syntax.undo.includes(match[0].toLowerCase())) stack.pop();
    else stack.push(match);
  }
  for (const command of stack.toReversed()) {
    if (syntax.sort.includes(command[0].toLowerCase())) {
      raw =
        raw.slice(0, offsets[command.index!]) +
        raw.slice(offsets[command.index! + command[0].length]);
    }
  }
  return raw;
}

export function shuffle() {
  const wall = Array.from({ length: 136 }, (_, i) => Math.floor(i / 4));
  return Array.from(
    { length: 13 },
    () => wall.splice(Math.floor(Math.random() * wall.length), 1)[0]!,
  )
    .map((i) => tiles[i])
    .join("");
}

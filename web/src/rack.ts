import { gameCodes, syntax, gameAliases, englishMoves, ruleCodes, tileCodes } from "./tiles.ts";

export const tiles = Object.keys(tileCodes).slice(0, 34);
const hanCodes: Record<string, string> = {
  ...tileCodes,
  ...ruleCodes,
  [syntax.score[0]!]: syntax.score[1]!,
  [syntax.handSort[0]!]: syntax.handSort[1]!,
};
// Both keyboards use short tile codes. Only move names differ between modes.
const handCodes: Record<string, string> = { ...gameCodes, ...syntax.handMoves };
export const code = (key: string, board: boolean) =>
  (board ? gameCodes : handCodes)[key] ?? tileCodes[key]!;

export function move(
  latin: boolean,
  board: boolean,
  action: string,
  picked: string[] = [],
  seat = "",
) {
  if (!latin) return seat + action + picked.join("");
  const prefix = seat ? code(seat, board).toLowerCase() : "";
  return [prefix + code(action, board), ...picked.map((tile) => code(tile, board))].join(
    board ? "" : " ",
  );
}

export function append(raw: string, latin: boolean, ...commands: string[]) {
  return [raw.trimEnd(), ...commands].join(latin ? " " : "");
}

const scoreSuffix = new RegExp(`(?:${syntax.score[0]}|\\b${syntax.score[1]})$`, "i");
export function requestScore(raw: string, latin: boolean) {
  return scoreSuffix.test(raw.trimEnd()) ? raw : append(raw, latin, syntax.score[Number(latin)]!);
}

export function sortHand(raw: string, latin: boolean) {
  return append(raw, latin, syntax.handSort[Number(latin)]!);
}
const rulePrefix = new RegExp(
  "^(?:" +
    Object.entries(ruleCodes)
      .map(([han, en]) => han + " ?|" + en + " ")
      .join("|") +
    ")+",
  "i",
);
const boardCodes: Record<string, string> = {
  ...Object.fromEntries(syntax.deals.map((word) => [word, syntax.play[0]!])),
  ...ruleCodes,
  ...gameAliases,
};

function words(codes: Record<string, string>) {
  return Object.keys(codes)
    .toSorted((a, b) => b.length - a.length)
    .join("|");
}
export const hanNames = new RegExp(words(hanCodes), "gu");
// Translate a partial discard only at the end of the record. Otherwise a
// fragment could turn an invalid command into a legal move.
const partial: Record<string, string> = syntax.discardPrefixes;
const boardNames = new RegExp(words(boardCodes) + "|(?:" + words(partial) + ")$", "gu");

// Chrome splits 一萬3s and 開枱[HK] into separate shaping runs. Translate
// only the display, keeping the original text and its selection for editing.
export function rackText(raw: string, caret: number, board = false) {
  const spans: { start: number; stop: number; index: number; end: number }[] = [];
  let text = "";
  let end = 0;
  let cursor = caret;
  if (/[a-z]/i.test(raw)) {
    const codes = board ? boardCodes : hanCodes;
    for (const match of raw.matchAll(board ? boardNames : hanNames)) {
      const index = match.index;
      text += raw.slice(end, index);
      const start = text.length;
      if (text && !/\s$/.test(text)) text += " ";
      text += codes[match[0]] ?? partial[match[0]];
      end = index + match[0].length;
      if (end < raw.length && !/\s/.test(raw[end]!) && raw[end] !== "[") text += " ";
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
const latinOpening = new RegExp(syntax.play.join("|"));
const opener = `(?:${latinOpening.source}) ?|${syntax.deals.join("|")}`;
const deal = new RegExp(`^(?:${opener})` + /\[([^[\]]+)\]/.source);
const unsupported = /[^ -~]/u;

export function unsupportedSeed(raw: string) {
  return raw.replace(rulePrefix, "").match(deal)?.[1]?.match(unsupported)?.[0];
}

export function latinInput(raw: string, opening: string) {
  return opening ? latinOpening.test(opening.split("[", 1)[0]!) : /[a-z]/i.test(raw);
}

const handSort = new RegExp(
  `${syntax.handSort[0]}| (?:${syntax.handSort.slice(1).join("|")})\\b`,
  "gi",
);
// Reset reuses the exact seed, including spaces, case and leading zeros.
export function gameOpening(raw: string) {
  const text = raw.replace(rulePrefix, "");
  const match = text.match(deal);
  if (!match || unsupported.test(match[1]!)) return "";
  return raw.slice(0, raw.length - text.length + match[0].length);
}

export function isGame(raw: string) {
  return !!gameOpening(raw);
}

// Digits stay in the same shaping run as either Cantonese or English commands.
export function newDeal(latin: boolean, seed = String(Math.floor(Math.random() * 100_000_000))) {
  return `${latin ? syntax.play[0] : syntax.deals[0]}[${seed}]`;
}

const pending = [false, true].map((latin) => {
  const key = (han: string) => (latin ? code(han, true) : han);
  const suits = tiles.slice(0, 27).map(key);
  const singles = ["打", "暗槓", "加槓"].map(key).join("|");
  return new RegExp(`(?:${singles}|${key("上")}(?:${suits.join("|")}){0,2})$`, "i");
});

export function needsTile(raw: string, latin: boolean) {
  return pending[Number(latin)]!.test(raw);
}

// Match the font's longest commands first, including unspaced records.
// Remove only sorts still on the stack. Removing a cancelled sort would
// redirect its undo to a real move.
const gameCommand = new RegExp(words(gameAliases) + "|" + englishMoves, "gi");
export function withoutSort(raw: string, board: boolean) {
  if (!board) return raw.replace(handSort, "");
  // GameSpace drops spaces before tokenizing. Map each command boundary
  // back to the source so a toggle preserves spacing and rule prefixes.
  const start = gameOpening(raw).length;
  if (!start) return raw;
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

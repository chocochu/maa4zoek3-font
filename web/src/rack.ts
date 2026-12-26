import { gameCodes, syntax, ruleCodes } from "./tiles.ts";
import {
  actions,
  choices,
  commandPattern,
  movePattern,
  readMove,
  tileInputs,
  tiles,
  tilePattern,
  verbKeys,
  dealPattern,
  unsupported,
} from "./inputs.ts";

// For mixed-script static text, prefer full wind and dragon names so
// adjacent English words cannot turn into ambiguous one-letter codes.
const hanCodes: Record<string, string> = {
  ...Object.fromEntries(
    tileInputs.flatMap((tile) =>
      tile.han.map((name) => [name, tile.han[0]!.length === 1 ? tile.names[0]! : tile.codes[0]!]),
    ),
  ),
  ...syntax.handMoves,
  ...ruleCodes,
  [syntax.score[0]!]: syntax.score[1]!,
  [syntax.handSort[0]!]: syntax.handSort[1]!,
};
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
  ...Object.fromEntries(actions.map(([name, key]) => [name!, key!])),
};

export const hanNames = new RegExp(choices(Object.keys(hanCodes)), "gu");
// Only translate a partial discard at the very end of the line.
const partial: Record<string, string> = { 打: gameCodes.打! };
for (const [i, rank] of syntax.ranks.entries()) {
  partial["打" + rank] = partial["打" + (i + 1)] = gameCodes.打 + String(i + 1);
}
const boardNames = new RegExp(
  movePattern +
    "|" +
    choices(Object.keys(boardCodes)) +
    "|(?:" +
    choices(Object.keys(partial)) +
    ")$",
  "giu",
);
function latinMove(word: string) {
  const parsed = readMove(word);
  return parsed ? parsed.code : (boardCodes[word] ?? partial[word]);
}

// Chrome splits 一萬3s and 開枱[HK] into separate shaping runs. Translate
// only the display, keeping the original text and its selection for editing.
export function rackText(raw: string, caret: number, board = false) {
  const spans: { start: number; stop: number; index: number; end: number }[] = [];
  let text = "";
  let end = 0;
  let cursor = caret;
  if (/[a-z]/i.test(raw)) {
    for (const match of raw.matchAll(board ? boardNames : hanNames)) {
      if (board && !/\p{Script=Han}/u.test(match[0])) continue;
      const index = match.index;
      text += raw.slice(end, index);
      const start = text.length;
      if (text && !/\s$/.test(text)) text += " ";
      text += board ? latinMove(match[0]) : hanCodes[match[0]];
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
const deal = new RegExp("^" + dealPattern);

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

// Consume complete moves first. The c in x1c belongs to 一萬 and
// must never prompt for the first tile of a new chow.
const required = syntax.tileMoves.filter((name) => !syntax.actions.includes(name));
const unfinished =
  choices(required.flatMap(verbKeys)) + `|(?:${choices(verbKeys(syntax.chow))})${tilePattern}{0,2}`;
const pending = new RegExp(`${commandPattern}|(${unfinished})$`, "gi");
export function needsTile(raw: string) {
  const moves = raw.slice(gameOpening(raw).length).replace(/\s/g, "");
  return !!Array.from(moves.matchAll(pending)).at(-1)?.[1];
}

// Match the font's longest commands first, including unspaced records.
// Remove only sorts still on the stack. Removing a cancelled sort would
// redirect its undo to a real move.
const gameCommand = new RegExp(commandPattern, "gi");
const undo = actions.find(([name]) => name === "返去")!;
const sort = actions.find(([name]) => name === syntax.handSort[0])!;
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
    if (undo.includes(match[0].toLowerCase())) stack.pop();
    else stack.push(match);
  }
  for (const command of stack.toReversed()) {
    if (sort.includes(command[0].toLowerCase())) {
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

import { gameCodes, syntax } from "./tiles.ts";

// The font and site share tile parts. Long names are for standalone
// hands. Every verb in a game accepts the same short forms.
export type Tile = { han: string[]; codes: string[]; names: string[] };
export const tileInputs: Tile[] = syntax.suits.flatMap((suit) =>
  syntax.ranks.map((rank, i) => {
    const digit = String(i + 1);
    return {
      han: [rank, digit].flatMap((n) => suit.han.map((name) => n + name)),
      codes: suit.codes.map((suffix) => digit + suffix),
      names: suit.names.flatMap((name) => [
        digit + name,
        digit + " " + name,
        syntax.numbers[i] + " " + name,
      ]),
    };
  }),
);
for (const honour of syntax.honours) {
  tileInputs.push({ han: honour.han, codes: [honour.code], names: honour.names });
}

export const tiles = tileInputs.map((tile) => tile.han[0]!);
const tileCodes = Object.fromEntries(tileInputs.map((tile) => [tile.han[0]!, tile.codes[0]!]));
// Both keyboards use short tile codes. Only move names differ between modes.
const seats: Record<string, string> = syntax.seats;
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
  const prefix = seat ? seats[seat]! : "";
  return [prefix + code(action, board), ...picked.map((tile) => code(tile, board))].join(
    board ? "" : " ",
  );
}

export function shortForms(tile: Tile) {
  return [...tile.han, ...tile.codes];
}
export function choices(words: string[]) {
  return words.toSorted((a, b) => b.length - a.length).join("|");
}

const extra: Record<string, string[]> = syntax.extra;
export const actions = syntax.actions.map((name) => [
  name,
  gameCodes[name]!,
  ...(extra[name] ?? []),
]);
for (const seat of Object.keys(syntax.seats)) {
  for (const action of syntax.claims)
    actions.push([seat + action, move(true, true, action, [], seat)]);
}

const tileByKey = new Map<string, Tile>();
for (const tile of tileInputs) {
  for (const alias of shortForms(tile)) tileByKey.set(alias.toLowerCase(), tile);
}
const verbs = [...syntax.tileMoves, syntax.chow];
const verbByKey = new Map(verbs.map((name) => [code(name, true), name]));
export const verbKeys = (name: string) => [name, code(name, true)];
export const tilePattern = `(?:${choices([...tileByKey.keys()])})`;
const single = choices(syntax.tileMoves.flatMap(verbKeys));
const chow = choices(verbKeys(syntax.chow));
export const movePattern = `(?:${single})${tilePattern}|(?:${chow})${tilePattern}{3}`;
export const commandPattern = movePattern + "|" + choices(actions.flat());

const completeMove = new RegExp(`^(?:${movePattern})$`, "i");
const verb = new RegExp(`^(?:${single}|${chow})`, "i");
const argument = new RegExp(tilePattern, "gi");

// Preserve argument order. The font checks legality against the actual hand.
export function readMove(text: string) {
  if (!completeMove.test(text)) return undefined;
  const key = verb.exec(text)![0];
  const action = verbByKey.get(key.toLowerCase()) ?? key;
  const picked = text
    .slice(key.length)
    .match(argument)!
    .map((word) => tileByKey.get(word.toLowerCase())!);
  const names = picked.map((tile) => tile.han[0]!);
  return {
    action,
    tiles: picked,
    title: move(false, true, action, names),
    code: move(true, true, action, names),
  };
}

// Keep the original bytes of a bracketed seed out of all alias lookups.
export const openers = [...syntax.deals, ...syntax.play];
export const dealPattern =
  `(?:${syntax.deals.join("|")}|(?:${syntax.play.join("|")}) ?)` + /\[([^[\]]+)\]/.source;
export const unsupported = /[^ -~]/u;

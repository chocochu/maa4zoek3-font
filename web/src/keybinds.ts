import { ruleCodes, syntax } from "./tiles.ts";
import {
  actions,
  dealPattern,
  openers,
  unsupported,
  choices,
  movePattern,
  readMove,
  shortForms,
  tileInputs,
  verbKeys,
  type Tile,
} from "./inputs.ts";

type Scope = "tile" | "record" | "game" | "north" | "rule" | "deal";
type Group = { scope: Scope; inputs: string[] };
type Binding = {
  title: string;
  groups: Group[];
  tile?: Tile;
  move?: NonNullable<ReturnType<typeof readMove>>;
};
const bindings = new Map<string, Binding>();
const handWords: string[] = [];
const han = /\p{Script=Han}/u;

// In a standalone hand only a capital S means South.
const normalize = (word: string) => (word === "S" ? word : word.toLowerCase());

function add(scope: Scope, inputs: string[], tile?: Tile) {
  const title = inputs[0]!;
  const binding: Binding = bindings.get(title) ?? { title, groups: [] };
  if (tile) binding.tile = tile;
  binding.groups.push({ scope, inputs });
  for (const word of inputs) {
    bindings.set(normalize(word), binding);
    if (scope !== "game") handWords.push(word);
  }
}

for (const tile of tileInputs) add("tile", [...shortForms(tile), ...tile.names], tile);
for (const pair of Object.entries(ruleCodes)) add("rule", pair);
for (const pair of Object.entries(syntax.handMoves)) add("record", pair);
for (const words of [syntax.handSort, syntax.score]) add("record", words);
for (const words of actions) add("game", words);
for (const name of [...syntax.tileMoves, syntax.chow]) {
  if (!syntax.actions.includes(name)) add("game", verbKeys(name));
}

// An unqualified claim refers to North. Bare win also confirms self-draw.
for (const action of syntax.claims) {
  const north = bindings.get("北" + action)!;
  const bare = bindings.get(action)!;
  const qualified = north.groups[0]!.inputs;
  bare.groups.push({ scope: "north", inputs: qualified });
  north.groups = [{ scope: "north", inputs: [...qualified, ...verbKeys(action)] }];
}

const opening = new RegExp("^" + dealPattern + "$");

export function bindingFor(word: string): Binding | undefined {
  const simple = bindings.get(normalize(word));
  if (simple) return simple;
  const start = opening.exec(word);
  if (openers.includes(word) || (start && !unsupported.test(start[1]!))) {
    const inputs = openers.map((key) => key + "[" + (start?.[1] ?? "seed") + "]");
    return { title: syntax.deals[0]!, groups: [{ scope: "deal", inputs }] };
  }
  const move = readMove(word);
  if (!move) return undefined;
  return { title: move.title, groups: [], move };
}

// Protect bracketed seeds before scanning for commands or tiles.
const game = new RegExp(`${dealPattern}|${movePattern}|${choices([...bindings.keys()])}`, "iyu");
const hand = new RegExp(choices(handWords), "iyu");
// In prose, 南家 is a player. Avoid treating 碰南家嘅五索 as a
// command to claim 南. Explicit commands in code use the full parser.
const phrases = [...bindings.keys()].filter((word) => word.length > 1 && han.test(word));
const names = choices(tileInputs.flatMap((tile) => tile.han));
const honours = syntax.honours.map((tile) => tile.han[0]).join("");
const english = [
  ...Object.values(syntax.handMoves),
  ...actions.flat(),
  ...syntax.honours.flatMap((tile) => tile.names.slice(1)),
  ...syntax.handSort,
  ...syntax.score,
].filter((word) => /^[a-z ]{3,}$/.test(word));
const mentions = new RegExp(
  [
    dealPattern,
    choices([...phrases, ...syntax.deals]),
    `(?:打|上|摸|食)(?=(?:${names})(?!家))`,
    `(?<!\\p{Script=Han})[${honours}打食上過摸碰槓](?!\\p{Script=Han})`,
    `(?<=[隻到咗嘅打摸食碰槓係、])[${honours}](?!家|圈|位)`,
    /[碰槓]|(?<!自)[摸打上](?=牌)/.source,
    `(?<![\\w-])(?:${choices(english)})(?![\\w-])`,
  ].join("|"),
  "giu",
);

export type Part = { text: string; key: boolean };
export type Context = "prose" | "hand" | "game";

export function keyParts(text: string, context: Context): Part[] {
  const plain = [{ text, key: false }];
  if (!text.trim()) return plain;
  const exact = context === "prose" ? undefined : bindingFor(text);
  if (exact && (context === "game" || !exact.move || !han.test(text))) return [{ text, key: true }];
  const parts: Part[] = [];
  let end = 0;
  function push(index: number, word: string) {
    if (index > end) parts.push({ text: text.slice(end, index), key: false });
    parts.push({ text: word, key: true });
    end = index + word.length;
  }
  if (context === "prose") {
    for (const match of text.matchAll(mentions)) {
      if (bindingFor(match[0])) push(match.index, match[0]);
    }
  } else {
    // Failed examples like 3k, filenames and feature tags stay plain.
    const pattern = context === "hand" && !text.includes("[") ? hand : game;
    while (end < text.length) {
      const index = text.slice(end).search(/\S/);
      if (index < 0) break;
      pattern.lastIndex = end + index;
      const match = pattern.exec(text);
      if (!match || !bindingFor(match[0])) return plain;
      push(match.index, match[0]);
    }
  }
  if (end < text.length) parts.push({ text: text.slice(end), key: false });
  return parts;
}

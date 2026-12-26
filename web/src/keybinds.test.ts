import { expect, test } from "bun:test";
import { actions, move, shortForms, tileInputs, verbKeys } from "./inputs.ts";
import { bindingFor, keyParts, type Context } from "./keybinds.ts";
import { ruleCodes, syntax } from "./tiles.ts";

function keys(text: string, context: Context) {
  const parts = keyParts(text, context);
  expect(parts.map((part) => part.text).join("")).toBe(text);
  return parts.filter((part) => part.key).map((part) => part.text);
}

test("each tile has one identity across Chinese, shorthand and long names", () => {
  expect(tileInputs).toHaveLength(34);
  for (const tile of tileInputs) {
    for (const alias of [...shortForms(tile), ...tile.names]) {
      expect(bindingFor(alias)?.tile).toBe(tile);
    }
  }
  for (const alias of ["10k", "10K", "10 k", "10,000", "1萬", "one character"]) {
    expect(bindingFor(alias)?.title).toBe("一萬");
  }
  expect(bindingFor("S")?.title).toBe("南");
  expect(bindingFor("s")).toBeUndefined();
  expect(keys("10k2p3s東南西北中發白", "hand")).toEqual([
    "10k",
    "2p",
    "3s",
    "東",
    "南",
    "西",
    "北",
    "中",
    "發",
    "白",
  ]);
});

test("the keyboard and guide compose every one-tile command from the same parts", () => {
  for (const action of syntax.tileMoves) {
    for (const tile of tileInputs) {
      const primary = move(true, true, action, [tile.han[0]!]);
      for (const verb of verbKeys(action)) {
        for (const alias of shortForms(tile)) {
          expect(bindingFor(verb + alias)?.move?.code).toBe(primary);
        }
      }
    }
  }
  expect(bindingFor("p8b")?.title).toBe("碰八索");
  expect(bindingFor("暗槓2餅")?.move?.code).toBe("ck2p");
  expect(bindingFor("xone dot")).toBeUndefined();
});

test("a chow uses the same short forms in each slot and preserves the claimed tile", () => {
  for (const suit of syntax.suits) {
    const run = tileInputs.filter((tile) => tile.han[0]!.endsWith(suit.han[0]!)).slice(0, 3);
    for (const [i, tile] of run.entries()) {
      for (const alias of shortForms(tile)) {
        for (const verb of verbKeys(syntax.chow)) {
          const input = verb + run.map((item, j) => (i === j ? alias : item.codes[0])).join("");
          expect(bindingFor(input)?.move?.tiles).toEqual(run);
        }
      }
    }
  }
  expect(bindingFor("c40k3w2c")?.title).toBe("上四萬三萬二萬");
  expect(bindingFor("上4萬2w30,000")?.move?.code).toBe("c4m2m3m");
  expect(bindingFor("c4m2m")).toBeUndefined();
});

test("rules, seat claims and standalone actions have the correct alternatives", () => {
  for (const group of [
    ...actions,
    ...Object.entries(ruleCodes),
    ...Object.entries(syntax.handMoves),
    syntax.handSort,
    syntax.score,
  ]) {
    for (const word of group) {
      expect(bindingFor(word)?.title).toBe(group[0]);
    }
  }
  expect(bindingFor("draw")?.groups).toEqual([
    { scope: "record", inputs: ["摸", "draw"] },
    { scope: "game", inputs: ["摸", "d"] },
  ]);
  expect(bindingFor("np")?.groups[0]?.inputs).toContain("p");
  expect(bindingFor("sp")?.groups[0]?.inputs).not.toContain("p");
  expect(keys("碰中摸發", "hand")).toEqual(["碰", "中", "摸", "發"]);
  expect(keys("pung red draw green", "hand")).toEqual(["pung", "red", "draw", "green"]);
});

test("seeds stay opaque, even with command words and punctuation", () => {
  const start = "play[sort x1m  HK!]";
  expect(keys("min3 cap8 roundE " + start + "DX1cSPX9t", "game")).toEqual([
    "min3",
    "cap8",
    "roundE",
    start,
    "D",
    "X1c",
    "SP",
    "X9t",
  ]);
  expect(bindingFor(start)?.groups[0]?.inputs).toContain("開枱[sort x1m  HK!]");
  expect(keys("開枱[HK 42!]摸打一萬南碰", "game")).toEqual([
    "開枱[HK 42!]",
    "摸",
    "打一萬",
    "南碰",
  ]);
  for (const word of ["3k", "ss09", "play[]", "play[中]", "maa4zoek3.ttf"]) {
    expect(keys(word, "game")).toEqual([]);
  }
  expect(keys("打咗東，摸到發。", "prose")).toEqual(["東", "發"]);
  expect(keys("碰南家嘅五索，上家出咗紅中。", "prose")).toEqual(["碰", "五索", "紅中"]);
});

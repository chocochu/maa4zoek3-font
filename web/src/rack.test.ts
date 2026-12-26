import { expect, test } from "bun:test";
import { demos, displayText } from "./specimen.ts";
import {
  gameOpening,
  isGame,
  latinInput,
  unsupportedSeed,
  needsTile,
  newDeal,
  rackText,
  requestScore,
  sortHand,
  withoutSort,
} from "./rack.ts";
import { code, move, tiles } from "./inputs.ts";

test("only bracketed seeds start a game", () => {
  for (const text of [
    "開枱[0]摸",
    "開局[001]",
    "min3 cap8 roundE play[HK 42!] d",
    "PLAY [023123]",
    "三番起糊東圈開枱[123456789]",
  ]) {
    expect(isGame(text)).toBe(true);
  }
  for (const text of [
    "play",
    "開枱033",
    "開局零三三",
    "play123456",
    "PLAY 001",
    "#012345#開枱",
    "#123456#roundE play",
    "10k 2m",
  ]) {
    expect(isGame(text)).toBe(false);
  }
});

test("seeds survive reset, sorting and URL resume", () => {
  for (const opening of [
    "開枱[001]",
    "三番起糊開局[play sort]",
    "play[Happy  Friday]",
    "min3 cap8 roundE PLAY [123 d x1m o sort]",
    "play[100% #123456# +!?]",
  ]) {
    const latin = /^[a-z]/i.test(opening);
    const game = opening + (latin ? " d" : "摸");
    const restored = new URLSearchParams(new URLSearchParams({ game }).toString()).get("game")!;
    expect(gameOpening(restored)).toBe(opening);
    expect(withoutSort(sortHand(restored, latin), true)).toBe(game);
  }
  expect(latinInput("開枱[happyfriday]摸", "開枱[happyfriday]")).toBe(false);
  expect(latinInput("play[HK] d", "play[HK]")).toBe(true);
  expect(latinInput("min3 開枱[play]摸", "min3 開枱[play]")).toBe(false);
  expect(unsupportedSeed("開枱[HK🀄]")).toBe("🀄");
  for (const text of [
    "play[]",
    "play[abc",
    "display[hi]",
    "play[😀]",
    "開枱[發]",
    "play[café]",
    "開枱[HK",
    "play[a[b]",
  ]) {
    expect(isGame(text)).toBe(false);
  }
});

test("a cancelled sort must keep its undo", () => {
  expect(withoutSort("play[205854] d x1m o u sort", true)).toBe("play[205854] d x1m o u");
  expect(withoutSort("開枱[205854]摸排牌返去打一萬排牌", true)).toBe(
    "開枱[205854]摸排牌返去打一萬",
  );
  expect(withoutSort("10k organize 2m", false)).toBe("10k 2m");
});

test("finish partially typed game commands in either language", () => {
  for (const cmd of ["x", "ck", "c3m1m"]) expect(needsTile("play[205854] " + cmd)).toBe(true);
  expect(needsTile("開枱[205854]上三萬一萬")).toBe(true);
  expect(needsTile("開枱[205854]上三萬一萬二萬")).toBe(false);
  for (const command of ["x1m", "x1c", "c4c2w30k", "上4萬二萬3c", "ck1c"]) {
    expect(needsTile("play[205854] d " + command)).toBe(false);
  }
  expect(needsTile("play[HK] d x1c c4c 20k")).toBe(true);
});

test("mixed input keeps the source selection for an expanded tile", () => {
  const rack = rackText("1m發2s", 3);
  expect(rack.text).toBe("1m green 2s");
  expect(rack.range(4, 7)).toEqual([2, 3]);
  expect(rack.range(rack.cursor, rack.cursor)).toEqual([3, 3]);
});

test("mixed games shape in one script without rewriting the seed", () => {
  const raw = "三番起糊東圈開枱[HK  42! o]摸打一萬南碰打九筒";
  const rack = rackText(raw, raw.length, true);
  expect(rack.text).toBe("min3 roundE play[HK  42! o] d x1m sp x9p");
  expect(rack.range(rack.cursor, rack.cursor)).toEqual([raw.length, raw.length]);
  const start = rack.text.indexOf("[");
  const end = rack.text.indexOf("]") + 1;
  expect(raw.slice(...rack.range(start, end))).toBe("[HK  42! o]");
  expect(rackText("play[abc]上四萬二萬三萬", 0, true).text).toBe("play[abc] c4m2m3m");
  expect(rackText("開枱[HK]摸打", 0, true).text).toBe("play[HK] d x");
  expect(rackText("開枱[HK]摸打一", 0, true).text).toBe("play[HK] d x1");
  expect(rackText("開枱[HK]摸打1萬", 0, true).text).toBe("play[HK] d x1m");
  expect(rackText("開枱[HK]摸打1m", 0, true).text).toBe("play[HK] d x1m");
  expect(rackText("開枱[HK]摸打3k", 0, true).text).not.toBe("play[HK] d x3m");
  expect(rackText("play[HK]暗槓2餅", 0, true).text).toBe("play[HK] ck2p");
  expect(rackText("開枱[HK]上4c30k二萬", 0, true).text).toBe("play[HK] c4m3m2m");
  expect(rackText("開枱[852]摸", 0, true).text).toBe("開枱[852]摸");
});

test("new games and explicit seeds use the same syntax", () => {
  for (const latin of [true, false]) {
    const opening = newDeal(latin);
    expect(isGame(opening)).toBe(true);
    expect(latinInput(opening, opening)).toBe(latin);
    for (let n = 32; n < 127; n++) {
      const char = String.fromCharCode(n);
      expect(isGame(newDeal(latin, char))).toBe(!"[]".includes(char));
    }
  }
  expect(newDeal(false, "001")).toBe("開枱[001]");
  expect(newDeal(true, "HK 42!")).toBe("play[HK 42!]");
});

test("the walkthrough and style examples use playable records", () => {
  expect(demos.en.continued).toBe("play[205854] d x1m sp x9p");
  expect(demos["zh-HK"].continued).toBe("開枱[205854]摸打一萬南碰打九筒");
  expect(withoutSort(demos.en.sorted, true)).toBe("play[12345] d");
  expect(withoutSort(demos["zh-HK"].sorted, true)).toBe("開枱[12345]摸");
});

test("both keyboards show the same tile shortcuts", () => {
  for (const board of [true, false]) {
    expect(
      tiles
        .slice(27)
        .map((tile) => code(tile, board))
        .join(" "),
    ).toBe("E S W N R G Wh");
    expect(code("三索", board)).toBe("3s");
  }
});

test("the keyboard uses distinct hand and game spellings", () => {
  expect(move(true, false, "摸", ["發"])).toBe("draw G");
  expect(move(true, true, "打", ["發"])).toBe("xG");
  expect(move(true, true, "過")).toBe("pass");
  expect(move(true, true, "上", ["三萬", "一萬", "二萬"])).toBe("c3m1m2m");
  expect(move(false, true, "槓", [], "西")).toBe("西槓");
  expect(requestScore("1m ", true)).toBe("1m score");
  expect(requestScore("1m SCORE", true)).toBe("1m SCORE");
  expect(requestScore("一萬", false)).toBe("一萬計番");
  expect(withoutSort(sortHand("發一萬", false), false)).toBe("發一萬");
});

test("joined spaces preserve the source length and command boundaries", () => {
  const source = "play[205854] d  x1m";
  expect(displayText(source, false)).toBe(source);
  expect(displayText(source, true)).toBe("play[205854]\u202fd\u202f\u202fx1m");
  expect(displayText(source, true).length).toBe(source.length);
});

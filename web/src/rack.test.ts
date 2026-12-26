import { expect, test } from "bun:test";
import { isGame, needsTile, rackText, withoutSort } from "./rack.ts";

test("recognise complete game openings and rule prefixes", () => {
  for (const text of [
    "開枱033摸",
    "開局零三三",
    "min3 cap8 roundE play033 d",
    "PLAY 023123",
    "#012345#開枱",
    "三番起糊東圈開枱033",
  ]) {
    expect(isGame(text)).toBe(true);
  }
  for (const text of [
    "display033",
    "play",
    "開枱12",
    "開枱1234",
    "play0000000",
    "#123#play",
    "10k 2m",
  ]) {
    expect(isGame(text)).toBe(false);
  }
});

test("a cancelled sort must keep its undo", () => {
  expect(withoutSort("play033 d x1m o u sort", true)).toBe("play033 d x1m o u");
  expect(withoutSort("開枱033摸排牌返去打一萬排牌", true)).toBe("開枱033摸排牌返去打一萬");
  expect(withoutSort("10k organize 2m", false)).toBe("10k 2m");
});

test("finish partially typed game commands in either language", () => {
  for (const cmd of ["x", "ck", "c3m1m"]) expect(needsTile("play033 " + cmd, true)).toBe(true);
  expect(needsTile("開枱033上三萬一萬", false)).toBe(true);
  expect(needsTile("開枱033上三萬一萬二萬", false)).toBe(false);
  expect(needsTile("play033 x1m", true)).toBe(false);
});

test("mixed input keeps the source selection for an expanded tile", () => {
  const rack = rackText("1m發2s", 3);
  expect(rack.text).toBe("1m green 2s");
  expect(rack.range(4, 7)).toEqual([2, 3]);
  expect(rack.range(rack.cursor, rack.cursor)).toEqual([3, 3]);
});

import { useLayoutEffect, useRef, useState } from "preact/hooks";
import { hanNames, rackText } from "./rack.ts";
import { useRecord } from "./useRecord.ts";
import { useFontMetrics } from "./useFontMetrics.ts";

export const field = {
  rows: 1,
  spellcheck: false,
  autocapitalize: "off",
  autocorrect: "off",
  autocomplete: "off",
  onBeforeInput: (event: InputEvent) => {
    if (event.inputType === "insertLineBreak") event.preventDefault();
  },
} as const;

export function useEditor(initial: string, free: boolean) {
  const { raw, setRaw, board, saved } = useRecord(initial);
  const entry = useRef<HTMLTextAreaElement>(null);
  const hand = useRef<HTMLTextAreaElement>(null);
  const latin = /[a-z]/i.test(raw);
  const rack = board
    ? {
        text: raw,
        cursor: entry.current?.selectionStart ?? 0,
        range: (a: number, b: number): [number, number] => [a, b],
      }
    : rackText(raw, entry.current?.selectionStart ?? 0);
  const supported = !board && !free && /^[ -~]*$/.test(rack.text.trim().replace(hanNames, ""));

  // Keep spaced commands in a single shaping run on WebKit.
  const [joinWords, setJoinWords] = useState(false);
  const display = joinWords ? rack.text.replaceAll(" ", "\u202f") : rack.text;
  const shaped = display.trim().replace(/\s+/g, joinWords ? "\u202f" : " ");
  // Keep the two native editors independent during IME composition. Only
  // write changes across when the source or rendered rack actually changes.
  function replace(value: string, focus = false, fresh = false) {
    const input = entry.current!;
    input.value = value;
    input.setSelectionRange(value.length, value.length);
    input.scrollLeft = 0;
    setRaw(value, fresh);
    if (focus) input.focus({ preventScroll: true });
  }
  useLayoutEffect(() => {
    const source = entry.current!;
    if (source.value !== raw) {
      source.value = raw;
      source.scrollLeft = 0;
    }
    const target = hand.current!;
    if (target.value !== display) {
      target.value = display;
      if (document.activeElement === target) target.setSelectionRange(rack.cursor, rack.cursor);
      else target.scrollLeft = 0;
    }
    // Invalidate Chromium's cached shaped prefix for space-separated input.
    if (rack.text.includes(" ")) target.style.fontKerning = target.style.fontKerning ? "" : "none";
  }, [raw, display]);

  // Measure only after updating the displayed text.
  const metrics = useFontMetrics(hand, board, display, supported, setJoinWords);

  function editRack() {
    const source = entry.current!;
    const target = hand.current!;
    const old = rack.text;
    const next = joinWords ? target.value.replaceAll("\u202f", " ") : target.value;
    if (old === next) return;
    // Prefer the edit at the caret for consecutive identical tiles.
    let left = 0,
      right = 0;
    while (left < target.selectionStart && old[left] === next[left]) left++;
    const limit = Math.min(old.length, next.length) - left;
    while (right < limit && old.at(-1 - right) === next.at(-1 - right)) right++;
    const [from, to] = rack.range(left, old.length - right);
    source.setRangeText(next.slice(left, next.length - right), from, to, "end");
    setRaw(source.value);
  }
  function insert(value: string, join = false) {
    const source = entry.current!;
    // Game moves extend the log. Hand edits respect the caret and selection.
    const from = board ? raw.length : source.selectionStart;
    const to = board ? raw.length : source.selectionEnd;
    if (latin && !join && from && !/\s$/.test(raw.slice(0, from))) value = " " + value;
    if (latin && to < raw.length && !/^\s/.test(raw.slice(to))) value += " ";
    source.setRangeText(value, from, to, "end");
    source.scrollLeft = source.scrollWidth;
    source.scrollTop = source.scrollHeight;
    setRaw(source.value);
  }
  function syncSelection() {
    const input = hand.current!;
    entry.current!.setSelectionRange(...rack.range(input.selectionStart, input.selectionEnd));
  }
  return {
    raw,
    setRaw,
    board,
    saved,
    latin,
    entry,
    hand,
    supported,
    shaped,
    metrics,
    replace,
    insert,
    editRack,
    syncSelection,
  };
}

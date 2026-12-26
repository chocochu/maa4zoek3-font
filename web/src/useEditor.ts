import { useLayoutEffect, useRef, useState } from "preact/hooks";
import { hanNames, latinInput, rackText } from "./rack.ts";
import { displayText, joinedSpace } from "./specimen.ts";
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
  const { raw, setRaw, opening, saved } = useRecord(initial);
  const board = !!opening;
  const entry = useRef<HTMLTextAreaElement>(null);
  const hand = useRef<HTMLTextAreaElement>(null);
  const latin = latinInput(raw, opening);
  const rack = rackText(raw, entry.current?.selectionStart ?? 0, board);
  const supported = !board && !free && /^[ -~]*$/.test(rack.text.trim().replace(hanNames, ""));

  const [joinWords, setJoinWords] = useState(false);
  const display = displayText(rack.text, joinWords);
  // Spaces inside the seed participate in the deal.
  const shaped = board ? display : display.trim().replace(/\s+/g, joinWords ? joinedSpace : " ");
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
    const next = joinWords ? target.value.replaceAll(joinedSpace, " ") : target.value;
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
    opening,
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

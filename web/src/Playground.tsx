import { m } from "../../.cache/paraglide/messages";
import type { Locale } from "../../.cache/paraglide/runtime";
import { useLayoutEffect, useState } from "preact/hooks";
import { handMove, isGame, shuffle, withoutSort } from "./rack.ts";
import { Keyboard } from "./Keyboard.tsx";
import { Walkthrough } from "./Walkthrough.tsx";
import { field, useEditor } from "./useEditor.ts";

const start = "一萬二萬三萬三筒四筒五筒一索二索三索中中中發";
const english = "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green";
const paths = {
  tiles: "M4 5h6v14H4zM12 5l6-1 3 14-6 1z",
  score: "M8 15l-1 7 5-3 5 3-1-7M19 9a7 7 0 1 1-14 0 7 7 0 0 1 14 0Z",
  swap: "M3 8h17l-4-4M21 16H4l4 4",
  game: "M9 5h6q5-1 6 6l1 6q-1 5-6-1H8q-5 6-6 1l1-6q1-7 6-6M6 10.5h5M8.5 8v5M15 11h.2M18 9h.2",
  sort: "M4 5h8M4 10h6M4 15h4M17 4v16m-4-4 4 4 4-4",
  shuffle: "M3 6h2c6 0 7 12 13 12h3m-4-4 4 4-4 4M3 18h2q3 0 5-4m4-5q2-3 4-3h3m-4-4 4 4-4 4",
  reset: "M4 10a8 8 0 1 1 1 7M4 4v6h6",
  close: "M6 6l12 12M6 18 18 6",
  input: "M4 6l6 6-6 6m8 0h8",
  keyboard: "M2 5h20v14H2zM6 9h.5m3 0h.5m3 0h.5m3 0h.5M6 12h.5m3 0h.5m3 0h.5m3 0h.5M8 15h8",
};

function Icon({ name }: { name: keyof typeof paths }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true">
      <path d={paths[name]} />
    </svg>
  );
}

export type Example = { record: string; style: "Regular" | "Wide" | "Board" };

export function Playground({ language, example }: { language: Locale; example: Example | null }) {
  const options = { locale: language };
  const hk = language === "zh-HK";
  const demo = m.home_record({}, options);
  const [square, setSquare] = useState(true);
  const [keyboard, setKeyboard] = useState(true);
  const [free, setFree] = useState(false);
  const {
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
  } = useEditor(start, free);
  const { awards, diagnosis, declared, probe, pieces, missingBoard, scored, warning } = metrics;
  const sample = latin ? english : start;
  const completed = sample + (latin ? " green" : "發");
  const moves = handMove.test(raw);
  useLayoutEffect(() => {
    if (board) setFree(false);
    else setSquare(true);
  }, [board]);
  // Expanding the table can move the command field below the viewport.
  useLayoutEffect(() => {
    if (board) document.getElementById("playground")?.scrollIntoView({ block: "nearest" });
  }, [board, square]);

  useLayoutEffect(() => {
    if (!example) return;
    setSquare(example.style !== "Wide");
    setFree(false);
    replace(example.record, true, isGame(example.record));
    document.getElementById("playground")?.scrollIntoView();
  }, [example]);

  const layout = square ? "board square" : "board";
  const record = withoutSort(raw, board);
  return (
    <>
      <div class="bar">
        <div class="modes">
          <button aria-pressed={!board && !scored} onClick={() => replace(sample)}>
            <Icon name="tiles" />
            {m.tiles({}, options)}
          </button>
          <button
            aria-pressed={!board && scored}
            onClick={() => {
              setFree(false);
              if (board || !raw.trim() || raw === sample) replace(completed);
              else if (!scored && !warning && !/(計番|\bscore)$/i.test(raw.trim()))
                replace(raw.trimEnd() + (latin ? " score" : "計番"), true);
            }}
          >
            <Icon name="score" />
            {m.score({}, options)}
          </button>
          <button
            id="game"
            aria-pressed={board}
            onClick={() => (board ? setSquare(!square) : replace(saved || demo, true))}
          >
            <Icon name={board ? "swap" : "game"} />
            {board
              ? square
                ? m.board({}, options)
                : m.wide({}, options)
              : saved
                ? m.resume({}, options)
                : m.play({}, options)}
          </button>
        </div>
        <div class="tools">
          <button
            id="sort"
            aria-label={m.sort({}, options)}
            title={m.sort({}, options)}
            aria-pressed={record !== raw}
            disabled={!raw.trim()}
            onClick={() =>
              replace(record !== raw ? record : raw.trimEnd() + (latin ? " sort" : "排牌"), true)
            }
          >
            <Icon name="sort" />
            <span>{m.sort({}, options)}</span>
          </button>
          <button
            aria-label={m.shuffle({}, options)}
            onClick={() =>
              replace(
                board
                  ? (hk ? "開枱" : "play") +
                      String(Math.floor(Math.random() * 1000000)).padStart(6, "0")
                  : shuffle(),
                false,
                board,
              )
            }
          >
            <Icon name="shuffle" />
            <span>{m.shuffle({}, options)}</span>
          </button>
          <button
            aria-label={m.reset({}, options)}
            onClick={() => {
              setFree(false);
              replace(board ? demo : start, false, board);
              setSquare(true);
            }}
          >
            <Icon name="reset" />
            <span>{m.reset({}, options)}</span>
          </button>
        </div>
      </div>
      <div class="table">
        <span ref={probe} class="probe" aria-hidden="true">
          1m 2m
        </span>
        <div ref={declared} id="declared" class="result">
          {supported && moves ? shaped : ""}
        </div>
        {board && (
          <>
            <span ref={pieces} class="probe pieces" aria-hidden="true">
              {shaped}
            </span>
            <div class={`cloth ${layout}`} aria-hidden="true">
              枱
            </div>
            {missingBoard && (
              <div class="missing-board" role="status">
                {m.missingBoard({}, options)}
              </div>
            )}
          </>
        )}
        <textarea
          {...field}
          id="hand"
          ref={hand}
          aria-label={m.hand({}, options)}
          placeholder="一萬 · 2p · East"
          class={board ? layout : free ? "free" : scored || warning || moves ? "draw" : ""}
          onInput={(event) => {
            if (!event.isComposing) editRack();
          }}
          onCompositionEnd={editRack}
          onBlur={(event) => {
            if (event.relatedTarget !== entry.current) syncSelection();
          }}
        />
        <div ref={diagnosis} id="diagnosis" class="result" aria-hidden="true">
          {supported ? shaped : ""}
        </div>
        <div ref={awards} id="awards" class="result">
          {supported ? shaped : ""}
        </div>
      </div>
      <div class="source">
        <label for="entry">
          <Icon name="input" />
        </label>
        <textarea
          {...field}
          id="entry"
          aria-label={m.entry({}, options)}
          ref={entry}
          placeholder={m.placeholder({}, options)}
          onInput={(event) => setRaw(event.currentTarget.value)}
        />
        <button
          aria-controls="helper"
          aria-label={m.keyboard({}, options)}
          title={m.keyboard({}, options)}
          aria-expanded={keyboard}
          onClick={() => setKeyboard(!keyboard)}
        >
          <Icon name="keyboard" />
        </button>
        <button
          id="clear"
          aria-label={m.clear({}, options)}
          title={m.clear({}, options)}
          onClick={() => {
            replace("", false, true);
            hand.current!.focus({ preventScroll: true });
          }}
        >
          <Icon name="close" />
        </button>
      </div>
      {keyboard && (
        <Keyboard insert={insert} options={options} board={board} latin={latin} raw={raw} />
      )}
      <div class="hint">
        {board ? (
          <Walkthrough
            record={record}
            options={options}
            latin={latin}
            insert={insert}
            keyboard={keyboard}
          />
        ) : free ? (
          m.freeMode({}, options)
        ) : warning ? (
          <a href="#tiles-and-hand-records">{m.warnings({}, options)} ↓</a>
        ) : raw === sample ? (
          <>
            {m.prompt({}, options)}{" "}
            <button id="example" onClick={() => replace(completed)}>
              {m.finish({ tile: latin ? "green" : "發" }, options)}
            </button>
            <i />
            <button onClick={() => replace(latin ? start : english)}>
              {latin ? m.cantonese({}, options) : m.english({}, options)}
            </button>
          </>
        ) : raw === completed ? (
          <>
            <a href="#scoring">{m.scoring({}, options)} ↓</a>{" "}
            <button onClick={() => replace(sample + (latin ? " draw green" : "摸發"))}>
              {m.selfDraw({}, options)}
            </button>
          </>
        ) : scored ? (
          <a href="#scoring">{m.scoring({}, options)} ↓</a>
        ) : (
          <>
            {m.examples({}, options)}{" "}
            <a href="#tiles-and-hand-records">{m.inputs({}, options)} ↓</a>
          </>
        )}
        {!board && raw && (free || raw !== sample) && (
          <>
            <i />
            <button id="free" aria-pressed={free} onClick={() => setFree(!free)}>
              {free ? m.checkTiles({}, options) : m.freeTiles({}, options)}
            </button>
          </>
        )}
      </div>
    </>
  );
}

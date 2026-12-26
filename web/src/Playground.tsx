import { m } from "../../.cache/paraglide/messages";
import type { JSX } from "preact";
import { useLanguage } from "./language.ts";
import { Icon } from "./Icon.tsx";
import { displayText, fontClass, type Example } from "./specimen.ts";
import { useLayoutEffect, useState } from "preact/hooks";
import {
  handMove,
  isGame,
  newDeal,
  requestScore,
  shuffle,
  sortHand,
  withoutSort,
  unsupportedSeed,
  append,
} from "./rack.ts";
import { move, code } from "./inputs.ts";
import { Keyboard } from "./Keyboard.tsx";
import { field, useEditor } from "./useEditor.ts";

const probeHand = "1m2m3m3p4p5p 1s2s3s5s5s5s6p6p";
const start = "一萬二萬三萬三筒四筒五筒一索二索三索中中中發";
const english = "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green";

function Tool({
  icon,
  label,
  ...props
}: {
  icon: "sort" | "shuffle" | "reset" | "keyboard" | "close";
  label: string;
} & JSX.IntrinsicElements["button"]) {
  return (
    <button {...props} aria-label={label} title={label}>
      <Icon name={icon} />
      {icon !== "close" && icon !== "keyboard" && <span>{label}</span>}
    </button>
  );
}

export function Playground({ example }: { example: Example | null }) {
  const options = useLanguage();
  const deal = () => newDeal(options.locale === "en");
  const [square, setSquare] = useState(true);
  const [keyboard, setKeyboard] = useState(true);
  const [free, setFree] = useState(false);
  const {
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
  } = useEditor(start, free);
  const { awards, diagnosis, declared, probe, joined, pieces, missingBoard, scored, warning } =
    metrics;
  const sample = latin ? english : start;
  const lastTile = latin ? code("發", false) : "發";
  const completed = append(sample, latin, lastTile);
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

  const layout = "board " + fontClass(square ? "Board" : "Wide");
  const record = withoutSort(raw, board);
  const unknown = !board && unsupportedSeed(raw);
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
              else if (!scored && !warning) replace(requestScore(raw, latin), true);
            }}
          >
            <Icon name="score" />
            {m.score({}, options)}
          </button>
          <button
            id="game"
            aria-pressed={board}
            onClick={() => (board ? setSquare(!square) : replace(saved || deal(), true))}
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
          <Tool
            icon="sort"
            id="sort"
            label={m.sort({}, options)}
            aria-pressed={record !== raw}
            disabled={!raw.trim()}
            onClick={() => replace(record !== raw ? record : sortHand(raw, latin), true)}
          />
          <Tool
            icon="shuffle"
            label={m.shuffle({}, options)}
            onClick={() => replace(board ? deal() : shuffle(), false, board)}
          />
          <Tool
            icon="reset"
            label={m.reset({}, options)}
            onClick={() => {
              setFree(false);
              replace(opening || start, false, board);
              setSquare(true);
            }}
          />
        </div>
      </div>
      <div class="table">
        <span ref={probe} class="probe" aria-hidden="true">
          {probeHand}
        </span>
        <span ref={joined} class="probe" aria-hidden="true">
          {displayText(probeHand, true)}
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
        <Tool
          icon="keyboard"
          label={m.keyboard({}, options)}
          aria-controls="helper"
          aria-expanded={keyboard}
          onClick={() => setKeyboard(!keyboard)}
        />
        <Tool
          icon="close"
          id="clear"
          label={m.clear({}, options)}
          onClick={() => {
            replace("", false, true);
            hand.current!.focus({ preventScroll: true });
          }}
        />
      </div>
      {keyboard && <Keyboard insert={insert} opening={opening} latin={latin} raw={raw} />}
      {!board && (
        <div class="hint">
          {unknown ? (
            <a href="#seed-characters">{m.unsupportedSeed({ character: unknown }, options)} ↓</a>
          ) : free ? (
            m.freeMode({}, options)
          ) : warning ? (
            <a href="#hand-warnings">{m.warnings({}, options)} ↓</a>
          ) : raw === sample ? (
            <>
              {m.prompt({}, options)}{" "}
              <button id="example" onClick={() => replace(completed)}>
                {m.finish({ tile: lastTile }, options)}
              </button>
              <i />
              <button onClick={() => replace(latin ? start : english)}>
                {latin ? m.cantonese({}, options) : m.english({}, options)}
              </button>
            </>
          ) : raw === completed || scored ? (
            <>
              <a href="#scoring">{m.scoring({}, options)} ↓</a>{" "}
              {raw === completed && (
                <button
                  onClick={() => replace(append(sample, latin, move(latin, false, "摸", ["發"])))}
                >
                  {m.selfDraw({}, options)}
                </button>
              )}
            </>
          ) : (
            <>
              {m.examples({}, options)}{" "}
              <a href="#tiles-and-hand-records">{m.inputs({}, options)} ↓</a>
            </>
          )}
          {raw && (free || raw !== sample) && (
            <>
              <i />
              <button id="free" aria-pressed={free} onClick={() => setFree(!free)}>
                {free ? m.checkTiles({}, options) : m.freeTiles({}, options)}
              </button>
            </>
          )}
        </div>
      )}
    </>
  );
}

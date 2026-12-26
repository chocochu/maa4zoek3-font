import { m } from "../.cache/paraglide/messages.js";
import type { Locale } from "../.cache/paraglide/runtime.js";
import { render } from "preact";
import { useState, useLayoutEffect, useRef } from "preact/hooks";
import { codes, tiles, hanNames, rackText, isGame, shuffle, withoutSort } from "./rack";

const start = "一萬二萬三萬三筒四筒五筒一索二索三索中中中發";
const english = "10k 2m 3m 3p 4p 5p 1s 2s 3s R R R green";
const deal = "play033 d x1m";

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

// Game commands take compact tile codes. Numbered tiles keep their usual codes.
const gameCodes: Record<string, string> = {
  東: "E",
  南: "S",
  西: "W",
  北: "N",
  中: "R",
  發: "G",
  白: "Wh",
  摸: "d",
  打: "x",
  過: "pass",
  上: "c",
  碰: "p",
  槓: "k",
  食糊: "win",
  暗槓: "ck",
  加槓: "ak",
  睇牌: "v",
  返去: "u",
  埋單: "b",
};
const gameKeys = ["摸", "過", "上", "碰", "槓", "食糊", "睇牌", "返去", "埋單"] as const;
const handKeys = ["摸", "打", "上", "碰", "槓", "暗槓", "加槓", "食"] as const;
type Action = (typeof gameKeys)[number] | (typeof handKeys)[number];

function Keyboard({
  insert,
  options,
  board,
  latin,
  raw,
}: {
  insert: (value: string, join?: boolean) => void;
  options: { locale: Locale };
  board: boolean;
  latin: boolean;
  raw: string;
}) {
  const [suit, setSuit] = useState(0);
  const [action, setAction] = useState<Action | null>(null);
  const [run, setRun] = useState<string[]>([]);
  const seats = { 南: m.south({}, options), 西: m.west({}, options), 北: m.north({}, options) };
  const labels = {
    摸: m.draw({}, options),
    打: m.discardTile({}, options),
    過: m.pass({}, options),
    上: m.chow({}, options),
    碰: m.pung({}, options),
    槓: m.kong({}, options),
    暗槓: m.hiddenKong({}, options),
    加槓: m.addKong({}, options),
    食: m.claimTile({}, options),
    食糊: m.win({}, options),
    睇牌: m.reveal({}, options),
    返去: m.undo({}, options),
    埋單: m.settle({}, options),
  };
  const needsSeat = (key: Action | null) =>
    board && (key === "碰" || key === "槓" || key === "食糊");
  const seatChoice = needsSeat(action);
  // A tile can also finish a command started on a physical keyboard.
  const completing =
    board &&
    (latin
      ? /(?:x|[ac]k|c(?:[1-9][mps]){0,2})$/i
      : /(?:打|暗槓|加槓|上(?:[一二三四五六七八九][萬筒索]){0,2})$/
    ).test(raw.trimEnd());
  function cancel() {
    setAction(null);
    setRun([]);
  }
  // Editing the source or loading a deal cancels any unfinished choice.
  useLayoutEffect(cancel, [raw]);

  function code(key: string) {
    return (board && gameCodes[key]) || codes[key]!;
  }
  function commit(command: Action, picked: string[] = [], seat = "") {
    const prefix = seat ? code(seat).toLowerCase() : "";
    insert(
      latin
        ? [prefix + code(command), ...picked.map(code)].join(board ? "" : " ")
        : seat + command + picked.join(""),
    );
    cancel();
  }
  function pick(tile: string) {
    if (action === "上" && run.length < 2) {
      setRun([...run, tile]);
    } else if (action) {
      commit(action, [...run, tile]);
    } else if (board && !completing) {
      commit("打", [tile]);
    } else {
      insert(latin ? code(tile) : tile, completing);
    }
  }
  function prompt() {
    if (seatChoice) return m.fromSeat({}, options);
    if (action !== "上") return m.chooseTile({}, options);
    if (!run.length) return m.claimFirst({}, options);
    return m.chooseRun({ tiles: (latin ? run.map(code) : run).join(" ") }, options);
  }
  return (
    <div class="picker" id="helper">
      <div class="command-keys">
        {action ? (
          <>
            <span role="status">
              {labels[action]} · {prompt()}
            </span>
            {seatChoice && (
              <>
                {Object.entries(seats).map(([seat, name]) => (
                  <button key={seat} onClick={() => commit(action, [], seat)}>
                    {name}
                  </button>
                ))}
                <button onClick={() => commit(action)}>{labels[action]}</button>
                {action === "槓" && (
                  <>
                    <button onClick={() => setAction("暗槓")}>{labels.暗槓}</button>
                    <button onClick={() => setAction("加槓")}>{labels.加槓}</button>
                  </>
                )}
              </>
            )}
            <button class="cancel" onClick={cancel}>
              {m.cancel({}, options)}
            </button>
          </>
        ) : (
          (board ? gameKeys : handKeys).map((key) => (
            <button
              key={key}
              title={latin ? code(key) : key}
              onClick={() => {
                if (!board || key === "上" || needsSeat(key)) setAction(key);
                else commit(key);
              }}
            >
              {labels[key]}
            </button>
          ))
        )}
      </div>
      <div class="suits">
        {board && !action && (
          <span>{completing ? m.chooseTile({}, options) : m.tapDiscard({}, options)}</span>
        )}
        {[
          m.characters({}, options),
          m.dots({}, options),
          m.bamboo({}, options),
          m.honours({}, options),
        ].map((name, i) => (
          <button key={name} aria-pressed={suit === i} onClick={() => setSuit(i)}>
            {name}
          </button>
        ))}
      </div>
      <div class="keys">
        {tiles.slice(suit * 9, suit * 9 + 9).map((tile) => (
          <button
            key={tile}
            title={tile}
            disabled={seatChoice || (action === "上" && suit === 3)}
            onClick={() => pick(tile)}
          >
            <span>{tile}</span>
            {code(tile)}
          </button>
        ))}
      </div>
    </div>
  );
}

const field = {
  rows: 1,
  spellcheck: false,
  autocapitalize: "off",
  autocorrect: "off",
  autocomplete: "off",
  onBeforeInput: (event: InputEvent) => {
    if (event.inputType === "insertLineBreak") event.preventDefault();
  },
} as const;

function Playground({ language }: { language: Locale }) {
  const options = { locale: language };
  const hk = language === "zh-HK";
  const demo = hk ? "開枱033摸打一萬" : deal;
  const entry = useRef<HTMLTextAreaElement>(null);
  const hand = useRef<HTMLTextAreaElement>(null);
  const awards = useRef<HTMLDivElement>(null);
  const diagnosis = useRef<HTMLDivElement>(null);
  const declared = useRef<HTMLDivElement>(null);
  const [raw, setRaw] = useState(start);
  const probe = useRef<HTMLSpanElement>(null);
  const [joinWords, setJoinWords] = useState(false);
  const [square, setSquare] = useState(true);
  const [keyboard, setKeyboard] = useState(true);
  const [scored, setScored] = useState(false);
  const [warning, setWarning] = useState(false);
  const [free, setFree] = useState(false);
  const board = isGame(raw);
  const latin = /[a-z]/i.test(raw);
  const sample = latin ? english : start;
  const completed = sample + (latin ? " green" : "發");
  const rack = board
    ? {
        text: raw,
        cursor: entry.current?.selectionStart ?? 0,
        range: (a: number, b: number): [number, number] => [a, b],
      }
    : rackText(raw, entry.current?.selectionStart ?? 0);
  // Keep spaced commands in a single WebKit shaping run. The font maps
  // narrow no-break space to space, preserving both syntax and caret indices.
  const display = joinWords ? rack.text.replaceAll(" ", "\u202f") : rack.text;
  const shaped = display.trim().replace(/\s+/g, joinWords ? "\u202f" : " ");
  const moves = /[上碰槓摸打食]|\b(draw|discard|pung|kong|chow|claim)\b/i.test(raw);
  const supported = !board && !free && /^[ -~]*$/.test(rack.text.trim().replace(hanNames, ""));

  // Keep the two native editors independent during IME composition. Only
  // write changes across when the source or rendered rack actually changes.
  function replace(value: string, focus = false) {
    const input = entry.current!;
    input.value = value;
    input.setSelectionRange(value.length, value.length);
    input.scrollLeft = 0;
    setRaw(value);
    if (focus) input.focus({ preventScroll: true });
  }
  useLayoutEffect(() => {
    const target = hand.current!;
    if (target.value !== display) {
      target.value = display;
      if (document.activeElement === target) target.setSelectionRange(rack.cursor, rack.cursor);
      else target.scrollLeft = 0;
    }
    // Invalidate Chromium's cached shaped prefix for space-separated input.
    if (rack.text.includes(" ")) target.style.fontKerning = target.style.fontKerning ? "" : "none";
    if (!board) setSquare(true);
    if (board) setFree(false);
    function measure() {
      // The OpenType features have zero advance until the font finds a
      // declared meld or a winning hand. No scoring rules live in JS.
      if (document.fonts.check("40px maa4zoek3")) setJoinWords(probe.current!.offsetWidth > 0);
      const score = awards.current!;
      const sets = declared.current!;
      for (const line of [score, sets, diagnosis.current!]) {
        line.hidden = false;
        line.hidden = !line.offsetWidth;
      }
      setScored(!score.hidden);
      setWarning(!diagnosis.current!.hidden);
      target.classList.toggle("short", sets.offsetWidth > target.clientWidth * 0.36);
      // Nine tiles stay on one row. WebKit can also keep space-separated
      // tiles on a single row. Fit the measured ink before allowing scroll.
      target.style.removeProperty("font-size");
      if (!board && target.scrollWidth > target.clientWidth + 1) {
        const size = parseFloat(getComputedStyle(target).fontSize);
        target.style.fontSize =
          Math.max(16, Math.floor((size * target.clientWidth) / target.scrollWidth)) + "px";
      }
    }
    measure();
    document.fonts.addEventListener("loadingdone", measure);
    window.addEventListener("resize", measure);
    return () => {
      document.fonts.removeEventListener("loadingdone", measure);
      window.removeEventListener("resize", measure);
    };
  }, [raw, scored, warning, free, joinWords]);

  // Expanding the table can move the command field below the viewport.
  useLayoutEffect(() => {
    if (board) document.getElementById("playground")?.scrollIntoView({ block: "nearest" });
  }, [board, square]);

  useLayoutEffect(() => {
    replace(start);
  }, []);
  useLayoutEffect(() => {
    const links = document.querySelectorAll<HTMLAnchorElement>("[data-play]");
    function load(this: HTMLAnchorElement) {
      setSquare(this.dataset.style !== "Wide");
      setFree(false);
      replace(this.dataset.play!, true);
    }
    for (const link of links) link.addEventListener("click", load);
    return () => {
      for (const link of links) link.removeEventListener("click", load);
    };
  }, [language]);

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
  const layout = square ? "board square" : "board";
  const record = withoutSort(raw, board);
  const opening = latin ? deal : "開枱033摸打一萬";
  const pung = latin ? " sp" : "南碰";
  const pass = latin ? " pass" : "過";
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
            onClick={() => (board ? setSquare(!square) : replace(demo, true))}
          >
            <Icon name={board ? "swap" : "game"} />
            {board ? (square ? m.board({}, options) : m.wide({}, options)) : m.play({}, options)}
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
              replace(board ? demo : start);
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
          <div class={`cloth ${layout}`} aria-hidden="true">
            枱
          </div>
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
            if (event.relatedTarget !== entry.current) {
              const input = hand.current!;
              entry.current!.setSelectionRange(
                ...rack.range(input.selectionStart, input.selectionEnd),
              );
            }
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
            replace("");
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
        {record === opening ? (
          <>
            {m.offer({}, options)}
            <button onClick={() => replace(raw + pung, true)}>
              {latin ? m.pung({}, options) + " · sp" : hk ? "南碰" : "Pung · 南碰"}
            </button>
            <button onClick={() => replace(raw + pass, true)}>
              {latin ? (hk ? "過 · pass" : m.pass({}, options)) : "過"}
            </button>
          </>
        ) : record === opening + pung ? (
          <>
            {m.claimed({}, options)}{" "}
            <button onClick={() => replace(raw + (latin ? " x9p" : "打九筒"), true)}>
              {m.discard({}, options)}
              {latin ? " · x9p" : hk ? "" : " · 打九筒"}
            </button>
          </>
        ) : record === opening + pass ? (
          <>
            {m.played({}, options)}{" "}
            <button onClick={() => replace(raw + (latin ? " d" : "摸"), true)}>
              {m.draw({}, options)}
              {latin ? " · d" : hk ? "" : " · 摸"}
            </button>
          </>
        ) : board ? (
          <>
            {!keyboard && (latin ? m.shortcuts({}, options) : m.moves({}, options))}{" "}
            <a href="#english-game-commands">{m.commands({}, options)} ↓</a>
          </>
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
            {m.result({}, options)}{" "}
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

// Swap the prebuilt copy, keeping the live component and its native editors.
const editor = document.createElement("div");
const alternate = document.querySelector<HTMLTemplateElement>("#alternate")!.content;
for (const page of [document, alternate]) {
  const watch = page.querySelector<HTMLAnchorElement>("#watch")!;
  const demo = page.querySelector<HTMLDialogElement>("#demo")!;
  const video = demo.querySelector("video")!;
  watch.addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || !demo.showModal) return;
    event.preventDefault();
    demo.showModal();
    video.src = watch.href;
    void video.play().catch(() => {
      // Native controls remain available when the browser blocks playback.
    });
  });
  demo.addEventListener("close", () => video.pause());
  demo.querySelector("a")!.addEventListener("click", () => demo.close());
}

function mount(language: Locale) {
  document.documentElement.lang = language;
  document.getElementById("playground")!.replaceChildren(editor);
  document.title = "麻雀體 · maa4zoek3 — " + document.querySelector(".hero h2")!.textContent;
  render(<Playground language={language} />, editor);
  document.getElementById("language")!.addEventListener(
    "click",
    () => {
      const current = document.getElementById("site")!;
      current.replaceWith(alternate.firstElementChild!);
      alternate.append(current);
      mount(language === "en" ? "zh-HK" : "en");
      document.getElementById("language")!.focus({ preventScroll: true });
      showGuide(false);
    },
    { once: true },
  );
}
mount("zh-HK");

// Resolve deep links even when the heading belongs to a hidden guide.
function showGuide(scroll = true) {
  const target = document.getElementById(location.hash.slice(1));
  const article = target?.closest("article");
  const section = target?.closest("details");
  if (section && (article || section.closest("#installation"))) section.open = true;
  if (!article && document.querySelector("article[hidden]")) return;
  const links = Array.from(document.querySelectorAll<HTMLAnchorElement>("aside nav a"));
  const topic =
    links.find((link) => section && link.hash === "#" + section.id)?.hash ??
    "#" + (article?.id ?? "commands");
  for (const link of links) {
    if (link.hash === topic) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  }
  for (const page of document.querySelectorAll("article"))
    page.hidden = article ? page !== article : page.id !== "commands";
  if (article && scroll) target?.scrollIntoView();
}
showGuide();
window.addEventListener("hashchange", () => showGuide());

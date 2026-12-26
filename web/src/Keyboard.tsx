import { m } from "../../.cache/paraglide/messages";
import type { Locale } from "../../.cache/paraglide/runtime";
import { useLayoutEffect, useState } from "preact/hooks";
import { codes, tiles, needsTile } from "./rack.ts";
import { gameCodes } from "./tiles.ts";

const gameKeys = ["摸", "過", "上", "碰", "槓", "食糊", "睇牌", "返去", "埋單"] as const;
const handKeys = ["摸", "打", "上", "碰", "槓", "暗槓", "加槓", "食"] as const;
type Action = (typeof gameKeys)[number] | (typeof handKeys)[number];

export function Keyboard({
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
  const completing = board && needsTile(raw.trimEnd(), latin);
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

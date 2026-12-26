import { m } from "../../.cache/paraglide/messages";
import { useLanguage } from "./language.ts";
import { useLayoutEffect, useState } from "preact/hooks";
import { needsTile } from "./rack.ts";
import { code, move, tiles } from "./inputs.ts";
import { syntax } from "./tiles.ts";

const gameKeys = ["摸", "過", "上", "碰", "槓", "食糊", "睇牌", "返去", "埋單"] as const;
const handKeys = ["摸", "打", "上", "碰", "槓", "暗槓", "加槓", "食"] as const;
type Action = (typeof gameKeys)[number] | (typeof handKeys)[number];

export function Keyboard({
  insert,
  opening,
  latin,
  raw,
}: {
  insert: (value: string, join?: boolean) => void;
  opening: string;
  latin: boolean;
  raw: string;
}) {
  const options = useLanguage();
  const board = !!opening;
  const [commands, setCommands] = useState(false);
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
  const needsSeat = (key: Action | null) => board && key !== null && syntax.claims.includes(key);
  const seatChoice = needsSeat(action);
  // A tile can also finish a command started on a physical keyboard.
  const completing = board && needsTile(raw);
  function cancel() {
    setAction(null);
    setRun([]);
  }
  // Editing the source or loading a deal cancels any unfinished choice.
  useLayoutEffect(() => {
    cancel();
    setCommands(board && raw === opening);
  }, [raw, opening]);

  const tabs = [
    m.characters({}, options),
    m.dots({}, options),
    m.bamboo({}, options),
    m.honours({}, options),
    m.commands({}, options),
  ];
  const commandTab = tabs.length - 1;
  const active = commands ? commandTab : suit;
  function selectTab(index: number) {
    if (index === commandTab || seatChoice) cancel();
    if (index !== commandTab) setSuit(index);
    setCommands(index === commandTab);
  }
  function choose(command: Action) {
    // The key itself is always Cantonese, even in an English record.
    if (board && !needsSeat(command) && !needsTile(command)) {
      commit(command);
      return;
    }
    setAction(command);
    setCommands(needsSeat(command));
    if (command === "上" && suit === 3) setSuit(0);
  }

  const displayCode = (key: string) => code(key, board);
  function keycap(command: Action, label = labels[command], seat = "") {
    return (
      <>
        {label}
        <kbd>{move(true, board, command, [], seat)}</kbd>
      </>
    );
  }
  function commit(command: Action, picked: string[] = [], seat = "") {
    insert(move(latin, board, command, picked, seat));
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
      insert(latin ? displayCode(tile) : tile, completing);
    }
  }
  function prompt() {
    if (seatChoice) return m.fromSeat({}, options);
    if (action !== "上") return m.chooseTile({}, options);
    if (!run.length) return m.claimFirst({}, options);
    return m.chooseRun({ tiles: (latin ? run.map(displayCode) : run).join(" ") }, options);
  }
  return (
    <div class="picker" id="helper">
      <div class="suits" role="tablist" aria-label={m.keyboard({}, options)}>
        {tabs.map((name, i) => (
          <button
            key={i}
            id={`key-tab-${i}`}
            role="tab"
            aria-controls="key-panel"
            aria-selected={active === i}
            tabIndex={active === i ? 0 : -1}
            onClick={() => selectTab(i)}
            onKeyDown={(event) => {
              let next;
              if (event.key === "ArrowRight") next = (i + 1) % tabs.length;
              else if (event.key === "ArrowLeft") next = (i + tabs.length - 1) % tabs.length;
              else if (event.key === "Home") next = 0;
              else if (event.key === "End") next = commandTab;
              else return;
              event.preventDefault();
              selectTab(next);
              document.getElementById(`key-tab-${next}`)?.focus();
            }}
          >
            {name}
          </button>
        ))}
      </div>
      <div role="tabpanel" id="key-panel" aria-labelledby={`key-tab-${active}`}>
        {action && (
          <div class="command-keys">
            <span role="status">
              {labels[action]} · {prompt()}
            </span>
            {seatChoice && (
              <>
                {Object.entries(seats).map(([seat, name]) => (
                  <button key={seat} onClick={() => commit(action, [], seat)}>
                    {keycap(action, name, seat)}
                  </button>
                ))}
                <button onClick={() => commit(action)}>{keycap(action)}</button>
                {action === "槓" && (
                  <>
                    <button onClick={() => choose("暗槓")}>{keycap("暗槓")}</button>
                    <button onClick={() => choose("加槓")}>{keycap("加槓")}</button>
                  </>
                )}
              </>
            )}
            <button class="cancel" onClick={() => selectTab(commandTab)}>
              {m.cancel({}, options)}
            </button>
          </div>
        )}
        {commands && !action && (
          <div class="command-keys">
            {(board ? gameKeys : handKeys).map((key) => (
              <button key={key} onClick={() => choose(key)}>
                {keycap(key)}
              </button>
            ))}
          </div>
        )}
        {!commands && (
          <div class="keys">
            {tiles.slice(suit * 9, suit * 9 + 9).map((tile) => (
              <button
                key={tile}
                title={tile}
                disabled={action === "上" && suit === 3}
                onClick={() => pick(tile)}
              >
                <span>{tile}</span>
                {displayCode(tile)}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

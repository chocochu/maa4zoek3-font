import { m } from "../../.cache/paraglide/messages";
import type { Locale } from "../../.cache/paraglide/runtime";
import { gameCodes } from "./tiles.ts";

export function Walkthrough({
  record,
  latin,
  options,
  insert,
  keyboard,
}: {
  record: string;
  latin: boolean;
  options: { locale: Locale };
  insert: (value: string) => void;
  keyboard: boolean;
}) {
  const source: { locale: Locale } = { locale: latin ? "en" : "zh-HK" };
  const opening = m.home_record({}, source);
  const pung = m.home_pung({}, source);
  const discard = m.home_discard({}, source);
  const pass = latin ? " " + gameCodes["過"] : "過";
  const draw = latin ? gameCodes["摸"]! : "摸";
  const steps = [
    {
      record: opening,
      prompt: m.offer({}, options),
      actions: [
        [pung, m.pung({}, options)],
        [pass, m.pass({}, options)],
      ],
    },
    {
      record: opening + pung,
      prompt: m.claimed({}, options),
      actions: [[discard, m.discard({}, options)]],
    },
    {
      record: opening + pass,
      prompt: m.played({}, options),
      actions: [[draw, m.draw({}, options)]],
    },
  ] as const;
  const step = steps.find((item) => item.record === record);
  if (!step)
    return (
      <>
        {!keyboard && (latin ? m.shortcuts({}, options) : m.moves({}, options))}{" "}
        <a href="#english-game-commands">{m.commands({}, options)} ↓</a>
      </>
    );
  return (
    <>
      {step.prompt}{" "}
      {step.actions.map(([command, label]) => {
        const key = command.trim();
        return (
          <button key={key} onClick={() => insert(key)}>
            {key === label || (!latin && options.locale === "zh-HK") ? key : label + " · " + key}
          </button>
        );
      })}
    </>
  );
}

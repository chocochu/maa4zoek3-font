import { useState, useLayoutEffect, useRef } from "preact/hooks";
import { isGame } from "./rack.ts";

function gameInURL() {
  const text = new URLSearchParams(location.search).get("game") ?? "";
  return isGame(text) && !/[\r\n]/.test(text) ? text : "";
}

export function useRecord(initial: string) {
  const [raw, update] = useState(() => gameInURL() || initial);
  const saved = useRef(gameInURL());
  const board = isGame(raw);
  // Keep one history entry per game. Trying a static hand leaves it available
  // to resume. An explicit clear starts a blank entry so Back still works.
  function setRaw(value: string, fresh = false) {
    update(value);
    const game = isGame(value) ? value : "";
    if ((!game && !fresh) || game === saved.current) return;
    const url = new URL(location.href);
    if (game) url.searchParams.set("game", game);
    else url.searchParams.delete("game");
    if (fresh && game) url.hash = "playground";
    if (fresh || !board) history.pushState(null, "", url);
    else history.replaceState(null, "", url);
    saved.current = game;
  }

  useLayoutEffect(() => {
    function restore() {
      const game = gameInURL();
      if (game === saved.current) return;
      saved.current = game;
      update(game || initial);
    }
    window.addEventListener("popstate", restore);
    return () => window.removeEventListener("popstate", restore);
  }, [initial]);

  return { raw, setRaw, board, saved: saved.current };
}

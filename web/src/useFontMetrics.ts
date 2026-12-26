import { useState, useLayoutEffect, useRef } from "preact/hooks";
import type { RefObject } from "preact";

export function useFontMetrics(
  hand: RefObject<HTMLTextAreaElement | null>,
  board: boolean,
  text: string,
  supported: boolean,
  setJoinWords: (join: boolean) => void,
) {
  const awards = useRef<HTMLDivElement>(null);
  const diagnosis = useRef<HTMLDivElement>(null);
  const declared = useRef<HTMLDivElement>(null);
  const probe = useRef<HTMLSpanElement>(null);
  const joined = useRef<HTMLSpanElement>(null);
  const pieces = useRef<HTMLSpanElement>(null);
  const [missingBoard, setMissingBoard] = useState(false);
  const [scored, setScored] = useState(false);
  const [warning, setWarning] = useState(false);
  useLayoutEffect(() => {
    const target = hand.current!;
    function measure() {
      // The OpenType features have zero advance until the font finds a
      // declared meld or a winning hand. No scoring rules live in JS.
      if (document.fonts.check("40px maa4zoek3")) {
        // Only the complete hand scores. A wider joined version indicates
        // that ordinary spaces split the hand into independent runs.
        setJoinWords(joined.current!.offsetWidth > probe.current!.offsetWidth);
        // Some shapers return no game glyphs while the separate frame still paints.
        setMissingBoard(pieces.current?.offsetWidth === 0);
      }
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
  }, [hand, board, text, supported, scored, warning, setJoinWords]);

  return { awards, diagnosis, declared, probe, joined, pieces, missingBoard, scored, warning };
}

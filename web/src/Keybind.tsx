import { h, type ComponentChildren } from "preact";
import { useLayoutEffect, useMemo, useRef, useState } from "preact/hooks";
import { m } from "../../.cache/paraglide/messages";
import { useLanguage } from "./language.ts";
import { bindingFor, keyParts, type Context } from "./keybinds.ts";
import { shortForms, verbKeys, type Tile } from "./inputs.ts";

export function Keybind({
  children,
  inControl = false,
}: {
  children: string;
  inControl?: boolean;
}) {
  return (
    <span class="keybind" tabIndex={inControl ? undefined : 0}>
      {children}
    </span>
  );
}

export function KeyText({
  text,
  context = "prose",
  inControl = false,
}: {
  text: string;
  context?: Context;
  inControl?: boolean;
}) {
  return keyParts(text, context).map((part, i) =>
    part.key ? (
      <Keybind key={i} inControl={inControl}>
        {part.text}
      </Keybind>
    ) : (
      part.text
    ),
  );
}

// Only trusted, checked-in guide HTML enters here. Walk text nodes, leaving
// links, code listings and the font's shaped examples in their original runs.
export function GuideMarkup({ html, mode }: { html: string; mode: "hand" | "game" }) {
  const content = useMemo(() => {
    const template = document.createElement("template");
    template.innerHTML = html;
    function render(node: ChildNode, context: Context | null): ComponentChildren {
      if (node instanceof Text) {
        return context ? <KeyText text={node.data} context={context} /> : node.data;
      }
      if (!(node instanceof HTMLElement)) return null;
      const tag = node.localName;
      if (tag === "a" || tag === "pre") context = null;
      if (tag === "code" && (context || node.classList.contains("language-text"))) context = mode;
      if (node.classList.contains("install-tiles")) context = "hand";
      const props = Object.fromEntries(Array.from(node.attributes, (a) => [a.name, a.value]));
      return h(
        tag,
        props,
        Array.from(node.childNodes, (child) => render(child, context)),
      );
    }
    return Array.from(template.content.childNodes, (node) => render(node, "prose"));
  }, [html, mode]);
  return <div>{content}</div>;
}

function List({ inputs }: { inputs: string[] }) {
  return (
    <div class="key-list">
      {inputs.map((key) => (
        <kbd key={key}>{key}</kbd>
      ))}
    </div>
  );
}

function TileKeys({ tile }: { tile: Tile }) {
  const options = useLanguage();
  return (
    <>
      <List inputs={[...tile.codes, ...tile.han.slice(1)]} />
      <div class="key-note">{m.key_names({}, options)}</div>
      <div class="key-names">
        {tile.names.map((word) => (
          <kbd key={word}>{word}</kbd>
        ))}
      </div>
    </>
  );
}

function KeyRow({ label, inputs }: { label: string; inputs: string[] }) {
  return (
    <div class="key-row">
      <span>{label}</span>
      <List inputs={inputs} />
    </div>
  );
}

function Alternatives({ text }: { text: string }) {
  const options = useLanguage();
  const binding = bindingFor(text);
  if (!binding) return null;
  const { title, groups, tile, move } = binding;
  const preview = tile ? title : move?.tiles.map((item) => item.han[0]).join("");
  return (
    <>
      <div class="key-heading">
        {preview && (
          <span aria-hidden="true" class="maa4zoek3">
            {preview}
          </span>
        )}
        <strong lang="zh-HK">{title}</strong>
        {tile && <span>{m.key_tile({}, options)}</span>}
        {move && <kbd>{move.code}</kbd>}
      </div>
      {tile ? (
        <TileKeys tile={tile} />
      ) : move ? (
        <>
          <div class="key-rows">
            <KeyRow label={m.key_action({}, options)} inputs={verbKeys(move.action)} />
            {move.tiles.map((item, i) => (
              <KeyRow
                key={i}
                label={
                  move.tiles.length === 1
                    ? m.key_argument({}, options)
                    : i === 0
                      ? m.key_claimed({}, options)
                      : m.key_held({}, options)
                }
                inputs={shortForms(item)}
              />
            ))}
          </div>
          {move.tiles.length === 3 && <div class="key-note">{m.key_swap({}, options)}</div>}
        </>
      ) : (
        <div class="key-rows">
          {groups.map(({ scope, inputs }) => (
            <KeyRow
              key={scope}
              label={m[`key_${scope}`]({}, options)}
              inputs={inputs.filter((value) => value !== title)}
            />
          ))}
        </div>
      )}
    </>
  );
}

const id = "keybind-tooltip";

function position(tip: HTMLElement, anchor: HTMLElement) {
  const rect = anchor.getBoundingClientRect();
  const gap = 8;
  const inset = 12;
  const above = rect.top - gap - inset;
  const below = window.innerHeight - rect.bottom - gap - inset;
  tip.style.maxHeight = "";
  const bottom = tip.offsetHeight <= below || below >= above;
  tip.style.maxHeight = Math.max(0, bottom ? below : above) + "px";
  const center = rect.left + (rect.width - tip.offsetWidth) / 2;
  const right = document.documentElement.clientWidth - tip.offsetWidth - inset;
  tip.style.left = Math.max(inset, Math.min(center, right)) + "px";
  tip.style.top = (bottom ? rect.bottom + gap : rect.top - tip.offsetHeight - gap) + "px";
}

// One floating layer for the whole guide. In particular, it must sit
// outside scrollable tables and the filtered tile glyphs.
export function KeybindTooltip() {
  const { locale } = useLanguage();
  const [anchor, show] = useState<HTMLElement | null>(null);
  const tip = useRef<HTMLDivElement>(null);

  useLayoutEffect(() => {
    if (!anchor) return undefined;
    position(tip.current!, anchor);
    anchor.setAttribute("aria-describedby", id);
    return () => anchor.removeAttribute("aria-describedby");
  }, [anchor]);

  useLayoutEffect(() => {
    let timer: number | undefined;
    function close() {
      window.clearTimeout(timer);
      show(null);
    }
    function handle(event: Event) {
      if (!(event.target instanceof Element)) return;
      if (
        event instanceof PointerEvent &&
        event.type !== "pointerdown" &&
        event.pointerType === "touch"
      )
        return;
      const key = event.target.closest<HTMLElement>(".keybind");
      const inside = tip.current?.contains(event.target);
      if (!inside && !key && event.type !== "pointerdown") return;
      window.clearTimeout(timer);
      if (event.type === "pointerout" || event.type === "focusout") {
        // Leave enough time to move across the gap and select a spelling.
        timer = window.setTimeout(close, 160);
      } else if (!inside) show(key);
    }
    function dismiss(event: Event) {
      if (event instanceof KeyboardEvent && event.key !== "Escape") return;
      if (event.target === tip.current) return;
      close();
    }
    const events = ["pointerover", "pointerout", "pointerdown", "focusin", "focusout"];
    for (const type of events) document.addEventListener(type, handle);
    document.addEventListener("keydown", dismiss);
    window.addEventListener("scroll", dismiss, true);
    window.addEventListener("resize", dismiss);
    window.addEventListener("hashchange", dismiss);
    return () => {
      close();
      for (const type of events) document.removeEventListener(type, handle);
      document.removeEventListener("keydown", dismiss);
      window.removeEventListener("scroll", dismiss, true);
      window.removeEventListener("resize", dismiss);
      window.removeEventListener("hashchange", dismiss);
    };
  }, [locale]);

  return (
    anchor && (
      <div key={anchor.textContent} ref={tip} id={id} role="tooltip">
        <Alternatives text={anchor.textContent} />
      </div>
    )
  );
}

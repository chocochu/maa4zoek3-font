import { useLayoutEffect, useState } from "preact/hooks";
import { m } from "../../.cache/paraglide/messages";
import { useLanguage } from "./language.ts";
import type { GuideBlock, Illustration } from "../content.ts";
import { displayText, fontClass } from "./specimen.ts";
import { Icon } from "./Icon.tsx";

import tiles from "../../docs/tiles-and-hand-records.md";
import playing from "../../docs/playing.md";
import commands from "../../docs/commands.md";
import rules from "../../docs/house-rules.md";
import scoring from "../../docs/scoring.md";
import installation from "../../docs/installation.md";
import enTiles from "../../docs/en/tiles-and-hand-records.md";
import enPlaying from "../../docs/en/playing.md";
import enCommands from "../../docs/en/commands.md";
import enRules from "../../docs/en/house-rules.md";
import enScoring from "../../docs/en/scoring.md";
import enInstallation from "../../docs/en/installation.md";

const topics = [
  { id: "tiles-and-hand-records", label: m.home_inputs, "zh-HK": tiles, en: enTiles },
  { id: "playing", label: m.home_playing, "zh-HK": playing, en: enPlaying },
  { id: "commands", label: m.home_commands, "zh-HK": commands, en: enCommands },
  { id: "house-rules", label: m.home_rules, "zh-HK": rules, en: enRules },
  { id: "scoring", label: m.home_scoring, "zh-HK": scoring, en: enScoring },
] as const;

function GuideFigure({ figure }: { figure: Illustration }) {
  const { title, examples, style } = figure;
  const [selected, select] = useState(0);
  const example = examples[selected] ?? examples[0]!;
  const input = displayText(example.record, true);
  return (
    <figure class="guide-figure">
      {examples.length > 1 && (
        <div class="variants" role="group" aria-label={title}>
          {examples.map((item, i) => (
            <button
              key={item.label}
              type="button"
              aria-pressed={item === example}
              onClick={() => select(i)}
            >
              {item.label}
            </button>
          ))}
        </div>
      )}
      <div aria-hidden="true" class={`sample example-${style}`}>
        <div class={fontClass(style === "wide" ? "Wide" : "Regular")}>{input}</div>
        {style === "score" && <div class="maa4zoek3 seals">{input}</div>}
      </div>
      <figcaption aria-live="polite" aria-atomic="true">
        <div class="example-input">
          <Icon name="input" />
          <code>{example.record}</code>
        </div>
        {example.caption}
      </figcaption>
    </figure>
  );
}

function Blocks({ blocks }: { blocks: GuideBlock[] }) {
  return (
    <>
      {blocks.map((block, i) =>
        typeof block === "string" ? (
          <div key={i} dangerouslySetInnerHTML={{ __html: block }} />
        ) : (
          <GuideFigure key={i} figure={block} />
        ),
      )}
    </>
  );
}

function Sections({ page }: { page: typeof installation }) {
  return (
    <>
      {page.sections.map(({ id, title, body }) => (
        <details key={id} id={id}>
          <summary>{title}</summary>
          <Blocks blocks={body} />
        </details>
      ))}
    </>
  );
}

export function Guides() {
  const options = useLanguage();
  const { locale } = options;
  const install = locale === "en" ? enInstallation : installation;
  const [active, setActive] = useState<string>(topics[0].id);

  useLayoutEffect(() => {
    function follow(scroll: boolean) {
      const target = document.getElementById(location.hash.slice(1));
      if (!target) return;
      const section = target.closest("details");
      const article = target.closest("article");
      if (section) section.open = true;
      if (!article) return;
      setActive(article.id);
      // A browser can't scroll to a heading until Preact reveals its article.
      if (scroll || article.hidden) requestAnimationFrame(() => target.scrollIntoView());
    }
    function navigate() {
      follow(true);
    }
    follow(false);
    window.addEventListener("hashchange", navigate);
    return () => window.removeEventListener("hashchange", navigate);
  }, [locale]);

  return (
    <>
      <section id="installation" aria-label={m.home_install({}, options)}>
        <Blocks blocks={install.intro} />
        <div>
          <Sections page={install} />
        </div>
      </section>
      <section id="reference">
        <aside>
          <h2>{m.home_reference({}, options)}</h2>
          <nav aria-label={m.home_reference({}, options)}>
            {topics.map(({ id, label }) => (
              <a key={id} href={`#${id}`} aria-current={active === id ? "location" : undefined}>
                {label({}, options)}
              </a>
            ))}
          </nav>
        </aside>
        <div class="guides">
          {topics.map((topic) => (
            <article key={topic.id} id={topic.id} hidden={active !== topic.id}>
              <Blocks blocks={topic[locale].intro} />
              <Sections page={topic[locale]} />
            </article>
          ))}
        </div>
      </section>
    </>
  );
}

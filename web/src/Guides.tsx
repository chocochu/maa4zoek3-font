import { useLayoutEffect, useState } from "preact/hooks";
import { m } from "../../.cache/paraglide/messages";
import type { Locale } from "../../.cache/paraglide/runtime";

import commands from "../../docs/commands.md";
import installation from "../../docs/installation.md";
import playing from "../../docs/playing.md";
import scoring from "../../docs/scoring.md";
import enCommands from "../../docs/en/commands.md";
import enInstallation from "../../docs/en/installation.md";
import enPlaying from "../../docs/en/playing.md";
import enScoring from "../../docs/en/scoring.md";

const articles = ["commands", "playing", "scoring"] as const;
const documents = {
  "zh-HK": { commands, installation, playing, scoring },
  en: {
    commands: enCommands,
    installation: enInstallation,
    playing: enPlaying,
    scoring: enScoring,
  },
};

const topics = [
  ["commands", m.home_commands],
  ["tiles-and-hand-records", m.home_inputs],
  ["playing", m.home_playing],
  ["house-rules", m.home_rules],
  ["scoring", m.home_scoring],
] as const;

export function Guides({ locale }: { locale: Locale }) {
  const docs = documents[locale];
  const firstPlatform = docs.installation.indexOf("<details ");
  const options = { locale };
  const [active, setActive] = useState({ article: "commands", topic: "commands" });

  useLayoutEffect(() => {
    function follow(scroll: boolean) {
      const target = document.getElementById(location.hash.slice(1));
      if (!target) return;
      const section = target.closest("details");
      const article = target.closest("article");
      if (section && (article || section.closest("#installation"))) section.open = true;
      if (!article) return;
      const topic = topics.find(([id]) => id === section?.id)?.[0] ?? article.id;
      setActive({ article: article.id, topic });
      // A browser can't scroll to a heading until Preact reveals its article.
      if (scroll) requestAnimationFrame(() => target.scrollIntoView());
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
        <div dangerouslySetInnerHTML={{ __html: docs.installation.slice(0, firstPlatform) }} />
        <div dangerouslySetInnerHTML={{ __html: docs.installation.slice(firstPlatform) }} />
      </section>
      <section id="reference">
        <aside>
          <h2>{m.home_reference({}, options)}</h2>
          <nav aria-label={m.home_reference({}, options)}>
            {topics.map(([id, label]) => (
              <a
                key={id}
                href={`#${id}`}
                aria-current={active.topic === id ? "location" : undefined}
              >
                {label({}, options)}
              </a>
            ))}
          </nav>
          <a href="#playground">{m.home_back({}, options)} ↑</a>
        </aside>
        <div class="guides">
          {articles.map((id) => (
            <article
              key={id}
              id={id}
              hidden={active.article !== id}
              dangerouslySetInnerHTML={{ __html: docs[id] }}
            />
          ))}
        </div>
      </section>
    </>
  );
}

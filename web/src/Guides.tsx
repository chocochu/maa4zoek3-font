import { useLayoutEffect, useState } from "preact/hooks";
import { m } from "../../.cache/paraglide/messages";
import type { Locale } from "../../.cache/paraglide/runtime";

const articles = ["commands", "playing", "scoring"] as const;
const documents = import.meta.glob<string>(["../../docs/*.md", "../../docs/en/*.md"], {
  import: "default",
  eager: true,
});

const topics = [
  ["commands", m.home_commands],
  ["tiles-and-hand-records", m.home_inputs],
  ["playing", m.home_playing],
  ["house-rules", m.home_rules],
  ["scoring", m.home_scoring],
] as const;

export function Guides({ locale }: { locale: Locale }) {
  const folder = locale === "en" ? "../../docs/en" : "../../docs";
  const guide = (name: string) => documents[`${folder}/${name}.md`]!;
  const installation = guide("installation");
  const firstPlatform = installation.indexOf("<details ");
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
        <div dangerouslySetInnerHTML={{ __html: installation.slice(0, firstPlatform) }} />
        <div dangerouslySetInnerHTML={{ __html: installation.slice(firstPlatform) }} />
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
              dangerouslySetInnerHTML={{ __html: guide(id) }}
            />
          ))}
        </div>
      </section>
    </>
  );
}

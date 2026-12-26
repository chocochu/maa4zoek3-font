import type { ComponentChildren } from "preact";
import { useLayoutEffect, useRef, useState } from "preact/hooks";
import { m } from "../../.cache/paraglide/messages";
import type { Locale } from "../../.cache/paraglide/runtime";
import { Guides } from "./Guides.tsx";
import { KeyText } from "./Keybind.tsx";
import { Playground } from "./Playground.tsx";
import { Language, useLanguage } from "./language.ts";
import { displayText, fontClass, demos, type Example } from "./specimen.ts";
import { Icon } from "./Icon.tsx";
import demo from "./assets/demo.mp4";
import tiles from "./assets/tiles.svg";

type Play = { onPlay: (example: Example) => void };

// Only checked-in translations with inline links or code use rich text.
function Paragraph({ id, children }: { id?: string; children: string }) {
  return <p id={id} dangerouslySetInnerHTML={{ __html: children }} />;
}

function Header({ onSwitch }: { onSwitch: () => void }) {
  const options = useLanguage();
  return (
    <header class="wrap">
      <a class="brand" href="#top">
        <span aria-hidden="true">一索</span>maa4zoek3
      </a>
      <nav aria-label={m.home_main({}, options)}>
        <a href="#playground">{m.home_playground({}, options)}</a>
        <a href="#installation">{m.home_install({}, options)}</a>
        <a href="#reference">{m.home_reference({}, options)}</a>
        <a href="#faq">{m.home_faq({}, options)}</a>
      </nav>
      <div class="actions">
        <button id="language" lang={m.home_other({}, options)} type="button" onClick={onSwitch}>
          <Icon name="language" />
          {m.home_language({}, options)}
        </button>
        <div class="downloads" role="group" aria-label={m.home_download({}, options)}>
          <a
            class="download"
            href="fonts/maa4zoek3.ttf"
            download
            title={m.home_ttf({}, options)}
            aria-label={m.home_ttf({}, options)}
          >
            <Icon name="download" />
            TTF
          </a>
          <a
            class="download"
            href="fonts/maa4zoek3.woff2"
            download
            title={m.home_woff({}, options)}
            aria-label={m.home_woff({}, options)}
          >
            WOFF2
          </a>
        </div>
      </div>
    </header>
  );
}

function PlayLink({
  onPlay,
  record,
  style,
  children,
}: Play & Example & { children: ComponentChildren }) {
  return (
    <a
      href="#playground"
      onClick={(event) => {
        event.preventDefault();
        onPlay({ record, style });
      }}
    >
      {children}
    </a>
  );
}

function Hero({ onPlay }: Play) {
  const options = useLanguage();
  const demoHand = demos[options.locale];
  const dialog = useRef<HTMLDialogElement>(null);
  const video = useRef<HTMLVideoElement>(null);
  return (
    <>
      <section class="hero" aria-labelledby="title">
        <div>
          <h1 id="title" lang="zh-HK">
            麻雀體
            <span aria-hidden="true">
              香<br />港
            </span>
          </h1>
          <h2>{m.home_title({}, options)}</h2>
          <Paragraph>{m.home_intro({}, options)}</Paragraph>
          <a
            id="watch"
            href={demo}
            aria-haspopup="dialog"
            onClick={(event) => {
              if (event.metaKey || event.ctrlKey || event.shiftKey || !dialog.current?.showModal)
                return;
              event.preventDefault();
              dialog.current.showModal();
              const player = video.current!;
              player.src = event.currentTarget.href;
              // Leave native controls available if autoplay is blocked.
              void player.play().catch(() => {});
            }}
          >
            <Icon name="watch" />
            {m.home_watch({}, options)}
          </a>
        </div>
        <img width="640" height="400" src={tiles} alt={m.home_art({}, options)} />
      </section>
      <dialog
        ref={dialog}
        id="demo"
        aria-labelledby="demo-title"
        onClose={() => video.current?.pause()}
      >
        <form method="dialog">
          <strong id="demo-title">{m.home_demoTitle({}, options)}</strong>
          <button aria-label={m.home_close({}, options)}>
            <Icon name="close" />
          </button>
        </form>
        <video
          ref={video}
          width="1200"
          height="776"
          playsInline
          controls
          muted
          aria-describedby="moves"
        />
        <Paragraph id="moves">{m.home_moves({ record: demoHand.continued }, options)}</Paragraph>
        <PlayLink
          record={demoHand.continued}
          style="Wide"
          onPlay={(example) => {
            dialog.current!.close();
            onPlay(example);
          }}
        >
          {m.home_continue({}, options)} →
        </PlayLink>
      </dialog>
    </>
  );
}

function Styles({ onPlay }: Play) {
  const options = useLanguage();
  const demoHand = demos[options.locale];
  const samples = [
    [
      "Regular",
      m.home_sortedHand({}, options),
      m.home_regularNote({}, options),
      m.home_trySort({}, options),
    ],
    ["Wide", demoHand.sorted, m.home_wideNote({}, options), m.home_tryWide({}, options)],
    ["Board", demoHand.sorted, m.home_boardNote({}, options), m.home_tryBoard({}, options)],
  ] as const;
  return (
    <section id="styles" aria-labelledby="styles-title">
      <h2 id="styles-title">{m.home_stylesTitle({}, options)}</h2>
      <div class="specimens">
        {samples.map(([style, record, note, action]) => (
          <section key={style}>
            <h3>{style}</h3>
            <Paragraph>{note}</Paragraph>
            <div class="sample" aria-hidden="true">
              <div class={fontClass(style)}>{displayText(record, true)}</div>
            </div>
            <div class="sample-actions">
              <code>
                <KeyText text={record} context={style === "Regular" ? "hand" : "game"} />
              </code>
              <PlayLink record={record} style={style} onPlay={onPlay}>
                {action} ↑
              </PlayLink>
            </div>
          </section>
        ))}
      </div>
    </section>
  );
}

function FAQ() {
  const options = useLanguage();
  const topics = ["editor", "seed", "clip", "save", "rules", "art"] as const;
  return (
    <section id="faq">
      <h2>{m.home_faq({}, options)}</h2>
      <div>
        {topics.map((topic) => (
          <details key={topic} id={topic === "seed" ? "seed-characters" : undefined}>
            <summary>{m[`home_${topic}Q`]({}, options)}</summary>
            <Paragraph>{m[`home_${topic}A`]({}, options)}</Paragraph>
          </details>
        ))}
      </div>
    </section>
  );
}

function Footer() {
  const options = useLanguage();
  return (
    <footer class="wrap">
      <strong>麻雀體 · maa4zoek3</strong>
      <a href="#top">{m.home_top({}, options)} ↑</a>
    </footer>
  );
}

export function App() {
  const [locale, setLocale] = useState<Locale>("zh-HK");
  const [example, setExample] = useState<Example | null>(null);
  const options = { locale };
  const title = m.home_title({}, options);
  useLayoutEffect(() => {
    document.documentElement.lang = locale;
    document.title = "麻雀體 · maa4zoek3 — " + title;
  }, [locale, title]);
  return (
    <Language.Provider value={locale}>
      <Header onSwitch={() => setLocale(locale === "en" ? "zh-HK" : "en")} />
      <main class="wrap">
        <Hero onPlay={setExample} />
        <section id="playground" aria-label={m.home_playground({}, options)}>
          <Playground example={example} />
        </section>
        <Styles onPlay={setExample} />
        <Guides />
        <FAQ />
      </main>
      <Footer />
    </Language.Provider>
  );
}

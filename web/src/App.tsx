import type { ComponentChildren } from "preact";
import { useLayoutEffect, useRef, useState } from "preact/hooks";
import { m } from "../../.cache/paraglide/messages";
import type { Locale } from "../../.cache/paraglide/runtime";
import { Guides } from "./Guides.tsx";
import { Playground, type Example } from "./Playground.tsx";
import demo from "./assets/demo.mp4";
import tiles from "./assets/tiles.svg";

type HomeKey = Extract<keyof typeof m, `home_${string}`>;
type Copy = { t: (key: HomeKey) => string };
type Play = { onPlay: (example: Example) => void };

// Only checked-in translations with inline links or code use rich text.
function Paragraph({ id, children }: { id?: string; children: string }) {
  return <p id={id} dangerouslySetInnerHTML={{ __html: children }} />;
}

function Header({ t, onSwitch }: Copy & { onSwitch: () => void }) {
  return (
    <header class="wrap">
      <a class="brand" href="#top">
        <span aria-hidden="true">一索</span>maa4zoek3
      </a>
      <nav aria-label={t("home_main")}>
        <a href="#playground">{t("home_playground")}</a>
        <a href="#start">{t("home_start")}</a>
        <a href="#installation">{t("home_install")}</a>
        <a href="#reference">{t("home_reference")}</a>
        <a href="#faq">{t("home_faq")}</a>
      </nav>
      <div class="actions">
        <button id="language" lang={t("home_other")} type="button" onClick={onSwitch}>
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <circle cx="12" cy="12" r="10" />
            <ellipse cx="12" cy="12" rx="4.5" ry="10" />
            <path d="M2 12h20" />
          </svg>
          {t("home_language")}
        </button>
        <div class="downloads" role="group" aria-label={t("home_download")}>
          <a
            class="download"
            href="fonts/maa4zoek3.ttf"
            download
            title={t("home_ttf")}
            aria-label={t("home_ttf")}
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4" />
            </svg>
            TTF
          </a>
          <a
            class="download"
            href="fonts/maa4zoek3.woff2"
            download
            title={t("home_woff")}
            aria-label={t("home_woff")}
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

function Hero({ t, onPlay }: Copy & Play) {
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
          <h2>{t("home_title")}</h2>
          <Paragraph>{t("home_intro")}</Paragraph>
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
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <circle cx="12" cy="12" r="11" fill="currentColor" stroke="none" />
              <path d="M10 7.5v9l7-4.5z" fill="var(--paper)" stroke="none" />
            </svg>
            {t("home_watch")}
          </a>
        </div>
        <img width="640" height="400" src={tiles} alt={t("home_art")} />
      </section>
      <dialog
        ref={dialog}
        id="demo"
        aria-labelledby="demo-title"
        onClose={() => video.current?.pause()}
      >
        <form method="dialog">
          <strong id="demo-title">{t("home_demoTitle")}</strong>
          <button aria-label={t("home_close")}>
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="m6 6 12 12M6 18 18 6" />
            </svg>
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
        <Paragraph id="moves">{t("home_moves")}</Paragraph>
        <PlayLink
          record={t("home_record") + t("home_pung") + t("home_discard")}
          style="Wide"
          onPlay={(example) => {
            dialog.current!.close();
            onPlay(example);
          }}
        >
          {t("home_continue")} →
        </PlayLink>
      </dialog>
    </>
  );
}

function Walkthrough({ t, onPlay }: Copy & Play) {
  const record = t("home_record");
  return (
    <section id="start">
      <h2>{t("home_first")}</h2>
      <p>
        {t("home_gameNote")} <a href="#game-limits">{t("home_limits")} ↓</a>
      </p>
      <div class="steps">
        <div>
          <b>01</b>
          <h3>{t("home_styles")}</h3>
          <Paragraph>{t("home_choose")}</Paragraph>
          <a href="#styles">{t("home_compare")} ↓</a>
        </div>
        <div>
          <b>02</b>
          <h3>{t("home_deal")}</h3>
          <Paragraph>{t("home_draw")}</Paragraph>
          <PlayLink onPlay={onPlay} record={record} style="Board">
            {t("home_try")} ↑
          </PlayLink>
        </div>
        <div>
          <b>03</b>
          <h3>{t("home_claim")}</h3>
          <Paragraph>{t("home_take")}</Paragraph>
          <PlayLink
            onPlay={onPlay}
            record={record + t("home_pung") + t("home_discard")}
            style="Board"
          >
            {t("home_see")} ↑
          </PlayLink>
        </div>
      </div>
    </section>
  );
}

function Styles({ t, onPlay }: Copy & Play) {
  const deal = t("home_record") + t("home_order");
  const samples = [
    ["Regular", t("home_sortedHand"), t("home_regularNote"), t("home_trySort")],
    ["Wide", deal, t("home_wideNote"), t("home_tryWide")],
    ["Board", deal, t("home_boardNote"), t("home_tryBoard")],
  ] as const;
  return (
    <section id="styles" aria-labelledby="styles-title">
      <div class="styles-heading">
        <h2 id="styles-title">{t("home_stylesTitle")}</h2>
        <a href="examples/Styles.rtf" download>
          Styles.rtf ↓
        </a>
      </div>
      <div class="specimens">
        {samples.map(([style, record, note, action]) => (
          <section key={style}>
            <h3>{style}</h3>
            <Paragraph>{note}</Paragraph>
            <div class="sample" aria-hidden="true">
              {/* Keep spaced commands together in one WebKit shaping run. */}
              <div class={style === "Regular" ? "maa4zoek3" : `maa4zoek3-${style.toLowerCase()}`}>
                {record.replaceAll(" ", "\u202f")}
              </div>
            </div>
            <div class="sample-actions">
              <code>{record}</code>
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

function FAQ({ t }: Copy) {
  const topics = ["editor", "clip", "save", "rules", "art"] as const;
  return (
    <section id="faq">
      <h2>{t("home_faq")}</h2>
      {topics.map((topic) => (
        <details key={topic}>
          <summary>{t(`home_${topic}Q`)}</summary>
          <Paragraph>{t(`home_${topic}A`)}</Paragraph>
        </details>
      ))}
    </section>
  );
}

function Footer({ t }: Copy) {
  return (
    <footer class="wrap">
      <strong>麻雀體 · maa4zoek3</strong>
      <a href="examples/play.html">{t("home_puzzles")} ↗</a>
      <a href="examples/record.html">{t("home_replay")} ↗</a>
      <a href="experiments/table/index.html">{t("home_table")} ↗</a>
      <a href="#top">{t("home_top")} ↑</a>
    </footer>
  );
}

export function App() {
  const [locale, setLocale] = useState<Locale>("zh-HK");
  const [example, setExample] = useState<Example | null>(null);
  const t = (key: HomeKey) => m[key]({}, { locale });
  const title = t("home_title");
  useLayoutEffect(() => {
    document.documentElement.lang = locale;
    document.title = "麻雀體 · maa4zoek3 — " + title;
  }, [locale, title]);
  return (
    <>
      <Header t={t} onSwitch={() => setLocale(locale === "en" ? "zh-HK" : "en")} />
      <main class="wrap">
        <Hero t={t} onPlay={setExample} />
        <section id="playground" aria-label={t("home_playground")}>
          <Playground language={locale} example={example} />
        </section>
        <Walkthrough t={t} onPlay={setExample} />
        <Styles t={t} onPlay={setExample} />
        <Guides locale={locale} />
        <FAQ t={t} />
      </main>
      <Footer t={t} />
    </>
  );
}

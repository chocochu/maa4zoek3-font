import type { ComponentChildren } from "preact";
import { useLayoutEffect, useRef, useState } from "preact/hooks";
import { m } from "../../.cache/paraglide/messages";
import type { Locale } from "../../.cache/paraglide/runtime";
import { pages, repository } from "../site";
import { Guides } from "./Guides";
import { KeyText } from "./Keybind";
import { Playground } from "./Playground";
import { Language, useLanguage, usePageLanguage } from "./language";
import { displayText, fontClass, sampleGame, type Example } from "./specimen";
import { Icon } from "./Icon";
import notes from "./assets/apps/apple-notes.svg";
import figma from "./assets/apps/figma.svg";
import excel from "./assets/apps/microsoft-excel.svg";
import powerpoint from "./assets/apps/microsoft-powerpoint.svg";
import word from "./assets/apps/microsoft-word.svg";
import obsidian from "./assets/apps/obsidian.svg";
import vscode from "./assets/apps/vscode.svg";
import github from "./assets/github.svg";
import tiles from "./assets/tiles.svg";

const ttf = "fonts/maa4zoek3.ttf";
const apps = {
  Word: word,
  Excel: excel,
  PowerPoint: powerpoint,
  Figma: figma,
  "Apple Notes": notes,
  Obsidian: obsidian,
  "VS Code": vscode,
};

type Play = { onPlay: (example: Example) => void };

// Only checked-in translations with inline links or code use rich text.
function Paragraph({ children }: { children: string }) {
  return <p dangerouslySetInnerHTML={{ __html: children }} />;
}

function FontFormats({ compact = false }: { compact?: boolean }) {
  const options = useLanguage();
  const formats = [
    ["TTF", ttf, m.home_ttf({}, options)],
    ["WOFF2", "fonts/maa4zoek3.woff2", m.home_woff({}, options)],
  ] as const;
  return formats.map(([format, href, hint]) => (
    <a key={format} href={href} download title={compact ? `${format} · ${hint}` : undefined}>
      <Icon name="download" />
      {format}
      {!compact && <span>{hint}</span>}
    </a>
  ));
}

function DownloadButton() {
  const options = useLanguage();
  const [open, setOpen] = useState(false);
  const picker = useRef<HTMLDivElement>(null);
  const toggle = useRef<HTMLButtonElement>(null);

  useLayoutEffect(() => {
    if (!open) return undefined;
    function dismiss(event: Event) {
      if (event.target instanceof Node && !picker.current?.contains(event.target)) setOpen(false);
    }
    document.addEventListener("pointerdown", dismiss);
    document.addEventListener("focusin", dismiss);
    return () => {
      document.removeEventListener("pointerdown", dismiss);
      document.removeEventListener("focusin", dismiss);
    };
  }, [open]);

  function close() {
    setOpen(false);
    toggle.current?.focus();
  }

  return (
    <div
      class="download-button"
      ref={picker}
      onKeyDown={(event) => {
        if (open && event.key === "Escape") close();
      }}
    >
      <a href={ttf} download title="TTF" onClick={() => setOpen(false)}>
        <Icon name="download" />
        {m.home_download({}, options)}
      </a>
      <button
        type="button"
        ref={toggle}
        aria-label={m.home_formats({}, options)}
        aria-expanded={open}
        aria-controls="font-formats"
        onClick={(event) => {
          event.currentTarget.focus({ preventScroll: true });
          setOpen(!open);
        }}
      >
        <Icon name="chevron" />
      </button>
      <div id="font-formats" hidden={!open} onClick={close}>
        <FontFormats />
      </div>
    </div>
  );
}

function Header({ onSwitch }: { onSwitch: (locale: Locale) => void }) {
  const options = useLanguage();
  const other = options.locale === "en" ? "zh-HK" : "en";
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
        <a
          id="language"
          lang={other}
          hrefLang={other}
          href={pages[other]}
          onClick={(event) => {
            if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
            event.preventDefault();
            onSwitch(other);
          }}
        >
          <Icon name="language" />
          {m.home_language({}, options)}
        </a>
        <div class="downloads" role="group" aria-label={m.home_download({}, options)}>
          <FontFormats compact />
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

function Hero() {
  const options = useLanguage();
  return (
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
        <div class="hero-actions">
          <DownloadButton />
          <a href={repository}>
            <img width="20" height="20" src={github} alt="" />
            GitHub
          </a>
        </div>
      </div>
      <img width="640" height="400" src={tiles} alt={m.home_art({}, options)} />
    </section>
  );
}

function Apps() {
  const options = useLanguage();
  return (
    <section id="apps" aria-labelledby="apps-title">
      <h2 id="apps-title">{m.home_appsTitle({}, options)}</h2>
      <Paragraph>{m.home_appsIntro({}, options)}</Paragraph>
      <ul>
        {Object.entries(apps).map(([name, logo]) => (
          <li key={name}>
            <img width="48" height="48" src={logo} alt="" loading="lazy" />
            {name}
          </li>
        ))}
      </ul>
    </section>
  );
}

function Styles({ onPlay }: Play) {
  const options = useLanguage();
  const game = sampleGame(options.locale === "en");
  const samples = [
    [
      "Regular",
      m.home_sortedHand({}, options),
      m.home_regularNote({}, options),
      m.home_trySort({}, options),
    ],
    ["Wide", game, m.home_wideNote({}, options), m.home_tryWide({}, options)],
    ["Board", game, m.home_boardNote({}, options), m.home_tryBoard({}, options)],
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
      <Paragraph>{m.home_license({}, options)}</Paragraph>
      <a href={repository}>GitHub</a>
      <a href="#top">{m.home_top({}, options)} ↑</a>
    </footer>
  );
}

export function App() {
  const { locale, switchLanguage } = usePageLanguage();
  const [example, setExample] = useState<Example | null>(null);
  const options = { locale };
  return (
    <Language.Provider value={locale}>
      <Header onSwitch={switchLanguage} />
      <main class="wrap">
        <Hero />
        <section id="playground" aria-label={m.home_playground({}, options)}>
          <Playground example={example} />
        </section>
        <Apps />
        <Styles onPlay={setExample} />
        <Guides />
        <FAQ />
      </main>
      <Footer />
    </Language.Provider>
  );
}

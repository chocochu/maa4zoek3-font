# Contributing to 麻雀體

[廣東話](CONTRIBUTING.md)

Install [maa4zoek3.ttf](fonts/maa4zoek3.ttf) to try the font. For the website, run `bun install --frozen-lockfile` and `bun dev`. Use `bun run build:web` and `bun run preview` to check the production build.

## Build and test

Run project tasks with [Bun](https://bun.sh/) 1.5 from the repository root. Run `bun run` to list them. The website only needs Bun. For Python tasks, install [uv](https://docs.astral.sh/uv/). It reads the locked dependencies and selects Python 3.12 for the TLA-Py models. The compiler supports Python 3.11 and newer.

The font tests and models use HarfBuzz’s `hb-shape`. Install it with `brew install harfbuzz` on macOS or `apt install libharfbuzz-bin` on Ubuntu.

```sh
bun install --frozen-lockfile
bun run build
bun run check
bun run test
```

- `bun run build` runs `build:fonts` before `build:web` so the page picks up the new font and tile vocabulary.
- `bun run check` generates the translation types, then runs `bun fmt --check`, `bun check` and `bun lint`. Use `bun fmt` to apply formatting.
- `bun run test` runs the web command tests, font checks and six models. Run each suite separately with `bun run test:web`, `bun run test:fonts` or `bun run test:models`.

### Generated files

The first font build downloads two pinned artwork sources and verifies their SHA-256 digests. Later builds reuse `.cache/`.

- `bun run build:fonts` builds the public TTF and WOFF2 in `fonts/`. [vocabulary.py](maa4zoek3/vocabulary.py) defines the shared inputs and writes [the site vocabulary](web/src/tiles.ts) and [the offline examples’ script](examples/tiles.js). Edit the compiler and commit the regenerated files. CI rebuilds and checks for a clean tree.
- `bun run build:experiments` builds [Wall](experiments/wall/README.en.md) and [Table](experiments/table/README.en.md) for local use. Git and the website exclude these four binaries. Font and model checks prepare missing or stale demo fonts automatically. The wall provides an independent inventory check.
- Set the release version in [pyproject.toml](pyproject.toml). The font revision uses one minor digit and two patch digits, so 1.0.0 becomes 1.000.

### Landing page

Keep the [embeddable stylesheet](fonts/maa4zoek3.css) beside the WOFF2. The site uses this CSS for all three style previews.

The browser mounts the [Preact app](web/src/App.tsx) in a small [HTML shell](web/index.html). Edit the [playground](web/src/Playground.tsx), [guide navigation](web/src/Guides.tsx) or [styles](web/src/style.css) there. Paraglide JS compiles [Cantonese](web/messages/zh-HK.json) and [English](web/messages/en.json) messages. The default locale is `zh-HK`. Keep both catalogs in sync. Only rich paragraphs accept trusted inline HTML. The reference comes from the [Cantonese guides](docs/) and [English translations](docs/en/). Keep the same section anchors so links work in both languages.

Run `bun dev` from the repository root. Vite loads [the entry point](web/src/main.tsx) and updates components and styles as you edit. The [keyboard](web/src/Keyboard.tsx) and [guide tooltips](web/src/Keybind.tsx) share the same [input parser](web/src/inputs.ts).

Run `bun run build:web` to build the site and `bun run preview` to serve it locally. Copy the contents of `web/dist/` to a static host. Git ignores this generated folder.

Edit the public site and repository URLs in [site.ts](web/site.ts). [discovery.ts](web/discovery.ts) generates both language pages, search and sharing metadata, the `llms.txt` index and the full guides in `llms-full.txt`. The share image and favicons live in [web/public/](web/public/).

Vercel deploys `main` to [maa4zoek3.chocology.dev](https://maa4zoek3.chocology.dev/). [vercel.json](vercel.json) runs the web build when the site or its inputs change, including the fonts and guides. Vercel, Vite preview and `web/dist/_headers` cache the preloaded, fingerprinted WOFF2 for one year. The HTML and fixed download URLs stay revalidatable.

CI builds both languages and checks message keys and placeholders. CI runs each TLA-Py model in a separate job.

### GitHub Releases

Run `bun run release` to check the desktop, source and web ZIPs locally. It packages only the current commit, writes its ID into each ZIP comment and verifies every entry in `dist/`.

To publish, push the tested commit to `main`, then push a new tag matching `v` plus the version in [pyproject.toml](pyproject.toml), for example `v1.0.0`. [GitHub Actions](.github/workflows/check.yml) publishes the three ZIPs with generated release notes once the fonts, website and all six models pass. The tag and ZIPs must still point to that commit.

### Check the game models

Run `bun run test:models` after rebuilding the fonts, or choose one command below. The [TLA-Py Python engine](https://tla-py.com/llms.txt) explores the allowed actions and compares the results with the compiled font shaped by HarfBuzz.

Local runs and CI discover the same files with `bun run test:models --list`. For a new `tests/model_NAME.py`, add the matching `test:NAME` shortcut in [package.json](package.json).

| Command | What the model checks |
| --- | --- |
| [`bun run test:turns`](tests/model_turns.py) | Deals an independent 136-tile wall. Checks each hand, river, exposed set, next seat, wall count, opponent score, rejected moves and undo. Fourteen deals branch through two East discards. Fourteen more follow selected paths to wins or exhaustion. |
| [`bun run test:claims`](tests/model_claims.py) | Explores up to four commands after the first discard in three deals at each minimum from 0 to 3番. Checks prompts, taking or passing, rejected calls, settlement and undo. |
| [`bun run test:interruptions`](tests/model_interruptions.py) | Tests 11 positions at all four minimums. Covers competing winners, 食糊 before a meld, 槓 before 上, skipped and revisited seats, the last discard, early settlement and undo. |
| [`bun run test:scoring`](tests/model_scoring.py) | Uses recursive hand decomposition to check pattern seals and totals for 21 hand examples. Varies the winning tile source and seven rule settings, including seat and round winds, minimums and caps. |
| [`bun run test:settlement`](tests/model_settlement.py) | Reads the four signed amounts from each receipt’s colour layers. Checks all 16 winner and payer pairs at 0–13番 plus 流局. Replays 11 games to verify receipt selection, unchanged tiles and undo. |
| [`bun run test:rules`](tests/model_rules.py) | Tests 220 combinations of four minimums, eleven caps and five round settings. Checks both languages, the initial deal, the final hands and rivers of an exhausted wall, a chain of calls and a wind-dependent win. |

The turn model tries every distinct legal East discard at selected positions after a call or draw on six deals. Elsewhere it uses a smaller selection of discards. Try `開枱[0015083]摸打四萬` to see North’s 槓 take precedence over South’s 上, then type `北碰` to claim North’s 東. The interruptions model checks that naming the wrong seat for 碰 changes only the 錯 indicator. It compares the entire board, including hidden tiles, wall count and prompts, then checks undo. A successful run covers only the positions and choices defined in each model.

## Making a change

- For an input or rules change, include a short example of the typed text and expected result. Add a regression case under [tests](tests/).
- For a layout change, check the style comparison in the playground in both languages. Open the Wide and Board examples and check the hand before selecting any text. Try a long record, a claim and a scored hand in the playground.
- Keep personal games outside [examples](examples/).

## Inside the font

[tiles.py](maa4zoek3/tiles.py) draws the faces, rotated claims and seals. [calls.py](maa4zoek3/calls.py) compiles the tile requirements and moves. Each declared set locks three logical slots. A kong displays four tiles and consumes four physical copies. The solver in [hand.py](maa4zoek3/hand.py) counts only the remaining loose tiles when testing for sets and a pair. A second pass checks for an all-runs interpretation. Suit, honour and terminal tests include the locked tiles.

The font replays up to 24 discards. Each pass removes the rightmost matching loose tile. Before replay, the font counts physical copies acquired in the deal, draws and claims. References to held tiles do not count twice. The editor also checks each prefix to explain mistakes. Keep each record in one shaping run.

OpenType substitutions start a total at 0 for a bare hand or discard or 1 for a self-draw, then update that glyph for each matching seal. Fixed hands override the sum. The default line displays all sets, matching seals and the total. The editor renders the same text with different OpenType stylistic sets. `ss01` positions a long rack on two rows, `ss02` keeps just the outcome seal alongside the tiles for width checks, `ss03` isolates declared sets, `ss04` shows loose tiles and the outcome, `ss05` shows patterns with the total, and `ss06` shows only the total.

The playground uses `ss07` for the game pieces and `ss08` for the separate table background drawn from 枱. Use `ss09` for free-form tiles and `ss10` to isolate the hand warnings.

[rules.py](maa4zoek3/rules.py) defines the typed settings. [qualify.py](maa4zoek3/qualify.py) checks the 1–3番 threshold on temporary hands for opponents, offers and passes. Keep its predicates aligned with the final scorer when changing pattern values.

[compiler.py](maa4zoek3/compiler.py) combines hand scoring and play. The [runtime](maa4zoek3/runtime/) (see the [glyph and lookup guide](docs/en/compiler.md)) emits OpenType rules to deal and replay every record. [game.py](maa4zoek3/game.py) chooses opponent calls. Each accepted call changes who draws next, so the font recalculates the remaining draws before considering another call. One set per opponent bounds this at three recalculations.

[styles.py](maa4zoek3/styles.py) adds the named styles after the game is compiled. The `MODE` axis changes line metrics through MVAR. Wide substitutes the compact artwork and moves its anchors. The styles share the same commands and game state.

## Licensing

The original code is available under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE). Font files and derived artwork have [separate credits and licenses](README.en.md#artwork-and-credits). Include the source and permission terms for any new artwork.

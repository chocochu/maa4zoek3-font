# Contributing to 麻雀體

[廣東話](CONTRIBUTING.md)

Run the [playground](README.en.md#playground) with `bun dev`, or install [maa4zoek3.ttf](fonts/maa4zoek3.ttf) and open [Styles.rtf](examples/Styles.rtf).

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
- `bun run test` runs the font tests and both models. Use `bun run test:fonts` or `bun run test:models` for one suite.

The first font build fetches two upstream fonts at pinned commits and verifies their SHA-256 digests. Subsequent builds reuse `.cache/`. Run `bun run build:fonts` to rebuild the TTF, WOFF2, [tile vocabulary](web/src/tiles.ts) and independent wall and table fonts. The tests use the wall font to cross-check tile inventory. CI rebuilds the fonts and checks for stale outputs.

### Landing page

Keep the [embeddable stylesheet](fonts/maa4zoek3.css) beside the WOFF2. The site uses this CSS for all three style previews.

The browser mounts the [Preact app](web/src/App.tsx) in a small [HTML shell](web/index.html). Edit the [playground](web/src/Playground.tsx), [guide navigation](web/src/Guides.tsx) or [styles](web/src/style.css) there. Paraglide JS compiles [Cantonese](web/messages/zh-HK.json) and [English](web/messages/en.json) messages. The default locale is `zh-HK`. Keep both catalogs in sync. Only rich paragraphs accept trusted inline HTML. The reference comes from the [Cantonese guides](docs/) and [English translations](docs/en/). Keep the same section anchors so links work in both languages.

Run `bun dev` from the repository root. Vite loads [the entry point](web/src/main.tsx) and updates components and styles as you edit. The [font compiler](maa4zoek3/tiles.py) generates the typed tile vocabulary and a classic script for the offline examples.

Run `bun run build:web` to build the site and `bun run preview` to serve it locally. Copy the contents of `web/dist/` to a static host. Git ignores this generated folder.

CI builds both languages and checks message keys and placeholders. Both TLA-Py models run as separate jobs.

### Build the release ZIPs

After rebuilding and testing, run `bun run release` in a Git checkout. It packages the working copies of tracked files into desktop, source and web ZIPs under `dist/`. It stops on untracked files. Review the source list and keep personal records outside Git.

### Check turns and claims

After rebuilding the font, run either optional model from the project root. Both use [TLA-Py’s Python engine](https://tla-py.com/llms.txt) to shape the actual font with HarfBuzz.

```sh
bun run test:turns
bun run test:claims
```

The [turn model](tests/model_turns.py) deals a separate 136-tile wall and compares all four hands, rivers, exposed sets, remaining wall and turn after each command. A rejected win must leave the discard in its original river. Sorting, making a move and undoing it must restore the previous position with only the loose tiles reordered. Eleven deals branch through two East discards using selected tiles and the first available chow. Fourteen more follow selected paths through exhaustion or wins, including every opponent pairing and two chances to interrupt a later win. These cases use the default rules. The regular tests cover [competing wins at different minimums](docs/en/playing.md#competing-claims) and settlement after exposed sets, self-draws, discard wins and draws.

The [claim model](tests/model_claims.py) explores up to four commands after a fixed first discard on each of three deals, with minimums from 0 to 3番. It checks the prompts, all 136 tiles, claims, win and settlement, and compares undo with retyping the shorter line. A rejected call must leave East’s hand unchanged, even when the tiles form a winning hand below the minimum. A draw or meld ends the decision unless undone. A pass covers all calls on that discard. The result applies only to these windows and the actions in the model.

## Making a change

- For an input or rules change, include a short example of the typed text and expected result. Add a regression case under [tests](tests/).
- For a layout change, check the style comparison in the playground in both languages. Open the Wide and Board examples and check the hand before selecting any text. Try a long record, a claim and a scored hand in the playground.
- Keep personal games outside [examples](examples/). Use `bun run shuffle` to create a fresh pack in the current directory. It leaves existing files alone.

## Inside the font

[tiles.py](maa4zoek3/tiles.py) draws the faces, rotated claims and seals. [calls.py](maa4zoek3/calls.py) compiles the tile requirements and moves. Each declared set locks three logical slots. A kong displays four tiles and consumes four physical copies. The solver in [hand.py](maa4zoek3/hand.py) counts only the remaining loose tiles when testing for sets and a pair. A second pass checks for an all-runs interpretation. Suit, honour and terminal tests include the locked tiles.

The font replays up to 24 discards. Each pass removes the rightmost matching loose tile. Before replay, the font counts physical copies acquired in the deal, draws and claims. References to held tiles do not count twice. The editor also checks each prefix to explain mistakes. Keep each record in one shaping run.

OpenType substitutions start a total at 0 for a bare hand or discard or 1 for a self-draw, then update that glyph for each matching seal. Fixed hands override the sum. The default line displays all sets, matching seals and the total. The editor renders the same text with different OpenType stylistic sets. `ss01` positions a long rack on two rows, `ss02` keeps just the outcome seal alongside the tiles for width checks, `ss03` isolates declared sets, `ss04` shows loose tiles and the outcome, `ss05` shows patterns with the total, and `ss06` shows only the total.

The playground uses `ss07` for the game pieces and `ss08` for the separate table background drawn from 枱. Use `ss09` for free-form tiles and `ss10` to isolate the hand warnings.

[rules.py](maa4zoek3/rules.py) defines the typed settings. [qualify.py](maa4zoek3/qualify.py) checks the 1–3番 threshold on temporary hands for opponents, offers and passes. Keep its predicates aligned with the final scorer when changing pattern values.

[compiler.py](maa4zoek3/compiler.py) combines hand scoring and play. [runtime.py](maa4zoek3/runtime.py) emits OpenType rules to deal and replay every record. [game.py](maa4zoek3/game.py) chooses opponent calls. Each accepted call changes who draws next, so the font recalculates the remaining draws before considering another call. One set per opponent bounds this at three recalculations.

[styles.py](maa4zoek3/styles.py) adds the named styles after the game is compiled. The `MODE` axis changes line metrics through MVAR. Wide substitutes the compact artwork and moves its anchors. The styles share the same commands and game state.

## Licensing

The original code is available under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE). Font files and derived artwork have [separate credits and licenses](README.en.md#artwork-and-credits). Include the source and permission terms for any new artwork.

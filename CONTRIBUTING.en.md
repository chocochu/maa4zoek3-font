# Contributing to 麻雀體

[廣東話](CONTRIBUTING.md)

A checkout works offline for playing. Open [index.html](index.html) directly, or install [maa4zoek3.ttf](fonts/maa4zoek3.ttf) and open [Styles.rtf](examples/Styles.rtf).

## Build and test

Use [uv](https://docs.astral.sh/uv/) with Python 3.11 or newer. The font tests also need HarfBuzz’s `hb-shape`, available from `brew install harfbuzz` on macOS or `apt install libharfbuzz-bin` on Ubuntu.

```sh
uv run --locked build.py
uv run --locked python -m tests
```

The first build fetches two upstream fonts at pinned commits and checks their SHA-256 digests. Subsequent builds reuse `.cache/`. The main build writes the installable TTF, its WOFF2 copy and [the specimen’s vocabulary](examples/tiles.js). Change the compiler and regenerate these files together.

Use `uv run --locked build.py --experiments` to rebuild the independent wall and table fonts too. The tests use the wall font to cross-check tile inventory. CI rebuilds everything, checks for stale outputs and runs the font tests.

For the optional browser checks, install Chromium once or set `CHROMIUM_PATH` to an existing executable.

```sh
uv run --locked --group browser playwright install chromium
uv run --locked --group browser python -m tests.test_typing
```

### Landing page

Keep the [embeddable stylesheet](fonts/maa4zoek3.css) beside the WOFF2. The site uses this CSS for all three style previews. Rebuild the page after edits so the browser tests can exercise the published [HTML snippets](docs/en/installation.md#web-font).

Edit [the template](web/home.html), [styles](web/style.css) or [Preact playground](web/playground.tsx). Paraglide JS compiles [Cantonese](web/messages/zh-HK.json) and [English](web/messages/en.json) messages. The default locale is `zh-HK`. Keep both catalogs in sync. The `home_` messages can contain trusted HTML. The reference comes from the [Cantonese guides](docs/) and [English translations](docs/en/). Keep the same section anchors so links work in both languages.

Build with Bun 1.5 and include the regenerated [index.html](index.html) when changing the template, messages, TypeScript, guides, CSS, web font or tile vocabulary. The build versions asset URLs by content so browsers pick up new font features. Run `bun run i18n` after installing or editing messages to generate the types for Bun’s built-in checker and linter. The page build also runs this step. Opening the built page needs no server.

```sh
bun install --frozen-lockfile
bun run i18n
bun fmt
bun check
bun lint
bun run build
```

Use `bun fmt --check` to check formatting without writing changes. Run the browser checks above against the rebuilt page.

### Check turns and claims

After rebuilding the font, run either optional model from the project root. Both use [TLA-Py’s Python engine](https://tla-py.com/llms.txt) to shape the actual font with HarfBuzz.

```sh
PYTHONPATH=. uv run --locked --python 3.12 --with tla-python==0.8.0 tla-py tests/model_turns.py --engine python --crashes
PYTHONPATH=. uv run --locked --python 3.12 --with tla-python==0.8.0 tla-py tests/model_claims.py --engine python --crashes
```

The [turn model](tests/model_turns.py) deals a separate 136-tile wall and compares all four hands, rivers, exposed sets, remaining wall and turn after each command. A rejected win must leave the discard in its original river. Sorting, making a move and undoing it must restore the previous position with only the loose tiles reordered. Six live deals branch through two East discards using selected tiles and the first available chow. Fourteen more follow selected paths through exhaustion or wins, including every opponent pairing and two chances to interrupt a later win. These cases use the default rules. The regular tests cover [competing wins at different minimums](docs/en/playing.md#competing-claims) and check the winner of each terminal win in the original game trees.

The [claim model](tests/model_claims.py) explores up to four commands after a fixed first discard on each of three deals, with minimums from 0 to 3番. It checks the prompts, all 136 tiles, claims, win and settlement, and compares undo with retyping the shorter line. A rejected call must leave East’s hand unchanged, even when the tiles form a winning hand below the minimum. A draw or meld ends the decision unless undone. A pass covers all calls on that discard. The result applies only to these windows and the actions in the model.

## Making a change

- For an input or rules change, include a short example of the typed text and expected result. Add a regression case under [tests](tests/).
- For a layout change, check the [style comparison](index.html#styles) in both languages. Open the Wide and Board examples and check the hand before selecting any text. Try a long record, a claim and a scored hand in the playground.
- Keep personal games outside [examples](examples/). Use `python3 tools/shuffle.py` to create a fresh pack in the current directory. It leaves existing files alone.

## Inside the font

[tiles.py](maa4zoek3/tiles.py) draws the faces, rotated claims and seals. [calls.py](maa4zoek3/calls.py) compiles the tile requirements and moves. Each declared set locks three logical slots. A kong displays four tiles and consumes four physical copies. The solver in [hand.py](maa4zoek3/hand.py) counts only the remaining loose tiles when testing for sets and a pair. A second pass checks for an all-runs interpretation. Suit, honour and terminal tests include the locked tiles.

The font replays up to 24 discards. Each pass removes the rightmost matching loose tile. Before replay, the font counts physical copies acquired in the deal, draws and claims. References to held tiles do not count twice. The editor also checks each prefix to explain mistakes. Keep each record in one shaping run.

OpenType substitutions start a total at 0 for a bare hand or discard or 1 for a self-draw, then update that glyph for each matching seal. Fixed hands override the sum. The default line displays all sets, matching seals and the total. The editor renders the same text with different OpenType stylistic sets. `ss01` positions a long rack on two rows, `ss02` keeps just the outcome seal alongside the tiles for width checks, `ss03` isolates declared sets, `ss04` shows loose tiles and the outcome, `ss05` shows patterns with the total, and `ss06` shows only the total.

The playground uses `ss07` for the game pieces and `ss08` for the separate table background drawn from 枱. Use `ss09` for free-form tiles and `ss10` to isolate the hand warnings.

[rules.py](maa4zoek3/rules.py) defines the typed settings. [qualify.py](maa4zoek3/qualify.py) checks the 1–3番 threshold on temporary hands for opponents, offers and passes. Keep its predicates aligned with the final scorer when changing pattern values.

[compiler.py](maa4zoek3/compiler.py) joins these rules to the two game engines. [game.py](maa4zoek3/game.py) explores the nine original deals during compilation. For other seeds and games with a minimum, [runtime.py](maa4zoek3/runtime.py) emits the rules that deal and replay a hand as the text is shaped.

[styles.py](maa4zoek3/styles.py) adds the named styles after the game is compiled. The `MODE` axis changes line metrics through MVAR. Wide substitutes the compact artwork and moves its anchors. The styles share the same commands and game state.

## Licensing

The original code is available under [MIT](LICENSE-MIT) or [Apache-2.0](LICENSE-APACHE). Font files and derived artwork have [separate credits and licenses](README.en.md#artwork-and-credits). Include the source and permission terms for any new artwork.

# How the font plays a hand

[廣東話](../compiler.md)

Try `開枱033摸打一萬` in Board. The source stays unchanged. On each edit the shaper runs the font’s substitution rules again, starting from the seed. No persistent game state lives in the editor. Keep the record in one shaping run.

## Reading a trace

[Emitter](../../maa4zoek3/runtime/emitter.py) registers invisible state glyphs as GDEF marks. Each lookup can select a subset with `UseMarkFilteringSet`. A rule reading a discard and a claim can therefore skip unrelated draw counters between them. A name beginning with `@` denotes a class of glyphs.

| Glyph | Meaning |
| --- | --- |
| `digit0_0`, `digit1_3`, `digit2_3` | Seed 033, retaining the leading zero |
| `Ldodraw`, `Ldoplay0` | Draw, then discard 一萬. Tiles run from 0 to 33 in 萬、筒、索、番 order. |
| `wallSlot52`, `progress1` | The first position after the deal, and one draw spent |
| `held0_0`, `thrown1_22` | East holds 一萬, South discarded 五索. Seats 0–3 run East to North. |
| `liveRack`, `history0` | Boundary for East’s replay and a stored 一萬 |
| `invalid`, `faan3` | Rejected command indicator and a three-faan total |

## Lookup order

1. [compiler.py](../../maa4zoek3/compiler.py) recognises settings, tickets and openings. It resolves aliases and undo before [commands.py](../../maa4zoek3/runtime/commands.py) checks turn order.
2. [wall.py](../../maa4zoek3/runtime/wall.py) deals 52 tiles and reserves front and rear draws. [turns.py](../../maa4zoek3/runtime/turns.py) projects provisional discards. [game.py](../../maa4zoek3/game.py) recalculates later draws after each opponent call.
3. [wins.py](../../maa4zoek3/runtime/wins.py) checks competing winners before the source discard disappears. [claims.py](../../maa4zoek3/runtime/claims.py) matches the seat, tile and preceding passes. [history.py](../../maa4zoek3/runtime/history.py) packs East’s instructions for the shared hand interpreter.
4. [hand.py](../../maa4zoek3/hand.py) checks passed offers before each move. After replay, failed claims return their tile and failed kongs return their supplement. The remaining offers determine which prompts appear.
5. [board.py](../../maa4zoek3/runtime/board.py) positions the hands and rivers. [settlement.py](../../maa4zoek3/runtime/settlement.py) prepares the winner’s tiles for the same scorer used by standalone hands. Only after scoring can the font select a receipt.

The order of Python function calls alone can be misleading. In `program()`, follow `before`, `before_move`, `after_moves` and `after_score` to see where the generated lookups run. After moving a pass, rebuild and compare the output files, then run the [font and model checks](../../CONTRIBUTING.en.md).

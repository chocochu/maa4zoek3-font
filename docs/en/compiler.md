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
2. [wall.py](../../maa4zoek3/runtime/wall.py) deals 52 tiles and reserves draws. [turns.py](../../maa4zoek3/runtime/turns.py) projects the discards. [game.py](../../maa4zoek3/game.py) recalculates later draws after each opponent call.
3. [claims.py](../../maa4zoek3/runtime/claims.py) checks East’s claim against the actual discard, the loose tiles held at that point and any offers already passed. If the claim fails, the font restores skipped draws and the original prompts, then shows 錯. For example, adding `南碰` to `開枱000482摸打北` leaves 81 tiles in the wall.
4. [wins.py](../../maa4zoek3/runtime/wins.py) resolves competing wins before the discard leaves the river. [history.py](../../maa4zoek3/runtime/history.py) packs East’s instructions for [hand.py](../../maa4zoek3/hand.py) to replay. If a move fails during replay, the font returns any provisional discard or replacement draw.
5. [board.py](../../maa4zoek3/runtime/board.py) positions the hands and rivers. [settlement.py](../../maa4zoek3/runtime/settlement.py) prepares the winner’s tiles for the same scorer used by standalone hands. Only after scoring can the font select a receipt.

The order of Python function calls alone can be misleading. In `program()`, follow `before`, `after_moves` and `after_score` to see where the generated lookups run. After moving a pass, rebuild and compare the output files, then run the [font and model checks](../../CONTRIBUTING.en.md).

# How the font plays a hand

[廣東話](../compiler.md)

Try `開枱[205854]摸打一萬` in Board. The source stays unchanged. On each edit the shaper runs the font’s substitution rules again, starting from the seed. No persistent game state lives in the editor. Keep the record in one shaping run.

The [seed lookups](../../maa4zoek3/runtime/seeds.py) scan backwards from `]` and expand each printable ASCII character into six digits. Each column combines its digits from left to right. The six results select the wall permutations. The same seed always produces the same wall, and different seeds can occasionally share one.

## Reading a trace

[Emitter](../../maa4zoek3/runtime/emitter.py) registers invisible state glyphs as GDEF marks. Each lookup can select a subset with `UseMarkFilteringSet`. A rule reading a discard and a claim can therefore skip unrelated draw counters between them. A name beginning with `@` denotes a class of glyphs.

| Glyph | Meaning |
| --- | --- |
| `digit0_6`, `digit1_4`, `digit2_6` | First three digits of the internal shuffle key `646070` for seed `205854` |
| `keyTile25` | 八索. `GameTiles` reads `八條`, `8索`, `8s` and `8b` as the same tile using the [shared vocabulary](../../maa4zoek3/vocabulary.py). `Read` combines it with the preceding verb. |
| `Ldodraw`, `Ldoplay0` | Draw, then discard 一萬. Tiles run from 0 to 33 in 萬、筒、索、番 order. |
| `wallSlot52`, `progress1` | The first position after the deal, and one draw spent |
| `held0_0`, `thrown1_22` | East holds 一萬, South discarded 五索. Seats 0–3 run East to North. |
| `liveRack`, `history0` | Boundary for East’s replay and a stored 一萬 |
| `invalid`, `faan3` | Rejected command indicator and a three-faan total |

## Lookup order

1. [compiler.py](../../maa4zoek3/compiler.py) reads rule prefixes and the bracketed seed. It resolves aliases and undo before [commands.py](../../maa4zoek3/runtime/commands.py) checks turn order.
2. [wall.py](../../maa4zoek3/runtime/wall.py) deals 52 tiles and reserves draws. [turns.py](../../maa4zoek3/runtime/turns.py) projects the discards. [game.py](../../maa4zoek3/game.py) recalculates later draws after each opponent call.
3. [claims.py](../../maa4zoek3/runtime/claims.py) checks East’s claim against the actual discard, the loose tiles held at that point and any offers already passed. If the claim fails, the font restores skipped draws and the original prompts, then shows 錯. For example, adding `南碰` to `開枱[0093660]摸打北` leaves 81 tiles in the wall.
4. [wins.py](../../maa4zoek3/runtime/wins.py) resolves competing wins before the discard leaves the river. [history.py](../../maa4zoek3/runtime/history.py) packs East’s instructions for [hand.py](../../maa4zoek3/hand.py) to replay. If a move fails during replay, the font returns any provisional discard or replacement draw.
5. [board.py](../../maa4zoek3/runtime/board.py) positions the hands and rivers. [settlement.py](../../maa4zoek3/runtime/settlement.py) prepares the winner’s tiles for the same scorer used by standalone hands. Only after scoring can the font select a receipt.

The order of Python function calls alone can be misleading. In `program()`, follow `before`, `after_moves` and `after_score` to see where the generated lookups run. After moving a pass, rebuild and compare the output files, then run the [font and model checks](../../CONTRIBUTING.en.md).

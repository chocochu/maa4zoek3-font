"""Run all font checks with bun run test:fonts."""

from . import test_game, test_mode, test_table, test_wall

test_game.check()
test_mode.verify()
test_wall.check()
test_table.check()

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from generate_mod_data import CMD_COLOR, parse_pages


class ParsePagesColorTests(unittest.TestCase):
    def test_carries_nondefault_color_across_page_break(self) -> None:
        pages = parse_pages("{C5}甲{BOX_BREAK2}乙{C0}丙", set())

        self.assertEqual(pages[0], [CMD_COLOR, 5, ord("甲")])
        self.assertEqual(
            pages[1],
            [CMD_COLOR, 5, ord("乙"), CMD_COLOR, 0, ord("丙")],
        )

    def test_does_not_emit_redundant_default_color(self) -> None:
        self.assertEqual(parse_pages("甲{BOX_BREAK}乙", set()), [[ord("甲")], [ord("乙")]])


if __name__ == "__main__":
    unittest.main()

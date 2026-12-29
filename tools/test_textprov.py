"""Exercise the story checker on in-memory edits, leaving the game files alone."""
import unittest
from pathlib import Path
from unittest.mock import patch

import textprov


class IslandStories(unittest.TestCase):
    def check(self, book="west", edit=None):
        target = Path("karna/src/island_life") / f"{book}.txt"
        read = textprov.read

        def edited(path):
            original = read(path)
            if edit is None or Path(path) != target:
                return original
            rows = original.splitlines()
            edit(rows)
            return "\n".join(rows) + "\n"

        with patch.object(textprov, "read", edited), patch.object(textprov, "errors", []):
            count = textprov.check_stories()
            return count, "\n".join(textprov.errors)

    def test_atlas_after_test_module_uses_the_checked_stories(self):
        read = textprov.read

        def edited(path):
            source = read(path)
            if str(path) == "klient/src/lib.rs":
                return "#[cfg(test)]\nmod sample;\n" + source.replace("story.name", '"Tillbaka"')
            return source

        with patch.object(textprov, "read", edited), patch.object(textprov, "errors", []):
            textprov.check_names()
            self.assertTrue(any("checked island story name" in e for e in textprov.errors))
            self.assertTrue(any("Atlas may contain untranslated text" in e for e in textprov.errors))

    def test_all_books_in_compiled_order(self):
        self.assertEqual(self.check(), (178, ""))
        for book in ("inner", "north", "east", "south", "west"):
            with self.subTest(book=book):
                def corrupt(rows):
                    rows[0] += "|extra"

                _, errors = self.check(book, corrupt)
                self.assertIn(f"{book}.txt:1", errors)
                self.assertIn("seven fields", errors)

    def test_every_visible_field_including_the_last_row(self):
        for column, key in [(1, "name"), (2, "worker"), (3, "work"), (6, "line")]:
            with self.subTest(field=key):
                def corrupt(rows):
                    fields = rows[-1].split("|")
                    fields[column] = "Tillbaka"
                    rows[-1] = "|".join(fields)

                _, errors = self.check(edit=corrupt)
                self.assertIn(f"(island 177) {key} may contain untranslated text", errors)

    def test_missing_story_and_repeated_story(self):
        count, errors = self.check(edit=lambda rows: rows.pop())
        self.assertEqual(count, 177)
        self.assertIn("Expected 178 island stories", errors)

        def duplicate(rows):
            rows[-1] = rows[0]

        _, errors = self.check(edit=duplicate)
        self.assertIn("out-of-order ID", errors)
        for field in ("name", "worker", "line"):
            self.assertIn(f"repeats the {field}", errors)

    def test_blank_trade_short_line_unknown_scene_and_colour(self):
        def corrupt(rows):
            fields = rows[-1].split("|")
            fields[3:] = [" ", "MissingScene", "ABCDEX", "Too short."]
            rows[-1] = "|".join(fields)

        _, errors = self.check(edit=corrupt)
        for message in ("non-empty English string", "45–165 characters", "unknown scene", "RGB colour"):
            self.assertIn(message, errors)


if __name__ == "__main__":
    unittest.main()

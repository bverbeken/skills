import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
import things


class FakeThings:
    def __init__(self):
        self.projects = [
            {"id": "P1", "name": "Home", "area": "Private"},
            {"id": "P2", "name": "Setup", "area": "AI"},
            {"id": "P3", "name": "Setup", "area": "Work"},
            {"id": "P4", "name": "Daily Review", "area": "", "repeats": True},
            {"id": "P5", "name": "Daily Review", "area": ""},
        ]
        self.todos = {"P1": [{"id": "T1", "name": "Renew passport"}], "P2": [{"id": "R1", "name": "Daily Review", "repeats": True}], "P3": [],
                      "P4": [], "P5": [{"id": "S1", "name": "email", "notes": "Archive what needs nothing.\nThen reply."},
                                       {"id": "S2", "name": "Bakker?", "notes": ""}],
                      "inbox": [], "today": [], "upcoming": [], "someday": []}
        self.links = []
        self.accepts_links = True

    def ask(self, operation, **question):
        if operation == "projects":
            return self.projects
        if operation == "tags":
            return ["Waiting For"]
        if operation == "todos":
            todos = self.todos[question.get("project") or question["list"]]
            return [todo if question.get("notes") else {k: v for k, v in todo.items() if k != "notes"} for todo in todos]
        if operation == "complete":
            return {"T1": {"name": "Renew passport", "status": "completed"},
                    "R1": {"name": "Daily Review", "repeats": True}}.get(question["id"], {"error": "No to-do"})

    def open(self, link):
        fields = {k: v[0] for k, v in parse_qs(urlsplit(link).query).items()}
        self.links.append(fields)
        if self.accepts_links:
            place = fields.get("list-id") or {"today": "today", "someday": "someday"}.get(
                fields.get("when"), "upcoming" if "when" in fields else "inbox")
            self.todos[place].append({"id": f"NEW{len(self.links)}", "name": fields["title"]})


class ThingsTest(unittest.TestCase):
    def setUp(self):
        self.things = FakeThings()
        for target, replacement in (("ask_things", self.things.ask), ("open_link", self.things.open),
                                    ("SECONDS_BETWEEN_CHECKS", 0)):
            patcher = patch.object(things, target, replacement)
            patcher.start()
            self.addCleanup(patcher.stop)

    def run_things(self, *argv):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            things.main(argv)
        return output.getvalue()

    def assert_fails(self, message, *argv):
        with self.assertRaises(SystemExit) as failure:
            self.run_things(*argv)
        self.assertIn(message, str(failure.exception))

    def test_lists_the_projects_of_one_area(self):
        self.assertEqual(self.run_things("projects", "--area", "private"), "P1\tPrivate\tHome\n")

    def test_lists_the_todos_of_several_projects(self):
        self.assertEqual(self.run_things("todos", "home", "P2"), "# Home\nT1\tRenew passport\n# Setup\n")

    def test_a_repeating_template_is_not_listed(self):
        self.assertEqual(self.run_things("todos", "P2"), "# Setup\n")

    def test_a_repeating_project_template_is_not_listed(self):
        self.assertNotIn("P4", self.run_things("projects"))

    def test_a_project_name_finds_todays_copy_and_not_its_template(self):
        self.assertEqual(self.run_things("todos", "Daily Review"), "# Daily Review\nS1\temail\nS2\tBakker?\n")

    def test_lists_todos_with_their_notes(self):
        self.assertEqual(self.run_things("todos", "Daily Review", "--notes"),
                         "# Daily Review\nS1\temail\n\tArchive what needs nothing.\n\tThen reply.\nS2\tBakker?\n")

    def test_a_repeating_template_is_not_checked_off(self):
        self.assert_fails('"Daily Review" repeats. Check off its copy for today instead.', "done", "R1")

    def test_adds_to_a_project_under_a_heading(self):
        self.assertEqual(self.run_things("add", "Paint", "--project", "Home", "--heading", "Later"),
                         "added\tNEW1\tHome\tPaint\n")
        self.assertEqual(self.things.links, [{"title": "Paint", "list-id": "P1", "heading": "Later"}])

    def test_without_a_project_it_lands_in_the_inbox(self):
        self.assertIn("\tinbox\t", self.run_things("add", "Paint"))

    def test_with_a_future_date_it_lands_in_upcoming(self):
        self.assertIn("\tupcoming\t", self.run_things("add", "Paint", "--when", "2999-01-01"))

    def test_special_characters_survive_the_link(self):
        self.run_things("add", "Café & co + 50% #1?", "--notes", "line 1\nline 2 = ok")
        self.assertEqual(self.things.links, [{"title": "Café & co + 50% #1?", "notes": "line 1\nline 2 = ok"}])

    def test_a_space_is_not_sent_as_a_plus(self):
        self.assertEqual(things.add_link("two words"), "things:///add?title=two%20words")

    def test_an_existing_todo_with_the_same_title_does_not_count_as_added(self):
        self.things.accepts_links = False
        self.assert_fails("did not show up", "add", "Renew passport", "--project", "Home")

    def test_an_unknown_project_adds_nothing(self):
        self.assert_fails('No open project "Garden"', "add", "Paint", "--project", "Garden")
        self.assertEqual(self.things.links, [])

    def test_two_projects_with_the_same_name_need_an_id(self):
        self.assert_fails("P2 (area AI), P3 (area Work)", "add", "Paint", "--project", "Setup")
        self.assertIn("NEW1", self.run_things("add", "Paint", "--project", "P3"))

    def test_an_unknown_tag_adds_nothing(self):
        self.assert_fails("No tag Nope", "add", "Paint", "--tag", "Waiting For", "--tag", "Nope")
        self.assertEqual(self.things.links, [])

    def test_a_heading_needs_a_project(self):
        self.assert_fails("A heading needs a project", "add", "Paint", "--heading", "Later")

    def test_checks_off_a_todo(self):
        self.assertEqual(self.run_things("done", "T1"), "done\tT1\tRenew passport\n")
        self.assert_fails("No to-do", "done", "T9")


if __name__ == "__main__":
    unittest.main()

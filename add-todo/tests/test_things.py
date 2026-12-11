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
        self.moves = []
        self.changes = []
        self.tagged = {"Waiting For": [{"id": "W2", "name": "Answer from Kris", "created": "2026-12-01", "project": "Home"},
                                       {"id": "W1", "name": "Delivery desk", "created": "2026-11-20", "project": ""}]}
        self.activity = [{"id": "P1", "open": 1, "changed": "2026-12-10"}, {"id": "P2", "open": 0, "changed": "2026-12-10"},
                         {"id": "P3", "open": 2, "changed": "2026-11-01"}, {"id": "P4", "open": 0, "changed": "2020-01-01"},
                         {"id": "P5", "open": 2, "changed": "2026-12-11"}]

    def ask(self, operation, **question):
        if operation == "projects":
            return self.projects
        if operation == "tags":
            return ["Waiting For"]
        if operation == "todos":
            todos = self.todos[question.get("project") or question["list"]]
            return [todo if question.get("notes") else {k: v for k, v in todo.items() if k != "notes"} for todo in todos]
        if operation == "tagged":
            return self.tagged.get(question["tag"], [])
        if operation == "activity":
            return self.activity
        if operation in ("set-project", "schedule", "cancel", "set-deadline"):
            if question["id"] == "T9":
                return {"error": "No to-do with id T9"}
            self.changes.append((operation, question))
            return {"name": "Renew passport"}
        if operation == "set-notes":
            if question["id"] != "S2":
                return {"error": "No to-do"}
            return {"name": "Bakker?", "notes": question["notes"]}
        if operation == "complete-project":
            open_todos = len(self.todos[question["id"]])
            if open_todos:
                return {"name": "Daily Review", "open": open_todos}
            return {"name": "Daily Review", "status": "completed"}
        if operation == "complete":
            return {"T1": {"name": "Renew passport", "status": "completed"},
                    "R1": {"name": "Daily Review", "repeats": True}}.get(question["id"], {"error": "No to-do"})

    def move(self, list_name, ids):
        self.moves.append((list_name, list(ids)))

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
        for target, replacement in (("ask_things", self.things.ask), ("open_link", self.things.open), ("move_to_list", self.things.move),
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

    def test_sets_the_notes_of_a_todo(self):
        self.assertEqual(self.run_things("notes", "S2", "Vraag of ik naar de bakker moet."), "notes\tS2\tBakker?\n")

    def test_notes_for_an_unknown_todo_fail(self):
        self.assert_fails("No to-do", "notes", "T9", "text")

    def test_lists_tagged_todos_oldest_first(self):
        self.assertEqual(self.run_things("tagged", "Waiting For"),
                         "W1\t2026-11-20\t\tDelivery desk\nW2\t2026-12-01\tHome\tAnswer from Kris\n")

    def test_stuck_projects_have_no_open_todo_or_no_change_for_days(self):
        with patch.object(things, "today", lambda: things.date(2026, 12, 11)):
            self.assertEqual(self.run_things("stuck", "--days", "14"),
                             "P2\tAI\tSetup\tno open to-do\nP3\tWork\tSetup\tno change since 2026-11-01\n")

    def test_move_to_a_project_then_schedule(self):
        with patch.object(things, "today", lambda: things.date(2026, 12, 11)):
            output = self.run_things("move", "T1", "--project", "P2", "--when", "today")
        self.assertEqual(output, "moved\tT1\tRenew passport\n")
        self.assertEqual(self.things.changes, [("set-project", {"id": "T1", "project": "P2"}),
                                               ("schedule", {"id": "T1", "date": "2026-12-11"})])

    def test_move_to_anytime_or_someday_uses_the_list(self):
        self.run_things("move", "T1", "--when", "someday")
        self.assertEqual(self.things.moves, [("Someday", ["T1"])])

    def test_move_sets_a_deadline(self):
        self.assertEqual(self.run_things("move", "T1", "--deadline", "2027-01-14"), "moved\tT1\tRenew passport\n")
        self.assertEqual(self.things.changes, [("set-deadline", {"id": "T1", "date": "2027-01-14"})])

    def test_move_needs_a_project_a_when_or_a_deadline(self):
        self.assert_fails("Give --project, --when or --deadline", "move", "T1")

    def test_cancels_a_todo(self):
        self.assertEqual(self.run_things("cancel", "T1"), "canceled\tT1\tRenew passport\n")
        self.assert_fails("No to-do with id T9", "cancel", "T9")

    def test_order_puts_todos_on_top_of_today_in_that_order(self):
        self.assertEqual(self.run_things("order", "T1", "T2", "T3"), "ordered\t3\n")
        self.assertEqual(self.things.moves, [("Anytime", ["T1", "T2", "T3"]), ("Today", ["T3", "T2", "T1"])])

    def test_order_refuses_a_project(self):
        self.assert_fails("P5 is a project", "order", "T1", "P5")
        self.assertEqual(self.things.moves, [])

    def test_checks_off_a_project_without_open_todos(self):
        self.things.todos["P5"] = []
        self.assertEqual(self.run_things("done", "Daily Review"), "done\tP5\tDaily Review\n")

    def test_a_project_with_open_todos_is_not_checked_off(self):
        self.assert_fails('"Daily Review" still has 2 open to-dos', "done", "P5")

    def test_checks_off_a_todo(self):
        self.assertEqual(self.run_things("done", "T1"), "done\tT1\tRenew passport\n")
        self.assert_fails("No to-do", "done", "T9")


if __name__ == "__main__":
    unittest.main()

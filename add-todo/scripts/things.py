#!/usr/bin/env python3
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import quote, urlencode

THINGS_JS = Path(__file__).with_name("things.js")
OSASCRIPT_TIMEOUT_SECONDS = 60
CHECKS_AFTER_ADDING = 10
SECONDS_BETWEEN_CHECKS = 0.5
LIST_FOR_WHEN = {
    None: "inbox",
    "today": "today",
    "evening": "today",
    "tomorrow": "upcoming",
    "someday": "someday",
}


class ThingsError(Exception):
    pass


def ask_things(operation, **question):
    try:
        result = subprocess.run(
            ["osascript", "-l", "JavaScript", str(THINGS_JS), operation, json.dumps(question)],
            capture_output=True, text=True, timeout=OSASCRIPT_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        raise ThingsError("Things did not answer in time. Do not try again before Things responds.")
    if result.returncode != 0:
        raise ThingsError(result.stderr.strip())
    return json.loads(result.stdout)


def open_link(link):
    subprocess.run(["open", "-g", link], check=True)


def find_project(wanted, projects):
    matches = [p for p in projects if p["id"] == wanted]
    matches = matches or [p for p in projects if p["name"].strip().lower() == wanted.strip().lower()]
    if not matches:
        raise ThingsError(f'No open project "{wanted}"')
    if len(matches) > 1:
        ids = ", ".join(f'{p["id"]} (area {p["area"] or "none"})' for p in matches)
        raise ThingsError(f'More than one project "{wanted}", use an id: {ids}')
    return matches[0]


def check_when(when):
    if when in LIST_FOR_WHEN or re.fullmatch(r"\d{4}-\d{2}-\d{2}", when):
        return when
    raise argparse.ArgumentTypeError("use today, evening, tomorrow, someday or YYYY-MM-DD")


def add_link(title, project_id=None, heading=None, when=None, notes=None, tags=None):
    fields = {"title": title, "list-id": project_id, "heading": heading,
              "when": when, "notes": notes, "tags": ",".join(tags or [])}
    return "things:///add?" + urlencode({k: v for k, v in fields.items() if v}, quote_via=quote)


def check_tags_exist(tags):
    missing = set(tags) - set(ask_things("tags")) if tags else set()
    if missing:
        raise ThingsError(f'No tag {", ".join(sorted(missing))} in Things. Nothing was added.')


def place_of(project, when):
    if project:
        return {"project": project["id"]}
    if when == time.strftime("%Y-%m-%d"):
        return {"list": "today"}
    return {"list": LIST_FOR_WHEN.get(when, "upcoming")}


def wait_for_new_todo(title, place, ids_before):
    for _ in range(CHECKS_AFTER_ADDING):
        time.sleep(SECONDS_BETWEEN_CHECKS)
        for todo in ask_things("todos", **place):
            if todo["id"] not in ids_before and todo["name"] == title:
                return todo
    raise ThingsError(f'Sent "{title}" to Things, but it did not show up. Look in Things before adding it again.')


def open_projects():
    return [project for project in ask_things("projects") if not project.get("repeats")]


def projects(args):
    for project in open_projects():
        if args.area is None or project["area"].lower() == args.area.lower():
            print(project["id"], project["area"], project["name"], sep="\t")


def open_todos(**place):
    return [todo for todo in ask_things("todos", **place) if not todo.get("repeats")]


def print_notes(notes):
    for line in notes.splitlines():
        print(f"\t{line}")


def todos(args):
    projects_now = open_projects()
    for project in [find_project(wanted, projects_now) for wanted in args.project]:
        print(f'# {project["name"]}')
        for todo in open_todos(project=project["id"], notes=args.notes):
            print(todo["id"], todo["name"], sep="\t")
            print_notes(todo.get("notes") or "")


def show_list(args):
    for todo in open_todos(list=args.command):
        print(todo["id"], todo["name"], sep="\t")


def add(args):
    title = args.title.strip()
    if not title or "\n" in title:
        raise ThingsError("A title is one line of text")
    if args.heading and not args.project:
        raise ThingsError("A heading needs a project")
    check_tags_exist(args.tag)
    project = find_project(args.project, open_projects()) if args.project else None
    place = place_of(project, args.when)
    ids_before = {todo["id"] for todo in ask_things("todos", **place)}
    open_link(add_link(title, project and project["id"], args.heading, args.when, args.notes, args.tag))
    todo = wait_for_new_todo(title, place, ids_before)
    print("added", todo["id"], project["name"] if project else place["list"], title, sep="\t")


def done(args):
    answer = ask_things("complete", id=args.id)
    if "error" in answer:
        raise ThingsError(answer["error"])
    if answer.get("repeats"):
        raise ThingsError(f'"{answer["name"]}" repeats. Check off its copy for today instead.')
    if answer["status"] != "completed":
        raise ThingsError(f'"{answer["name"]}" is still {answer["status"]}')
    print("done", args.id, answer["name"], sep="\t")


def parse(argv):
    parser = argparse.ArgumentParser(prog="things.py", description="Read and change Things3 without its database.")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("projects", help="open projects: id, area, name")
    command.add_argument("--area")
    command.set_defaults(run=projects)
    command = commands.add_parser("todos", help="open to-dos of one or more projects, in Things order: id, name")
    command.add_argument("project", nargs="+", help="name or id")
    command.add_argument("--notes", action="store_true", help="also print each to-do's notes, indented")
    command.set_defaults(run=todos)
    for name in ("today", "inbox"):
        commands.add_parser(name, help=f"open to-dos in {name}: id, name").set_defaults(run=show_list)
    command = commands.add_parser("add", help="add a to-do and check that it arrived")
    command.add_argument("title")
    command.add_argument("--project", help="name or id; without it: the Inbox, or the list of --when")
    command.add_argument("--heading", help="existing heading in the project")
    command.add_argument("--when", type=check_when, help="today, evening, tomorrow, someday or YYYY-MM-DD")
    command.add_argument("--notes")
    command.add_argument("--tag", action="append", help="existing tag, repeat for more")
    command.set_defaults(run=add)
    command = commands.add_parser("done", help="check off a to-do")
    command.add_argument("id")
    command.set_defaults(run=done)
    return parser.parse_args(argv)


def main(argv):
    args = parse(argv)
    try:
        args.run(args)
    except ThingsError as error:
        sys.exit(f"things: {error}")


if __name__ == "__main__":
    main(sys.argv[1:])

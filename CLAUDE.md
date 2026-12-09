When a change under `review/` or `development/` changes what a skill does, add a line to that folder's `CHANGELOG.md` in the same PR. Any commit of the PR can hold the line. Wording-only changes need no line.

Tests: `development/tests/run-tests.test.sh && python3 add-todo/tests/test_things.py`, limit 2 minutes.

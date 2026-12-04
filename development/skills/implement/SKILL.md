---
name: implement
description: "Implement a piece of work based on a spec or set of issues. Use when the user says \"implement <issue>\", or when another skill builds an issue or spec."
argument-hint: "<issue or spec> [review findings] [--afk]"
---

Implement the work described by the user in the spec or issues. Write the code and nothing else: the review and the PR are separate steps.

If the user passes an issue reference, fetch it from the issue tracker and state its title before starting. If the reference is ambiguous, ask.

When the arguments hold review findings, the build is done already: fix each finding in its own commit, in the existing worktree, and end as below.

UPPERCASE statuses, such as `TO_CLARIFY`, are Faber statuses. The issue tracker docs map each one to a status of the tracker.

## --afk

With `--afk`, nobody watches the build. Ask nothing: where a step says to ask, take your own recommendation and go on. Pass `--afk` on to `tdd`.

- When the issue still has an open question section, its answer never reached the decisions: **stop** without building.
- A change to a line in the issue's `## Decisions` section is always the user's, also when the build would only bend it, for example when a fact found during the build makes the decision impossible as written. **Stop** with a question that names the decision line, the fact you found, the question, and your own recommendation. This rule wins over the others below.
- A review finding about a case nobody decided, one that says the case is the user's choice, is always the user's: **stop** with the case as the question, and build nothing for it. This rule wins over the next one.
- A new open decision during the build: take your own recommendation, or **stop** when the decision is really the user's.

To **stop**: write the question in the issue's open question section, or leave the one that is there, as the issue tracker docs name it, and move the issue to `TO_CLARIFY`. When the docs map no `TO_CLARIFY`, the issue stays in its status: say that it needs a manual move. Then end, and say that the build stopped. When there is no issue, or the docs name no such section, print the question, leave the status alone, and end.

## Open decisions

Build from the issue's `## Decisions` section. When an open decision comes up during the build, stop and call the Skill tool with "prepare", the issue reference or spec, `--keep-status` and that decision. A review finding that says the spec or the design is wrong is a new open decision too, and so is a finding about a case nobody decided, and so is a build that would change or bend a line in `## Decisions`. Build on the answer, never on a guess.

## Worktree

Build the work in its own git worktree, so the user's checkout stays untouched.

1. Pick the repo the work belongs in. In a multi-repo workspace, take it from the issue (its labels, the code it names). If it could be more than one repo, ask. A workspace folder is a folder that is not a git repo and holds other repos. When the repo is missing from it, clone it there, from the GitHub owner that most of the other repos in that folder share. When no owner has a majority or the clone fails, ask, or with `--afk`, **stop** with the cause as the question. `<repo>` is the repo's main worktree: the first entry of `git worktree list --porcelain`, also when you run from a linked worktree.
2. Pick the branch: the issue's git branch name from the issue tracker, or a short kebab-case name for a spec without an issue.
3. Run `git fetch origin` and **remove merged work**, below, then create the worktree at `<repo>/../<repo>.worktrees/<branch>`:
   - New branch: `git worktree add --no-track -b <branch> <path> origin/<default branch>`. `--no-track` keeps the new branch from tracking the default branch.
   - Branch exists already: `git worktree add <path> <branch>`. If it is checked out in another worktree, use that worktree.
   - If the work depends on a branch that is not merged yet, ask which base to use.
4. Copy the ignored local setup files from the main checkout into the worktree, for example `.java-version` or `.env`. List them with `git -C <repo> ls-files --others --ignored --exclude-standard --directory`, and skip build output and dependency folders.
5. Install what the build needs in the worktree (for example `yarn install`), before the first test run.
6. When the branch existed already, **merge the default branch**, below.

The worktree is done when `git -C <path> status` shows the branch, clean apart from the uncommitted changes that step 6 put back. Run every later command from the worktree path. Leave the worktree in place at the end.

## Remove merged work

Remove the repo's local branches whose PR is merged, with the worktrees that have them checked out. Check each local branch other than the default branch and `<branch>`:

1. Run `gh pr view <local branch> --json state,headRefOid`. Go to the next branch unless `state` is `MERGED`.
2. Skip the branch when `git cat-file -e <headRefOid>^{commit}` fails: the commit isn't known locally.
3. Skip the branch when `git merge-base --is-ancestor <local branch> <headRefOid>` fails: the branch has commits the PR doesn't have.
4. Skip the branch when its worktree has uncommitted changes: `git -C <worktree> status --porcelain` shows anything.
5. Skip the branch when the main worktree has it checked out, or when its worktree holds the current folder (`git rev-parse --show-toplevel`). Those worktrees stay.
6. Otherwise run `git worktree remove <worktree>`, when it has one, then `git branch -D <local branch>`.

Say what you removed, and for each branch you skipped, say why. Example: `Removed dark-mode and its worktree. Skipped faster-search: its worktree has uncommitted changes. Skipped old-fix: this session runs in its worktree.`

## Setup failures

Before the first tdd cycle, run one existing test near the code the change touches, in the fresh worktree. When the repo has no tests, skip the check. When that test fails, the cause is the machine, not the change: for example a database version the migrations need, or a missing tool. Name the cause, then:

- Without `--afk`: ask the user to fix the machine, and wait. When they say it is fixed, **merge the default branch**, below, then run the failing test again, and go on in the same session once it passes.
- With `--afk`: **stop** with the cause as the question.

A test that fails later in the build for a reason outside the change gets the same treatment. So does an existing test that also hits its time limit on the base, as `Test runs` below says. For a time limit, the cause names the command, the limit and the last lines of output. The user fixes the machine, or fixes the cause on the default branch. The build keeps every test enabled, and leaves every tool and database on the machine as it is.

## Merge the default branch

A fix on the default branch reaches the branch only through a merge. Run `git fetch origin`. When `origin/<default branch>` has commits the branch doesn't have, note `git rev-parse HEAD` as the commit before the merge, and merge it: `git merge --no-ff --no-edit origin/<default branch>`, as one merge commit. A merge needs no force-push, and `draft-pr` never force-pushes. Merge the default branch also when the branch started from another branch that is not merged yet.

When `git status --porcelain` shows anything, also untracked files, stash it first, with a message you print and keep: `msg="implement <branch> $(date +%s)"; echo "$msg"; git stash push -u -m "$msg"`. All worktrees of a repo share one stash list, so it can hold entries of the user or of other builds. Pop only this entry, by its ref. Look the ref up by the entry's full message in the same command as the pop, as another worktree can shift it: `git stash pop "$(git stash list | grep -F "$msg" | cut -d: -f1)"`. Drop it the same way. Pop it after the merge commit. When the merge changed setup or dependency files, such as a lockfile, run steps 4 and 5 of `Worktree` again before the next test run.

On a conflict, in the merge or in the pop, resolve it yourself, run the tests as `Test runs` below says, and go on. A pop also fails when the merge added a file at the path of a stashed untracked file: treat that as a pop conflict. A pop with a conflict keeps the entry: once the conflict is resolved, drop it, as above. When you can't resolve a conflict, name the conflicting files and what each side changed:

- Without `--afk`: ask the user how to resolve it.
- With `--afk`: put the worktree back as it was before the merge, so a retry can merge again. On a merge conflict, run `git merge --abort`, then pop the stash entry, if there is one. On a pop conflict, undo the merge too: run `git reset --hard <the commit before the merge>`, then `git clean -fd`, then pop the entry. The entry took every untracked file and folder, so `git clean -fd` removes only what the failed pop brought back. On the commit before the merge, the entry applies without a conflict. Then **stop** with the conflict as the question.

## Build

Call the Skill tool with "bver:tdd" where possible, at pre-agreed seams.

Run typechecking regularly, single test files regularly, and the full test suite once at the end. Every test run, also the check before the first tdd cycle and the full suite, has a time limit: run it as `Test runs` below says.

Commit to the worktree's branch as you go, in small commits: one per green tdd cycle, and one for each other step (a prefactor, wiring, a fix for a review finding). Each commit holds one step, so the history reads as the order the work was built in.

## Test runs

Run every test run with `run-tests`, in this skill's folder: `run-tests <limit> <test command>`. Find the test command as before and pass it in. Examples: `run-tests 10m ./mvnw test`, `run-tests 30m yarn test`, `run-tests 10m bash -c 'cd api && pytest'`.

`run-tests` runs the command under `timeout -k 1m <limit>`, with all output in a log file. It prints the exit code and the path of the log, then:

- on success: the last 5 lines
- on a failure: the lines that match `fail`, `error`, `✕` or `✗`, with 5 lines of context and at most 50 matches, then the last 15 lines
- at the limit (exit 124 or 137): the last 40 lines

Read the log only when that output does not say enough.

`run-tests` uses `timeout`, else `gtimeout`. When both are missing, it stops and says to run `brew install coreutils`. That cause is outside the change, as below.

Every test run has a time limit. The default is 10 minutes. A repo can set its own limit next to its test command, in its `README.md`, `CLAUDE.md` or `AGENTS.md`, for example "Full suite: `./gradlew test`, limit 30 minutes."

- A limit of 8 minutes or less: run `run-tests` in the foreground, with the Bash tool's `timeout` set to the limit plus 2 minutes. The Bash tool waits at most 10 minutes in the foreground.
- A longer limit, also the default of 10 minutes: run `run-tests` in the background, with the Bash tool's `timeout` set to the limit plus 2 minutes. Without it, the Bash tool stops a background command after 10 minutes. It allows at most 2 hours.

Wait for the notice that the run ended or hit its limit. A poll loop with `sleep` and no end can hold a build for hours.

When a run hits its limit, find the tests that hang. The last lines of output often name the tests that were still running. When they name none, run only the tests this change added or changed, with the same limit. When that run ends in time, the hang is in an existing test.

- Only tests this change added or changed: count it as a failing test, with the reason "timed out", and make it pass in the tdd loop.
- An existing test, while the branch has no commits of its own and no uncommitted changes: the cause is outside the change.
- Any other existing test: run it once on the commit the branch started from, with the same limit. Run it in a detached worktree, with the ignored setup files and the installs of steps 4 and 5 of `Worktree`. When it passes there, the change made it hang: count it as a failing test, with the reason "timed out", and make it pass in the tdd loop. When it hangs or fails there too, the cause is outside the change.

When the cause is outside the change, stop the tdd loop. In a build, handle it as a setup failure. When `tdd` runs on its own, show the user the command, the limit and the last lines of output, and ask.

## Reread the diff

Before the full test suite runs at the end, read everything this build added, committed or not: start from `git diff $(git merge-base origin/<default branch> HEAD)` and the new files in `git status --porcelain`, and leave out the code of another branch this build started from. For every branch and error path the change adds, find the test that covers it. Write a test for each one that has none, as `tdd` says, at the seams this build already uses. Example: the change adds `if (response.status == 429)` and no test sends a 429, so write that test. Skip this step when the repo has no tests, as there is no suite to add to, and when the arguments hold review findings, as the build is done already.

## End

End with the worktree path, the branch, and the seams that `tdd` picked itself, if any. When another skill called this one, go back to it and continue its next step.

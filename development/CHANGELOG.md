# Changelog

Changes in what the development skills do, newest first. Wording-only changes are left out.

## 2026-12-14

- `draft-pr` finds the `review-description` check again, so the cold read of the PR title and body runs as written.

## 2026-12-02

- `codebase-design` is gone. `tdd` no longer calls it.

## 2026-11-18

- `draft-pr` takes no seams anymore, and a PR description has no `## Seams I chose` section.

## 2026-11-17

- `prepare` asks only the decisions that change what users see, what can be lost, names, where things live, scope, order of work or process. It decides the details itself and lists them, numbered, under `### Decided by prepare` in `## Decisions`, each with the option it did not pick. The user overrules one by its number.
- `prepare` first checks that the issue is still current.

## 2026-11-15

- `implement` runs every test run with its new `run-tests` script. It prints the exit code, the log path, and only the failures and the last lines. The full output stays in the log file.
- The `Test runs` rules move from `tdd` to `implement`. `tdd` points to them.
- `implement` spots a review finding about a case nobody decided by what it says: the case is the user's choice. `review` no longer gives such a finding the type `UNDECIDED CASE`.

## 2026-11-10

- The statuses are now called Faber statuses.
- `implement` rereads its own diff before the full test suite, and adds a test for every branch and error path that has none.
- `implement` stops on a review finding with the type `UNDECIDED CASE`, also with `--afk`.

## 2026-11-09

- `implement` clones a repo that is missing from the workspace folder, from the GitHub owner that most of the other repos in that folder share.

## 2026-11-05

- `prepare` summarizes the issue, what it delivers and what blocks it, before its first question.
- `foreman` is gone from this repo. It moved to its own repo, which is private. `prepare`, `implement`, `tdd`, `grilling`, `codebase-design` and `draft-pr` still work on their own, or from your own skill that calls them.

## 2026-11-03

- Your tracker docs say which issues are Foreman's, for example by a field, a label or an assignee. When they don't say, every issue is Foreman's. This replaces the mark for an issue you run yourself. `foreman --afk` without an issue skips an issue that isn't Foreman's. `/foreman <issue>` builds it, because you named it. `foreman status` marks it `▶` with "run it yourself" where it would wait on `foreman`. `prepare` moves it to `NEXT_UP` as usual.

## 2026-11-02

- `merge` is gone: you merge every PR on GitHub. `foreman` never merges. On a `READY_TO_MERGE` issue it has no step and says "merge PR #n on GitHub", and `foreman status` marks it `▶` with the same text. `foreman --afk` without an issue no longer picks a `READY_TO_MERGE` issue. The `Only Ben merges, with /merge or on GitHub.` line in the pull request doc and the `merge after` line in the tracker no longer do anything: `blocked by` is the only order between issues.
- `implement`: before it creates a worktree, it removes the local branches whose PR is merged, with their worktrees, and says what it removed. It skips a branch when its commit isn't in the merged PR, when the PR's commit isn't known locally, when its worktree has uncommitted changes, when the main checkout has it checked out, or when the session runs in its worktree, and says why.
- `foreman`, `prepare` and `ready-for-review`: the Foreman statuses get the names of seats.io, and there are 9 now: `USEFUL`, `BLOCKED`, `TO_CLARIFY`, `NEXT_UP`, `BUSY`, `READY_FOR_REVIEW`, `READY_TO_MERGE`, `MERGED` and `DONE`. `BACKLOG` became `USEFUL`, `READY` became `NEXT_UP`, `REVIEW` became `READY_FOR_REVIEW`, `APPROVED` became `READY_TO_MERGE`, and the old `DONE` became `MERGED`. The new `DONE` comes after the docs, changelog and release. `foreman` refuses when your tracker docs don't map all 9. A blocker counts as closed once it is `MERGED` or `DONE`. `foreman status` lists `MERGED` issues last and marks them `▶`: do the docs, changelog and release, then move it to `DONE`. `/foreman <issue>` on a `MERGED` issue does nothing and says the same. `merge` keeps the old names until it goes away.
- `foreman`: a `BUSY` issue assigned to a teammate has no step. `foreman status` shows that it waits on the teammate.

## 2026-10-31

- `merge --rebase-only` rebases the PR of an approved issue when it is behind its base or conflicts with it, runs the tests and pushes with `--force-with-lease`. It does the same checks as a merge, but merges nothing, waits for no CI, leaves the issue in its status and keeps the worktree. A PR that needs no rebase stays as it is. A conflict or failing tests stop it as they stop a merge. A job that can't run `gh pr merge` itself can use it, and merge the PR on its own.
- `implement` picks up a fix you make on the default branch. It merges `origin/<default branch>` into the branch, as one merge commit. It does this when it reuses a branch that already exists, and in the same session after you say "it is fixed". It merges only when the default branch has commits the branch doesn't have. It never rebases. Uncommitted changes go into `git stash` for the merge. It resolves conflicts itself. When it can't, it asks you. With `--afk`, it writes the conflict as an open question and moves the issue to `TO_CLARIFY`.
- `foreman` reads who reviews from the `Reviewer:` line in your tracker docs. With `Reviewer: me`, a `REVIEW` PR without a new thread ends `/foreman <issue>` and shows in `foreman status` with "review PR #n, and move it to `APPROVED` when ok". With `Reviewer: team`, or without the line, it still says "request a reviewer on PR #n, and move it to `APPROVED` once they approve".
- `foreman` never merges an issue whose repo's pull request doc has a line that reads exactly `Only Ben merges, with /merge or on GitHub.`. On such an `APPROVED` issue it has no step and says "merge it yourself with `/merge <issue>` or on GitHub". `foreman --afk` without an issue skips it, and `foreman status` marks it `▶` with the same text. `/merge` still merges it.
- `tdd` and `implement` run every test run with a time limit: 10 minutes, or the limit the repo sets next to its test command. A test the change wrote that times out counts as a failing test. An existing test that times out before the change has any commit or edit stops the build at once. When an existing test times out later in the build, it runs once more on the base, set up like the build. When it passes there, the change caused the hang, and it counts as a failing test. When it hangs or fails on the base too, it stops the build as a setup failure. Without `--afk`, `implement` asks you. With `--afk`, it writes the command, the limit and the last lines of output as an open question, and moves the issue to `TO_CLARIFY`. A missing `timeout` for a limit over 10 minutes stops the build the same way.

## 2026-10-30

- `foreman` and `prepare` leave an issue to you when your tracker docs mark it as one you run yourself, for example a live run or a change on two machines. `foreman` does not build it in any status, also not in `READY`, and `foreman --afk` does not pick it. `foreman status` marks it `▶` with "run it yourself". `prepare` settles its decisions but leaves its status alone.
- `merge` started in a linked worktree, such as the PR's own, works from the main worktree. `foreman --afk` can now call it from the PR's worktree, right after `ready-for-review` moves the issue to `APPROVED`.
- `foreman` without `--afk` moves a `BUSY` issue with a linked PR on. It first asks whether a build may still be running on the PR, and goes on only after a yes. A draft PR gets `ready-for-review`, which moves the issue to `REVIEW`. A PR out of draft moves the issue to `REVIEW` directly. With `--afk`, such an issue still has no step. `foreman status` marks it `▶`: if no build is running on the PR, run `/foreman <issue>`.

## 2026-10-29

- `implement` runs one existing test near the change before the first tdd cycle. When a test fails for a reason outside the change, such as a database version or a missing tool, it names the cause and waits for you to fix the machine. With `--afk`, it writes the cause as an open question and moves the issue to `TO_CLARIFY`. It never bases the branch on an older commit, skips a test, or changes the machine to make tests pass.
- `foreman` and `foreman status`: bot comments after a `🤖 ` reply don't count as the last comment of a thread. A thread where only a bot answered the build's reply is not new, so `foreman --afk` does not pick its PR again. A bot is an author whose GraphQL type is `Bot`, such as CodeRabbit, or a login that ends in `[bot]` or matches `copilot`.
- `draft-pr` runs the cold read as its own step, before it creates the PR. When the second cold reader still finds problems, it creates the draft PR anyway. Its report always has a cold read line, for example `Cold read: 2 findings fixed, 0 left`, and lists each finding that is left.

## 2026-10-28

- `draft-pr`: its screenshot reminder says the screenshot is optional, unless the repo's review settings hold `screenshots: required`.
- `foreman`: a new review thread is an unresolved thread whose first and last comments both do not start with `🤖 `, whoever wrote them. A thread you open on your own PR now counts as new, also when the build posts under your login. A thread where you answered a colleague last is not new: it waits on them. `foreman status` uses the same rule.
- `foreman` builds a `BUSY` issue that you moved there yourself, when no build has started for it: it is assigned to you, with no linked PR and no branch for it.
- `/foreman` without an issue shows `foreman status`. With `--afk`, it still picks the issue closest to done: `APPROVED`, `REVIEW` with a new thread, then `READY`.
- `merge` refuses a PR that someone else opened.
- `merge` uses a squash merge. When the repo allows no squash merge, it uses a rebase merge, and otherwise a merge commit.

## 2026-10-27

- `foreman`: the build runs `review` once. After `implement` fixes the blocking findings, the build goes on to `draft-pr` and `ready-for-review`. It no longer stops after a second NO GO.
- New: `foreman status` lists the issues in `TO_CLARIFY`, `READY`, `BUSY`, `REVIEW` and `APPROVED`, with what moves each one on. It marks the issues that wait on you and ends with your first action. It changes nothing.

## 2026-10-26

- `implement`: a build that would change or bend a line in the issue's `## Decisions` asks you through `prepare`. With `--afk`, it stops with an open question. The question names the line, the fact found, the question and a recommendation.
- `implement`: only builds. It no longer moves the issue to the in-progress status, asks through `prepare` before the build, reviews, or opens the PR: `foreman` does those steps. It fixes the review findings it gets, and `foreman` can call it.
- New: `foreman` does the next step for an issue, based on its status. It holds the order of the steps; the other skills each do one step. Without an issue, it picks the one closest to done. It refuses when the issue tracker docs don't map all 8 factory statuses.
- `merge`: refuses when the issue tracker docs map no `APPROVED`, also when an earlier run already merged the PR.
- `implement` and `merge`: when a stop can't move the issue because the docs map no `TO_CLARIFY`, they say the issue needs a manual move.
- `prepare`: leaves an issue in `BLOCKED`, or a closed issue such as a canceled one, in its status.
- `merge`: when the tests fail after the merge, the issue still moves to `DONE`, with the failing tests in its result. Before, it went back to the status for a stopped build.
- `implement`, `prepare` and `merge` name statuses with fixed UPPERCASE factory statuses, such as `BUSY`, which the issue tracker docs map to the tracker's own statuses. A stopped build moves the issue to `TO_CLARIFY`. A move to a status the docs don't map is skipped and reported at the end. `merge` refuses when the docs map no status to `APPROVED`.
- New: `merge` merges the PR of an approved issue with a rebase merge. When GitHub refuses, it rebases once onto the base branch; a conflict or a failure stops it with an open question. It tests the merged code, closes the issue with a result, and removes the worktree and the branch.
- `implement`: links the PR to the issue, as the issue tracker docs say.
- `draft-pr`: opens a new PR when the branch only has a closed or merged one.
- `draft-pr`: takes an optional list of seams that `tdd` picked itself, and writes them in a `## Seams I chose` section.
- `draft-pr`: goes back to the skill that called it, so `implement --afk` continues after the PR is open.
- `prepare` and `grilling`: you confirm the decisions once, when `prepare` shows the text it will write. `grilling` skips its closing question when the skill that called it asks for the confirmation itself.
- `draft-pr`: no longer runs its own quick review, which repeated the checks of `review`.
- `tdd`: a seam named in the issue's `## Decisions` counts as confirmed. It asks about other seams through `prepare`. With `--afk`, it picks them itself and `implement` lists them in the PR description.
- `implement --afk`: builds with nobody watching. It asks nothing and takes its own recommendation. It skips `prepare` and its own review: after the build it opens a draft PR and calls `ready-for-review --afk`. A decision that only the user can make goes in the issue's open question section, the issue moves to the status for a stopped build, and the build stops. When the issue still has an open question section from an earlier build, it does the same without building. When the tracker docs name no such section or status, it prints the question instead.
- `implement`: assigns the issue only when the issue tracker docs say issues have an assignee.
- New: `implement`, `tdd`, `prepare`, `grilling`, `codebase-design` and `draft-pr`.
- `draft-pr`: reads the project's own PR rules, from the doc that a `CLAUDE.md` or `AGENTS.md` in the repo or a folder above it names. It reads them after it checks the repo and before it pushes. They can change the description, not the git rules. It diffs against `origin/<base>`, so a local base that is behind adds no commits from others.

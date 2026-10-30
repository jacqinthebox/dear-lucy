---
name: dear-lucy-repo-sync
description: >-
  Safely update Git repositories and summarize incoming changes. Load when
  the user asks to pull, sync or update repositories in a folder, or asks
  what changed after an update. Preserve local work and current branches.
---

# Repository sync

Update the repositories the user selected. Explain the changes, not just
whether Git succeeded. Follow dear-lucy-core-principles for shared rules.

## Scope and approval

- Use the folder or repositories the user named. Otherwise use the current
  working directory.
- A request to update authorizes safe fast-forward pulls in that scope.
  Loading this skill alone does not authorize an update.
- Discover repositories before changing anything. Include hidden directories
  and working trees with a `.git` file. Do not follow directory symlinks or
  search outside the selected folder.
- Treat each working tree once. Do not enter Git metadata or automatically
  update submodules. Report excluded submodules if present.
- Show a brief plan with the repository count and branch/local-change issues.
  If the target folder or requested branch is unclear, ask first.

## Before each pull

Record the repository path, current branch, full HEAD commit and configured
upstream. Inspect tracked, staged and untracked changes.

```bash
git -C "$repo" status --porcelain=v1 --untracked-files=all
git -C "$repo" symbolic-ref --quiet --short HEAD
git -C "$repo" rev-parse --verify HEAD
git -C "$repo" rev-parse --abbrev-ref --symbolic-full-name '@{upstream}'
```

These are command templates. Set `repo` to a verified path and quote paths.
An empty status output means no local changes; a failed command does not.

Skip the repository and explain why if:

- It has local changes, including untracked files or changed submodules.
- HEAD is detached, the repository has no commits, or no upstream is configured.
- A merge, rebase, cherry-pick or revert is in progress.
- Repository instructions prohibit the operation.

Never assume `main` or `origin`. Use the current branch's configured upstream.
Never switch branches, create commits, push, stash, reset, clean, force-update,
change remotes or configure tracking as part of a sync. Ask separately if a
blocked repository needs any of those actions.

## Update and verify

For each eligible repository, pull its configured upstream:

```bash
git -C "$repo" pull --ff-only --no-rebase --no-autostash --no-recurse-submodules
```

Independent repositories can run in parallel. Process working trees sharing
Git metadata sequentially.

If Git reports divergence, authentication failure or another error, preserve
the error and mark that repository blocked. Do not retry with merge, rebase
or force options. Continue with other independent repositories.

After each attempt, record HEAD again. Check the branch, local changes and
ahead/behind counts against the upstream. Distinguish:

- **Updated:** HEAD advanced, with no unexpected local changes.
- **Already current:** no change and HEAD matches the fetched upstream.
- **Ahead locally:** local commits remain ahead; do not call it synchronized.
- **Blocked:** the update failed or the repository was skipped.

If HEAD changed despite an error, report both facts. Never hide a partial
update. A successful pull alone does not prove HEAD matches the upstream.

## Explain the incoming changes

For repositories whose HEAD advanced, use the saved full commit IDs:

```bash
git -C "$repo" --no-pager log --oneline "$before..$after"
git -C "$repo" --no-pager diff --stat "$before" "$after"
git -C "$repo" --no-pager diff --name-status "$before" "$after"
git -C "$repo" --no-pager diff "$before" "$after" -- "$path"
```

- Read the relevant diffs before describing behavior. Commit messages guide
  the review but are not proof that a change works.
- Group meaningful changes by repository. Prioritize behavior, infrastructure,
  permissions, dependencies, migrations and documentation decisions.
- Include file paths or commit IDs so the user can locate important changes.
- Identify breaking changes and required actions only when supported by the
  diff or associated documentation. State uncertainty explicitly.
- For large updates, inspect the overview and important diffs first. State
  which areas were reviewed and which remain unreviewed.
- For binary files, report their addition or modification. Do not infer their
  contents from filenames.
- Do not run incoming scripts, builds, migrations or deployments as part of
  the summary. Do not claim tests passed without observed results.
- Keep secrets and confidential details out of the report. Do not send
  repository contents to external search services.

## Report

Lead with the overall result. Use one compact table:

| Repository | Branch | Result | Main changes |
|------------|--------|--------|--------------|

For updated repositories, include the before/after short commit IDs and a
plain-language summary. Group unchanged repositories when that is clearer.
Explain blocked repositories and any action needed. Do not claim all
repositories are synchronized unless each was verified.

Write the report in the conversation. Create no report file unless requested.

# Team review workflow

Commit completed, tested work in small logical checkpoints. Keep the actual author's Git identity and describe what the change really does. Practice commits are practice, not evidence of implementing a project component.

## Independent partner reviews

Each partner can make a real review contribution on a separate branch without changing the implementation. Suggested tasks:

| Partner | Branch | Isolated review file | Genuine task |
|---|---|---|---|
| Abdul Samad | codex/abdul-samad-review | team_reviews/abdul-samad.md | Check CSV provenance and ETL; record commands run, observed results and any source-value discrepancies. |
| Shaheed Khan | codex/shaheed-review | team_reviews/shaheed.md | Run selected SPARQL queries or review inference traces; record actual outputs and explain a rule or discrepancy. |

These are suggested reviews, not assertions that either partner has completed them. Each partner writes and commits their own findings. Useful review notes identify the exact revision reviewed and distinguish observed results from planned checks.

## Branch safely from the published repository

Run these commands in the partner's own clone with a clean working tree. Their local Git name/email should already identify them correctly.

```powershell
git fetch origin
git switch -c codex/abdul-samad-review origin/main
git rev-parse HEAD

# Perform the review, then write genuine findings to team_reviews/abdul-samad.md.
git add -- team_reviews/abdul-samad.md
git diff --cached
git commit -m "docs: record dataset and ETL review findings"
git push -u origin codex/abdul-samad-review
```

Shaheed uses `codex/shaheed-review`, `team_reviews/shaheed.md` and a message describing his actual SPARQL/rule review instead. Each branch and file is independent, so pushing one does not modify main or the Iteration 2 branch. Do not merge or force-push another person's branch as part of this workflow.

The commands above review the currently published main revision. Once Iteration 2 is published, partners can instead start a new review branch from `origin/codex/iteration-2` and record that revision. A local branch on someone else's computer is unavailable until published. If a branch name already exists, switch to that branch or choose a new unique name rather than overwriting it.

## Completion evidence

Record what was actually inspected or executed, the result, and any limitation. Do not claim test execution, GUI verification, authorship or implementation that did not happen. A partner can push their own review whenever it is ready; it does not need to change application code to be a useful contribution.

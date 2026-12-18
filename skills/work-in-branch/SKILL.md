---
name: work-in-branch
description: Make sure your work lands on a feature branch named by the project's convention, instead of a protected branch like `main` or `master`. Use before you start changes for a non-trivial task, or when you are about to commit unreviewed work onto a protected branch.
---

# Work in a branch

Work committed straight to a protected branch skips review. Before you change anything for a
non-trivial task, check whether you are on a protected branch, such as `main`, `master`,
`dev` or `production`. If so, create a feature branch and switch to it without asking: a
branch is cheap and easy to remove. Say in one line which branch you created.

**Naming:** follow the convention most of the project's existing branches follow
(`git branch -a`). Without one, use `initials/ticket-slug`: the git user's initials, the
ticket ID if there is one, and a short slug of the task, e.g. `hk/123-sso-auth` for issue
123, "Implement SSO authentication".

Creating the branch is local. Pushing it is a separate step for whoever needs a remote
branch, e.g. to run CI.
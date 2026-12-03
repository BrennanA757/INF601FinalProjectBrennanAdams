---
name: bug-report
description: Review the Flask book-rating app (flaskr/) for bugs and security
  issues, then write or update BugReport.md at the project root. Use when the
  user asks to check the project for bugs or regenerate the bug report.
---

# Bug Report

## Steps
1. Read every file in `flaskr/`: routes, auth, db, `schema.sql`, and the templates.
2. Check each item in the project checklist below, then look for general logic bugs.
3. Keep only findings with a concrete failure scenario (specific input, then the wrong result).
4. Write `BugReport.md` with: date, scope, a summary table, a checkbox list,
   then one section per bug (File:line, Problem, What happens, Fix).
5. If `BugReport.md` already exists, mark bugs that are now fixed as resolved
   instead of deleting them.

## Project checklist
- Form `name=` attributes match the keys read with `request.form` in the route.
- Every `url_for('route.book_view', ...)` passes all of the route's URL arguments.
- Routes that write data use `@login_required` and take the user from `g.user`, not the URL.
- Ratings are integers from 1 to 5, checked before any database write.
- Each request commits its database writes once, at the end.
- Google Books data (descriptions, titles) is never rendered with `| safe` unless sanitized.
- `schema.sql` drops every table it creates; foreign keys point to real columns.
- Secrets (`SECRET_KEY`, `API_KEY`) come from the environment and `.env` is gitignored.

## Rules
- Do not modify code; only report.
- Write paths relative to the project root, as `file:line`.
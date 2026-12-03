# Bug Report: Book Rating App

**Last updated:** 2026-12-03, second run (following `.claude/skills/bug-report/SKILL.md`)
**First run:** 2026-12-03, by `/code-review` (high effort)
**Scope:** the entire `flaskr/` directory (`__init__.py`, `auth.py`, `db.py`, `route.py`, `schema.sql`, templates), plus repo hygiene

## Summary

**Status:** 4 resolved, 7 open (1 of them new this run)

| # | Severity | Status | File | Issue |
|---|----------|--------|------|-------|
| 1 | Important | ✅ Resolved | `templates/index/book_view.html:81` | Comments can never be posted (form field name mismatch) |
| 2 | Important | ✅ Resolved | `route.py:68` | Empty-comment redirect causes a 500 error |
| 3 | Important | ❌ Open | `route.py:62`, `route.py:78` | Anyone can rate or comment as any user without logging in |
| 4 | Important | ❌ Open | `route.py:164` | Re-rating a book skews the average rating |
| 5 | Important | ❌ Open | `route.py:80` | Out-of-range ratings corrupt the average, then crash |
| 6 | Important | ❌ Open | `schema.sql:1` | Running `flask init-db` twice breaks the database |
| 7 | Important | ❌ Open | `templates/index/book_view.html:26` | XSS through book descriptions rendered with `\| safe` |
| 8 | Pre-existing | ✅ Resolved | `__init__.py:15` | Hardcoded `SECRET_KEY` allows forged logins |
| 9 | Pre-existing | ✅ Resolved | `__init__.py:10`, `route.py:16` | App may crash on startup with `KeyError: 'API_KEY'` |
| 10 | Minor | ❌ Open | `templates/index/book_view.html:55` | Rating form misuses `required`; bad foreign key in schema |
| 11 | Minor (new) | ❌ Open | `.gitignore` | User database and `__pycache__` are committed to git |

**Next suggested fixes:** 3 → 4 → 5 (rating integrity and auth), then 6 and 7 (both one-line fixes), then 10 and 11.

- [x] 1  - [x] 2  - [ ] 3  - [ ] 4  - [ ] 5  - [ ] 6  - [ ] 7  - [x] 8  - [x] 9  - [ ] 10  - [ ] 11

---

## 1. Comments can never be posted ✅ Resolved

**File:** `flaskr/templates/index/book_view.html:81` (and `flaskr/route.py:64`)

**Problem:** The textarea is named `comment_body`, but `add_comment` read `request.form.get('body', '')`, so the route always received an empty string.

**What happened:** A user typed "Great book" and clicked Comment. The route saw `body == ''`, took the empty-comment branch, and never inserted anything.

**Resolution:** `route.py:64` now reads `request.form.get('comment_body', '')`, which matches the textarea.

---

## 2. Empty-comment redirect causes a 500 error ✅ Resolved

**File:** `flaskr/route.py:68`

**Problem:** `url_for('route.book_view')` was called without the required `volume_id` and `user_id` arguments, which raised `BuildError`.

**Resolution:** Now `redirect(url_for('route.book_view', volume_id=volume_id, user_id=user_id))`. An empty comment shows the flash message instead of crashing.

---

## 3. Anyone can rate or comment as any user ❌ Open

**File:** `flaskr/route.py:62` (`add_comment`), `flaskr/route.py:78` (`add_rating`), `flaskr/route.py:43` (`book_view`)

**Problem:** `add_comment` and `add_rating` still have no `@login_required`. They take `user_id` and `username` from the URL. `book_view` is login-protected but still uses the URL's `user_id` instead of `g.user`, so it can show another user's rating state.

**What happens:** Without logging in, `POST /book_view/XYZ/5/admin/comment` with `comment_body=hi` stores a comment authored by "admin" with `author_id` 5. Now that bug #1 is fixed, this forged comment is actually saved.

**Fix:** Add `@login_required` to both POST routes, take identity from `g.user['user_id']` and `g.user['username']`, and remove `user_id` and `username` from the URL patterns. Update the `url_for(...)` calls in the templates to match.

---

## 4. Re-rating a book skews the average ❌ Open

**File:** `flaskr/route.py:164` (`add_rating_to_book_ratings`)

**Problem:** The `ratings` table upserts, so a user's rating is replaced. The JSON list in `book_ratings.ratings` only ever appends, so the old value stays in the average. This undoes the "one rating per user per book" goal from commit 88f2035. The UI hides the Rate button after rating, but a direct POST can still rate again.

**What happens:** A user rates 5, then POSTs a rating of 1. The `ratings` table shows 1, but the average is computed from `[5, 1]` and shows 3.

**Fix:** Drop the JSON list and compute the average from the source of truth:
```sql
SELECT AVG(rating) FROM ratings WHERE volume_id = ?
```
(`has_rated` can likewise become `SELECT 1 FROM ratings WHERE user_id=? AND volume_id=?`.)

---

## 5. Out-of-range ratings corrupt the average, then crash ❌ Open

**File:** `flaskr/route.py:80`

**Problem:** The rating is never checked to be within 1–5. `add_rating_to_book_ratings` **commits** the value to `book_ratings` (line 177) before the `ratings` insert hits the schema's CHECK constraint. The CHECK also allows 0.

**What happens:** Posting `rating=99` adds 99 to the stored average. The next insert raises `IntegrityError`, the user gets a 500, and the 99 stays in the average.

**Fix:** Validate first (`1 <= rating <= 5`, and catch `ValueError` from `int()`). Do all writes in one transaction with a single `commit()` at the end. Tighten the CHECK to `BETWEEN 1 AND 5`.

---

## 6. `flask init-db` fails the second time ❌ Open

**File:** `flaskr/schema.sql:1-3`

**Problem:** `book_ratings` is never dropped before it is created. On a second run, `CREATE TABLE book_ratings` fails after `ratings` has already been dropped, leaving the database with no `ratings` table.

**Fix:** Add this with the other `DROP` lines:
```sql
DROP TABLE IF EXISTS book_ratings;
```

---

## 7. XSS through book descriptions ❌ Open

**File:** `flaskr/templates/index/book_view.html:26`

**Problem:** The Google Books description is third-party data, and it is rendered with `| safe`, so any HTML or JavaScript inside it runs in your users' browsers.

**Fix:** Remove `| safe`. If you want to keep the formatting, sanitize with an allowlist such as `bleach.clean(desc, tags=['p','b','i','br','ul','li'])` before marking it safe.

---

## 8. Hardcoded `SECRET_KEY` ✅ Resolved

**File:** `flaskr/__init__.py:15`

**Problem:** `SECRET_KEY='agoodkey'` was committed to git, which let anyone forge a session cookie.

**Resolution:** It is now `os.environ.get('SECRET_KEY')`, loaded from `flaskr/.env`, and `.env` is gitignored.

**Notes:**
- The old value `agoodkey` is still in git history. That's harmless now that it isn't used, but don't reuse it.
- If `.env` is missing, `SECRET_KEY` becomes `None` and login fails with "session is unavailable". Mention `.env` setup in the README.

---

## 9. Startup crash: `KeyError: 'API_KEY'` ✅ Resolved

**File:** `flaskr/__init__.py:10`, `flaskr/route.py:16`

**Problem:** `API_KEY` lives in `flaskr/.env`, but nothing loaded that file.

**Resolution:** `load_dotenv()` at the top of `__init__.py` searches from that file's own directory, so it finds `flaskr/.env` before `route.py` is imported.

**Note:** List `API_KEY` and `SECRET_KEY` in the README's setup steps, or add a `.env.example`.

---

## 10. Rating form `required` attribute and schema foreign key ❌ Open (minor)

**File:** `flaskr/templates/index/book_view.html:55`, `flaskr/schema.sql:18`

**Problem:**
- `value="{{ i }} required"` puts `required` inside the value string. The browser never enforces a selection, and the route has to `.split()[0]` to work around it. Submitting with no star selected gives a 400 error.
- `comments.author_id` references `user (customerID)`, a column that doesn't exist.

**Fix:**
- Template: `value="{{ i }}" required`
- Route: `int(request.form.get('rating', 0))`, followed by the range check from #5
- Schema: `FOREIGN KEY (author_id) REFERENCES user (user_id)`

---

## 11. User database and `__pycache__` committed to git ❌ Open (minor, new)

**File:** project root (no `.gitignore` there; `flaskr/.gitignore` only covers `.env`)

**Problem:** `instance/flaskr.sqlite` and `flaskr/__pycache__/*.pyc` are tracked by git. The database contains usernames and password hashes, and every test run changes it, which clutters your commit history.

**What happens:** `git status` currently shows `instance/flaskr.sqlite` and two `.pyc` files as modified, so they will get swept into your next commit.

**Fix:** Add a root `.gitignore`:
```
__pycache__/
instance/
.env
.DS_Store
```
Then untrack the files without deleting them:
```
git rm -r --cached instance flaskr/__pycache__ flaskr/.DS_Store
```

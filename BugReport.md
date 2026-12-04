# Bug Report: Book Rating App

**Last updated:** 2026-12-04, seventh run (`/bug-report` skill)
**Earlier runs:** 2026-12-04, sixth, fifth, fourth and third runs (`/bug-report`); 2026-12-03, second run (SKILL.md steps followed manually); 2026-12-03, first run (`/code-review`, high effort)
**Scope:** the entire `flaskr/` directory (`__init__.py`, `auth.py`, `db.py`, `route.py`, `schema.sql`, templates), plus `requirements.txt` and `.gitignore`

## Summary

**Status:** 16 resolved, 1 partly resolved, 3 new this run (1 important, 2 minor)

| # | Severity | Status | File | Issue |
|---|----------|--------|------|-------|
| 1 | Important | ✅ Resolved | `templates/index/book_view.html:81` | Comments can never be posted (form field name mismatch) |
| 2 | Important | ✅ Resolved | `route.py:77` | Empty-comment redirect causes a 500 error |
| 3 | Important | ✅ Resolved | `route.py:44-89` | A logged-in user can act as any other user |
| 4 | Important | ✅ Resolved | `route.py:93` | Re-rating a book skews the average rating |
| 5 | Minor | ✅ Resolved | `route.py:99-102` | An empty rating returns a 500 error |
| 6 | Important | ✅ Resolved | `schema.sql:4` | Running `flask init-db` twice breaks the database |
| 7 | Important | ✅ Resolved | `templates/index/book_view.html:26` | XSS through book descriptions rendered with `\| safe` |
| 8 | Pre-existing | ✅ Resolved | `__init__.py:15` | Hardcoded `SECRET_KEY` allows forged logins |
| 9 | Pre-existing | ✅ Resolved | `__init__.py:10`, `route.py:17` | App may crash on startup with `KeyError: 'API_KEY'` |
| 10 | Minor | ✅ Resolved | `templates/index/book_view.html:55`, `schema.sql:19` | Rating form misuses `required`; bad foreign key in schema |
| 11 | Minor | ✅ Resolved (commit pending) | `.gitignore` | User database and `.DS_Store` committed to git |
| 12 | Important | ✅ Resolved | `route.py:57` | Books with no description crash the book page |
| 13 | Important | ✅ Resolved | `requirements.txt` | `bleach` is missing, so a fresh install can't start the app |
| 14 | Minor | ✅ Resolved | `route.py:87-116` | Two users rating a book at the same time can lose a rating |
| 15 | Minor | ✅ Resolved | `templates/index/book_view.html:88-90` | Clicking the "Your rating" stars changes the displayed rating |
| 16 | Minor | ✅ Resolved | `templates/index/book_view.html:108-110` | Flaticon attribution links are never rendered |
| 17 | Minor | ⚠️ Partly resolved | `route.py:148` | The average rating is rounded down; now .5 averages round inconsistently |
| 18 | Important | 🆕 Open | `route.py:68-116`, all POST forms | No CSRF protection: another website can post comments and ratings as you |
| 19 | Minor | 🆕 Open | `route.py:31`, `route.py:51` | A network error or a slow Google Books API crashes or hangs the page |
| 20 | Minor | 🆕 Open | `templates/index/index.html:16` | The search box resets to "python programming" after every search |

**Next suggested fixes:**
1. Fix #18 first. It is a real security issue.
2. #17 and #20 are each a one-line change.
3. Then #19.
4. Finally, the leftover cleanups in #3, #14 and #15, and commit the staged `.gitignore` changes (#11).

- [x] 1  - [x] 2  - [x] 3  - [x] 4  - [x] 5  - [x] 6  - [x] 7  - [x] 8  - [x] 9  - [x] 10  - [x] 11  - [x] 12  - [x] 13  - [x] 14  - [x] 15  - [x] 16  - [ ] 17  - [ ] 18  - [ ] 19  - [ ] 20

**How this run was verified:** #17, #19 and #20 were tested with Flask's test client against a temporary database, with Google Books mocked. Each test user registered and logged in separately. For #19, the mock raised `requests.exceptions.ConnectionError`. #18 was found by reading the code; no cross-site request was sent from a real browser. The real `instance/flaskr.sqlite` was not touched.

---

## 1. Comments can never be posted ✅ Resolved

**File:** `flaskr/templates/index/book_view.html:81` (and `flaskr/route.py:71`)

**Problem:** The textarea is named `comment_body`, but `add_comment` read `request.form.get('body', '')`, so the route always received an empty string.

**Resolution (2026-12-03):** The route now reads `request.form.get('comment_body', '')`, which matches the textarea.

---

## 2. Empty-comment redirect causes a 500 error ✅ Resolved

**File:** `flaskr/route.py:77`

**Problem:** `url_for('route.book_view')` was called without its required URL arguments, which raised `BuildError`.

**Resolution (2026-12-03):** The call now passes the required arguments. Since #3 was fixed, that is only `volume_id=volume_id`.

---

## 3. A logged-in user can act as any other user ✅ Resolved

**File:** `flaskr/route.py:44-49` (`book_view`), `flaskr/route.py:68-73` (`add_comment`), `flaskr/route.py:87-90` (`add_rating`)

**Problem:** The routes took `user_id` and `username` from the URL. A logged-in user could post comments and ratings as someone else.

**Resolution (2026-12-04):**
- `@login_required` is below `@bp.route` on all three routes, so it takes effect.
- The route patterns are now just `/book_view/<volume_id>[...]`.
- `user_id` and `username` come from `g.user`.

**Leftover cleanup (harmless):** Three `url_for` calls still pass the old arguments:
- `templates/index/index.html:38` passes `user_id`.
- `templates/index/book_view.html:50` passes `user_id`.
- `templates/index/book_view.html:80` passes `user_id` and `username`.

Flask now adds them to the end of the URL as a query string, for example `/book_view/XYZ/comment?user_id=1&username=alice`. The routes ignore them, so nothing breaks, but you can remove them. (Still present in the seventh run.)

---

## 4. Re-rating a book skews the average ✅ Resolved

**File:** `flaskr/route.py:93`

**Problem:** The JSON list in `book_ratings.ratings` only appended values, so a second rating from the same user left the old value in the average.

**Resolution (2026-12-04):** `add_rating` returns early if `get_has_user_rated(...)` is true, so a second POST never reaches the database. (A narrow gap remains when two requests arrive at the same moment; see #14.)

**Note:** Users can't change their rating. That's a reasonable design choice; mention it in the README.

---

## 5. An empty rating returns a 500 error ✅ Resolved

**File:** `flaskr/route.py:99-102`

**Problem:** `int(request.form.get("rating").split()[0])` raised `IndexError` for an empty or whitespace-only rating, and `except ValueError` didn't catch it.

**Resolution (2026-12-04, sixth run):** `.split()[0]` was removed. The line is now `int(request.form.get("rating", ""))`, so every bad value raises `ValueError` and falls through to the range check. In testing, `rating=` (empty), `rating=   ` (spaces), `rating=abc`, `rating=0`, `rating=9`, and a request with no `rating` field all redirected back to the book page with the flash message. None of them returned a 500 error or saved a row.

---

## 6. `flask init-db` fails the second time ✅ Resolved

**File:** `flaskr/schema.sql:4`

**Resolution (2026-12-04):** `DROP TABLE IF EXISTS book_ratings;` was added. Running `init_db()` twice succeeded in testing.

---

## 7. XSS through book descriptions ✅ Resolved

**File:** `flaskr/templates/index/book_view.html:26`, `flaskr/route.py:59`

**Resolution (2026-12-04):** The description is cleaned with `bleach.clean(..., tags=['p','b','i','br','ul','li'])` before the template marks it `| safe`. The index page shows descriptions without `| safe`, so Jinja escapes them.

---

## 8. Hardcoded `SECRET_KEY` ✅ Resolved

**File:** `flaskr/__init__.py:15`

**Resolution (2026-12-03):** It is now `os.environ.get('SECRET_KEY')`, loaded from `flaskr/.env`.

**Note:** The old value `agoodkey` is still in git history. That's harmless now that it isn't used, but don't reuse it. `flaskr/.env` itself has never been committed (`git log --all -- flaskr/.env` is empty).

---

## 9. Startup crash: `KeyError: 'API_KEY'` ✅ Resolved

**File:** `flaskr/__init__.py:10`, `flaskr/route.py:17`

**Resolution (2026-12-03):** `load_dotenv()` in `__init__.py` finds `flaskr/.env` before `route.py` is imported.

**Note:** Document `API_KEY` and `SECRET_KEY` in the README's setup steps.

---

## 10. Rating form `required` attribute and schema foreign key ✅ Resolved

**File:** `flaskr/templates/index/book_view.html:55`, `flaskr/schema.sql:19`

**Resolution (2026-12-04):**
- The radio input is now `value="{{ i }}" required`, so the browser enforces a selection.
- `comments.author_id` now references `user (user_id)`.

---

## 11. User database and `.DS_Store` committed to git ✅ Resolved (commit pending)

**File:** `.gitignore` (project root)

**Resolution (2026-12-04):**
- A root `.gitignore` covers `__pycache__/`, `instance/`, `.env`, `.DS_Store`, `.venv/` and `node_modules/`.
- `git check-ignore` confirms that `flaskr/.env` and `instance/flaskr.sqlite` are ignored.

**Update (fifth run):** Everything is now staged correctly: the new `.gitignore` (`A`), and the deletions of `flaskr/.gitignore`, `.DS_Store` and `instance/flaskr.sqlite` (`D`). Your local database file is still on disk. The fix takes effect with your next commit.

---

## 12. Books with no description crash the book page ✅ Resolved

**File:** `flaskr/route.py:57`

**Resolution (2026-12-04):** The description is now read with `book_data["volumeInfo"].get("description", "")`, and bleach only runs when the description isn't empty.

---

## 13. `bleach` missing from `requirements.txt` ✅ Resolved

**File:** `requirements.txt`

**Resolution (2026-12-04):** `bleach==6.4.0` and its dependency `webencodings==0.6.1` are now listed.

**Note:** The committed `requirements.txt` was UTF-16 with Windows line endings, which is why `git diff` called it a binary file. The new version is plain ASCII. That's an improvement, and future diffs will be readable.

---

## 14. Two users rating a book at the same time can lose a rating ✅ Resolved

**File:** `flaskr/route.py:87-116` (`add_rating`), `flaskr/route.py:141-155`

**Problem:** The average came from a JSON list stored in one `book_ratings` row. The route read the list, appended to it in Python, and wrote it back, with three separate commits. Two simultaneous submits could overwrite each other, and one rating was lost.

**Resolution (2026-12-04, sixth run):**
- `add_rating` now does one `INSERT INTO ratings` and one `db.commit()`, and catches `IntegrityError`.
- `get_book_rating` uses `SELECT AVG(rating)`.
- `get_has_user_rated` checks the `ratings` table.

**Verified:** alice (5 stars) and bob (1 star) submitted at the same moment, held together with a thread barrier, and both ratings were stored. A second submit from alice (2 stars) was rejected by the primary key, and her rating stayed 5.

**Leftover cleanup (seventh run):** The old helpers and the commented-out calls in `route.py` have been removed. Three leftovers from the old design remain:
- `import json` in `route.py:11` is no longer used.
- The `book_ratings` table in `schema.sql:22-27` is no longer used.
- `CHECK (rating >= 0 ...)` in `schema.sql:32` could be `>= 1` to match the route.

---

## 15. Clicking the "Your rating" stars changes the displayed rating ✅ Resolved

**File:** `flaskr/templates/index/book_view.html:88-90`

**Problem:** The click script attached handlers to every `.star_label`, including the read-only "Your rating" stars. Clicking them changed what was displayed.

**Resolution (2026-12-04, sixth run):** The script now looks for `.star_rating`, which only the dialog stars have, so clicking the "Your rating" stars does nothing.

**Leftover (harmless, still present in the seventh run):** The selector on line 88 still matches the display labels. After a user has rated, the first display label has no `.star_rating`, so `star` is `null` at line 91. `star.addEventListener` then throws `TypeError: Cannot read properties of null` in the browser console, and the script stops. Nothing visible breaks, because the Rate dialog can't be opened once you've rated. To make the console clean, limit the selector:
```js
const star_labels = document.querySelectorAll("#rating_star_container .star_label");
```
(Found by reading the template; not run in a browser.)

---

## 16. Flaticon attribution links are never rendered ✅ Resolved

**File:** `flaskr/templates/index/book_view.html:108-109`

**Problem:** The two attribution links came after `{% endblock %}`, so Jinja dropped them.

**Resolution (2026-12-04, sixth run):** `{% endblock %}` moved below the links (line 110). The test client confirmed that the rendered book page now includes the `flaticon.com` links. They appear only on the book page, after `</html>`. Browsers display them anyway, but a footer in `base.html` would be tidier.

---

## 17. The average rating is rounded down ⚠️ Partly resolved

**File:** `flaskr/route.py:141-148` (`get_book_rating`), `flaskr/templates/index/book_view.html:13-14`

**Problem (sixth run):** `AVG(rating)` returns a decimal such as 3.67. The template fills star `i` only `{% if i <= rating %}`, so the fraction was dropped and 3.99 showed 3 stars.

**Resolution (seventh run):** `get_book_rating` now returns `round(response["avg"])`. In testing, 3.67 now shows 4 stars.

**What's left:** Python's `round()` uses "banker's rounding": it rounds an exact .5 to the nearest *even* number. With two ratings, the average is often an exact .5, so the result depends on the number:

| Ratings | Average | Stars shown (tested) |
|---------|---------|----------------------|
| 4, 5 | 4.5 | **4** |
| 3, 4 | 3.5 | 4 |
| 2, 3 | 2.5 | **2** |
| 1, 2 | 1.5 | 2 |

A 4.5 book looks the same as a 3.5 book, and 2.5 rounds down while 3.5 rounds up.

**Fix:** Round half up in `route.py:148`:
```python
return int(response["avg"] + 0.5)
```
Optionally, show the exact number next to the stars, such as `{{ "%.1f" | format(rating) }}`. To do that, return the unrounded average and round it in the template.

---

## 18. No CSRF protection: another site can post as you 🆕 Open

**File:** `flaskr/route.py:68-116` (`add_comment`, `add_rating`); the forms in `templates/index/book_view.html:50` and `:80`; also `auth.py` login and register

**Problem:** None of the POST forms carries a CSRF token, and the routes accept any POST that arrives with a valid session cookie. Flask doesn't set `SESSION_COOKIE_SAMESITE`, so the cookie has no `SameSite` attribute.

**What happens:** A logged-in user visits a malicious page containing:
```html
<form action="http://<your-app>/book_view/SOME_ID/add_rating" method="post">
  <input name="rating" value="1">
</form>
<script>document.forms[0].submit()</script>
```
The browser sends the user's session cookie with the request, so `add_rating` stores a 1-star rating under their name. That rating can never be changed, because of #4. The same works for `/comment` with any `comment_body`. Chrome treats cookies without `SameSite` as `Lax` and blocks this after the first 2 minutes of a login. Firefox and Safari don't apply that default, so their users are exposed. (Found by reading the code; not tried in a real browser.)

**Fix:** Do one of the following:
- **Best:** Add Flask-WTF's `CSRFProtect(app)` in `create_app`, and put `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">` in each POST form. Add `Flask-WTF` to `requirements.txt`.
- **Quick mitigation:** Add `SESSION_COOKIE_SAMESITE='Lax'` to `app.config.from_mapping(...)` in `__init__.py`. That stops cross-site POSTs in all modern browsers.

---

## 19. A network error or slow API crashes or hangs the page 🆕 Open

**File:** `flaskr/route.py:31` (`index`), `flaskr/route.py:51` (`book_view`)

**Problem:** Both `requests.get(...)` calls have no `timeout` and no `try/except`. The code checks `response.ok` but never handles the case where no response arrives.

**What happens (confirmed in testing):** When the mock raised `requests.exceptions.ConnectionError`, as happens on Wi-Fi drop, DNS failure or a Google outage, both `/` and `/book_view/V1` returned **500 Internal Server Error**. Because `/` is the page users land on after login, the whole app looks broken. Without a timeout, a Google request that never answers leaves the page loading forever and ties up a server worker.

**Fix:**
```python
try:
    response = requests.get(url, params=params, timeout=10)
except requests.exceptions.RequestException:
    flash("Couldn't reach Google Books. Please try again.")
    return render_template('index/index.html', books=[], image_urls=[], user_id=g.user['user_id'])
```
In `book_view`, call `abort(503)` instead. You can also use the module-level `key` at line 48 instead of reading `os.environ["API_KEY"]` again.

---

## 20. The search box resets after every search 🆕 Open

**File:** `flaskr/templates/index/index.html:16`, `flaskr/route.py:42`

**Problem:** The input is hardcoded as `value="python programming"`, and the route doesn't pass the search term back to the template.

**What happens (confirmed in testing):** A search for "Dune" shows Dune results, but the search box says **"python programming"**. The user can't see or edit what they searched. If they press Enter again, they search for Python books.

**Fix:** Pass the term to the template, for example `render_template(..., query=item_lookup)`, and use it in the input: `value="{{ query }}"`. Jinja escapes it automatically.

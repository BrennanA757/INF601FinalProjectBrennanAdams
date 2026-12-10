# Bug Report: Book Rating App

**Last updated:** 2026-12-10, eighth run (`/bug-report` skill)
**Earlier runs:** 2026-12-04, third to seventh runs (`/bug-report`); 2026-12-03, second run (SKILL.md steps followed manually); 2026-12-03, first run (`/code-review`, high effort)
**Scope:** the entire `flaskr/` directory (`__init__.py`, `auth.py`, `db.py`, `route.py`, `schema.sql`, templates), plus `requirements.txt`, `.gitignore` and the setup steps in `ReadMe.md`

## Summary

**Status:** 18 resolved (#17 and #20 newly resolved this run), 2 still open (#18, #19), 7 new this run (1 important, 6 minor)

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
| 11 | Minor | ✅ Resolved | `.gitignore` | User database and `.DS_Store` committed to git |
| 12 | Important | ✅ Resolved | `route.py:57` | Books with no description crash the book page |
| 13 | Important | ✅ Resolved | `requirements.txt` | `bleach` is missing, so a fresh install can't start the app |
| 14 | Minor | ✅ Resolved | `route.py:87-116` | Two users rating a book at the same time can lose a rating |
| 15 | Minor | ✅ Resolved | `templates/index/book_view.html:88-90` | Clicking the "Your rating" stars changes the displayed rating |
| 16 | Minor | ✅ Resolved | `templates/index/book_view.html:108-110` | Flaticon attribution links are never rendered |
| 17 | Minor | ✅ Resolved | `route.py:148` | The average rating is rounded down |
| 18 | Important | ⏳ Still open | `route.py:68-116`, all POST forms | No CSRF protection: another website can post comments and ratings as you |
| 19 | Minor | ⏳ Still open | `route.py:31`, `route.py:51` | A network error or a slow Google Books API crashes or hangs the page |
| 20 | Minor | ✅ Resolved | `templates/index/index.html:16` | The search box resets to "python programming" after every search |
| 21 | Important | 🆕 Open | `ReadMe.md:17`, `route.py:16` | Following the README on a fresh clone fails: wrong filename, and `.env` is never mentioned |
| 22 | Minor | 🆕 Open | `route.py:19` | The `/<book_lookup>` route turns any one-part URL, such as `/favicon.ico`, into a Google Books search |
| 23 | Minor | 🆕 Open | `route.py:34`, `templates/index/index.html:28-43` | A search that fails or finds nothing shows a blank page with no message |
| 24 | Minor | 🆕 Open | `auth.py:16` | Look-alike usernames (`"alice "`) and blank usernames can be registered |
| 25 | Minor | 🆕 Open | `templates/index/book_view.html:71`, `schema.sql:17` | Comment times are shown in UTC, not local time |
| 26 | Minor | 🆕 Open | `.gitignore:6` | `node_modules/` is ignored but still tracked by git |
| 27 | Minor | 🆕 Open | `templates/index/book_view.html:24`, `:81` | Books with no cover show an empty image box; the comment hint never appears |

**Next suggested fixes:**
1. Fix #21 first. It is a README edit, and without it nobody else can run the project.
2. Then #18. It is a real security issue, and the quick mitigation is one line.
3. Then #19 and #23 together, since both are about handling a bad Google Books response.
4. #22, #24, #25, #26 and #27 are each a small change.
5. Finally, the leftover cleanups in #3, #14 and #15.

- [x] 1  - [x] 2  - [x] 3  - [x] 4  - [x] 5  - [x] 6  - [x] 7  - [x] 8  - [x] 9  - [x] 10  - [x] 11  - [x] 12  - [x] 13  - [x] 14  - [x] 15  - [x] 16  - [x] 17  - [ ] 18  - [ ] 19  - [x] 20  - [ ] 21  - [ ] 22  - [ ] 23  - [ ] 24  - [ ] 25  - [ ] 26  - [ ] 27

**How this run was verified:** #17 to #20 and #22 to #25 were tested with Flask's test client against a temporary database, with Google Books mocked. For #21, the app was started from a fresh clone with no `.env`. #26 was checked with `git ls-files`. #27 was found from the rendered HTML, not viewed in a browser. The real `instance/flaskr.sqlite` was not touched, and no real Google Books requests were sent.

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

Flask now adds them to the end of the URL as a query string, for example `/book_view/XYZ/comment?user_id=1&username=alice`. The routes ignore them, so nothing breaks, but you can remove them. (Still present in the eighth run.)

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

**Resolution (2026-12-03):** It is now `os.environ.get('SECRET_KEY')`, loaded from `.env`.

**Note:** The old value `agoodkey` is still in git history. That's harmless now that it isn't used, but don't reuse it. No `.env` file has ever been committed (`git log --all -- .env flaskr/.env` is empty).

---

## 9. Startup crash: `KeyError: 'API_KEY'` ✅ Resolved

**File:** `flaskr/__init__.py:10`, `flaskr/route.py:17`

**Resolution (2026-12-03):** `load_dotenv()` in `__init__.py` finds the `.env` file (now in the project root) before `route.py` is imported.

**Note:** This works only when a `.env` file exists. The README still doesn't mention it; see #21.

---

## 10. Rating form `required` attribute and schema foreign key ✅ Resolved

**File:** `flaskr/templates/index/book_view.html:55`, `flaskr/schema.sql:19`

**Resolution (2026-12-04):**
- The radio input is now `value="{{ i }}" required`, so the browser enforces a selection.
- `comments.author_id` now references `user (user_id)`.

---

## 11. User database and `.DS_Store` committed to git ✅ Resolved

**File:** `.gitignore` (project root)

**Resolution (2026-12-04):**
- A root `.gitignore` covers `__pycache__/`, `instance/`, `.env`, `.DS_Store`, `.venv/` and `node_modules/`.
- `git check-ignore` confirms that `.env` and `instance/flaskr.sqlite` are ignored.

**Update (eighth run):** The fix was committed in `aa96030`. The database and `.DS_Store` are no longer tracked.

**Note:** The old `instance/flaskr.sqlite` is still in git history. It holds one user row with a hashed password. If that password is used anywhere else, change it there.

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

**Leftover cleanup (eighth run):** The old helpers, the commented-out calls and the unused `import json` have been removed from `route.py`. Two leftovers from the old design remain:
- The `book_ratings` table in `schema.sql:22-27` is no longer used.
- `CHECK (rating >= 0 ...)` in `schema.sql:32` could be `>= 1` to match the route.

---

## 15. Clicking the "Your rating" stars changes the displayed rating ✅ Resolved

**File:** `flaskr/templates/index/book_view.html:88-90`

**Problem:** The click script attached handlers to every `.star_label`, including the read-only "Your rating" stars. Clicking them changed what was displayed.

**Resolution (2026-12-04, sixth run):** The script now looks for `.star_rating`, which only the dialog stars have, so clicking the "Your rating" stars does nothing.

**Leftover (harmless, still present in the eighth run):** The selector on line 88 still matches the display labels. After a user has rated, the first display label has no `.star_rating`, so `star` is `null` at line 91. `star.addEventListener` then throws `TypeError: Cannot read properties of null` in the browser console, and the script stops. Nothing visible breaks, because the Rate dialog can't be opened once you've rated. To make the console clean, limit the selector:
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

## 17. The average rating is rounded down ✅ Resolved

**File:** `flaskr/route.py:141-148` (`get_book_rating`), `flaskr/templates/index/book_view.html:13-14`

**Problem:** The template dropped the fraction of the average, so 3.99 showed 3 stars. The first fix used `round()`, which rounds an exact .5 to the nearest even number, so 4.5 showed 4 stars and 2.5 showed 2.

**Resolution (2026-12-10, eighth run):** `get_book_rating` now returns `int(response["avg"] + 0.5)`. In testing, averages of 4.5, 3.5, 2.5 and 1.5 showed 5, 4, 3 and 2 stars.

---

## 18. No CSRF protection: another site can post as you ⏳ Still open

**File:** `flaskr/route.py:68-116` (`add_comment`, `add_rating`); the forms in `templates/index/book_view.html:50` and `:80`; also `auth.py` login and register

**Problem:** None of the POST forms carries a CSRF token, and the routes accept any POST that arrives with a valid session cookie. Flask doesn't set `SESSION_COOKIE_SAMESITE`, so the cookie has no `SameSite` attribute.

**What happens:** A logged-in user visits a malicious page containing:
```html
<form action="http://<your-app>/book_view/SOME_ID/add_rating" method="post">
  <input name="rating" value="1">
</form>
<script>document.forms[0].submit()</script>
```
The browser sends the user's session cookie with the request, so `add_rating` stores a 1-star rating under their name. That rating can never be changed, because of #4. The same works for `/comment` with any `comment_body`. Chrome treats cookies without `SameSite` as `Lax` and blocks this after the first 2 minutes of a login. Firefox and Safari don't apply that default, so their users are exposed.

**Checked in the eighth run:** The login cookie is sent with only `HttpOnly; Path=/`, so it has no `SameSite`. A POST to `add_rating` with the header `Origin: http://evil.example` was accepted and the rating was saved. The attack was not tried in a real browser.

**Fix:** Do one of the following:
- **Best:** Add Flask-WTF's `CSRFProtect(app)` in `create_app`, and put `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">` in each POST form. Add `Flask-WTF` to `requirements.txt`.
- **Quick mitigation:** Add `SESSION_COOKIE_SAMESITE='Lax'` to `app.config.from_mapping(...)` in `__init__.py`. That stops cross-site POSTs in all modern browsers.

---

## 19. A network error or slow API crashes or hangs the page ⏳ Still open

**File:** `flaskr/route.py:31` (`index`), `flaskr/route.py:51` (`book_view`)

**Problem:** Both `requests.get(...)` calls have no `timeout` and no `try/except`. The code checks `response.ok` but never handles the case where no response arrives.

**What happens (confirmed again in the eighth run):** When the mock raised `requests.exceptions.ConnectionError`, as happens on Wi-Fi drop, DNS failure or a Google outage, both `/` and `/book_view/V1` returned **500 Internal Server Error**. Because `/` is the page users land on after login, the whole app looks broken. Without a timeout, a Google request that never answers leaves the page loading forever and ties up a server worker.

**Fix:**
```python
try:
    response = requests.get(url, params=params, timeout=10)
except requests.exceptions.RequestException:
    flash("Couldn't reach Google Books. Please try again.")
    return render_template('index/index.html', books=[], image_urls=[], user_id=g.user['user_id'], book_lookup=book_lookup)
```
In `book_view`, call `abort(503)` instead. You can also use the module-level `key` at line 48 instead of reading `os.environ["API_KEY"]` again.

---

## 20. The search box resets after every search ✅ Resolved

**File:** `flaskr/templates/index/index.html:16`, `flaskr/route.py:42`

**Problem:** The input was hardcoded as `value="python programming"`, so the box never showed what the user had searched for.

**Resolution (2026-12-10, eighth run):** The route passes `book_lookup` to the template, and the input uses `value="{{ book_lookup }}"`. In testing, a search for `Dune "x` stayed in the box, and the quotation mark was escaped correctly.

---

## 21. Following the README on a fresh clone fails 🆕 Open

**File:** `ReadMe.md:17`, `ReadMe.md:25`, `flaskr/route.py:16`, `flaskr/__init__.py:15`

**Problem:** The setup steps leave out things the app needs:
- `pip install -r requirements` names a file that doesn't exist. The file is `requirements.txt`.
- `API_KEY` and `SECRET_KEY` are never mentioned. `.env` is correctly kept out of git, so a fresh clone doesn't have them.
- `cd "Final Project"` doesn't match the folder that `git clone` creates, which is `INF601FinalProjectBrennanAdams`.

**What happens (confirmed on a fresh clone):**
- With no `.env`, `flask --app flaskr init-db` stops with `KeyError: 'API_KEY'`, so the database can't be created.
- With `API_KEY` set but not `SECRET_KEY`, the app starts and registration works, but logging in returns **500 Internal Server Error**, because Flask can't create a session without a secret key.

**Fix:** Correct the filename and folder name in `ReadMe.md`, and add a step for creating `.env` in the project root:
```
API_KEY=<your Google Books API key>
SECRET_KEY=<output of: python -c "import secrets; print(secrets.token_hex())">
```
You could also commit a `.env.example` file with empty values.

---

## 22. Any one-part URL becomes a Google Books search 🆕 Open

**File:** `flaskr/route.py:19` (`index`)

**Problem:** `@bp.route('/<book_lookup>')` matches every URL with a single part, including ones that aren't searches.

**What happens (confirmed in testing):** A logged-in request for `/favicon.ico` returned 200 with an HTML page and sent Google Books a search for "favicon.ico". Browsers usually ask for that file on their own, so this uses up API quota without the user doing anything. A mistyped address such as `/logout` (the real one is `/auth/logout`) shows books about "logout" instead of a 404 page.

**Fix:** Nothing in the templates links to `/<book_lookup>`, so remove it:
```python
@bp.route('/', methods=["POST", "GET"])
@login_required
def index():
    book_lookup = request.form.get('book_lookup', '').strip() or "Python Programming"
```
This also covers a search made only of spaces.

---

## 23. A failed or empty search shows a blank page 🆕 Open

**File:** `flaskr/route.py:34` (`index`), `flaskr/route.py:53-54` (`book_view`), `flaskr/templates/index/index.html:28-43`

**Problem:** When Google returns an error, `index` skips the results and renders the page as normal. The template has no `{% else %}` for an empty list.

**What happens (confirmed in testing):** A search with no matches and a search that Google rejected (such as 429, quota exceeded) both gave the same page: a search box with nothing under it. The user can't tell "no such book" from "the service is down". On the book page, a rejected request returns **404 Not Found**, even though the book exists.

**Fix:** In `index`, flash a message when the request fails:
```python
if not response.ok:
    flash("Google Books returned an error. Please try again later.")
```
In `index.html`, add `{% else %}<p>No books found.</p>` before the `{% endif %}` on line 43. In `book_view`, use `abort(404)` only when `response.status_code == 404`, and `abort(503)` for other errors.

---

## 24. Look-alike and blank usernames can be registered 🆕 Open

**File:** `flaskr/auth.py:16` (`register`)

**Problem:** The username is saved exactly as typed. `if not username` catches an empty string but not spaces.

**What happens (confirmed in testing):** With `alice` already registered, `"alice "` (with a trailing space) was accepted as a separate account. Its comments show as `@alice `, and browsers don't display the extra space, so they look like they came from the real alice. A username of three spaces was also accepted, and its comments would show only `@`.

**Fix:** Use `username = request.form['username'].strip()` in both `register` and `login`. To block `Alice` and `alice` as separate accounts too, declare the column `username TEXT UNIQUE NOT NULL COLLATE NOCASE` in `schema.sql:8` and run `init-db` again (this erases existing data).

---

## 25. Comment times are shown in UTC 🆕 Open

**File:** `flaskr/templates/index/book_view.html:71`, `flaskr/schema.sql:17`

**Problem:** SQLite's `CURRENT_TIMESTAMP` is in UTC, and the template prints it without converting or labelling it.

**What happens (confirmed in testing):** A comment posted at 9:19 AM Eastern time was shown as `2026-12-10 14:19:07`, five hours ahead. A comment posted in the evening shows tomorrow's date.

**Fix:** Keep UTC in the database and convert it in the browser:
```html
<time class="comment_date" datetime="{{ comment['created'].isoformat() }}Z">{{ comment['created'] }} UTC</time>
```
```js
document.querySelectorAll("time.comment_date").forEach(t => {
  t.textContent = new Date(t.dateTime).toLocaleString();
});
```
Put this script before the star script, which can stop with an error (see #15). Using a class also fixes the repeated `id="comment_date_line"`, since an `id` should appear only once per page. Update the matching rule in `style.css:279`.

---

## 26. `node_modules/` is still tracked by git 🆕 Open

**File:** `.gitignore:6`

**Problem:** `.gitignore` only affects files git isn't tracking yet. `node_modules/` was committed before the rule was added, so it stays in the repository.

**What happens:** `git ls-files node_modules` lists 500 files (Bootstrap and Popper). Everyone who clones the project downloads them, and running `npm install` or updating Bootstrap can put changes to those files into your commits. The app doesn't use them: `base.html` loads `flaskr/static/bootstrap.min.css`.

**Fix:** Run `git rm -r --cached node_modules` and commit. The files stay on your disk.

---

## 27. Empty cover box and missing comment hint 🆕 Open

**File:** `flaskr/templates/index/book_view.html:24`, `flaskr/templates/index/book_view.html:81`

**Problem:** Two small mistakes in the book page template:
- The cover image is always rendered, even when `image_url` is empty. The index page checks for this, but the book page doesn't.
- The comment box uses `value="Add a comment"`, but `<textarea>` has no `value` attribute, so browsers ignore it.

**What happens:** A book with no cover renders `<img src="" id="book_view_img">`, which shows as an empty box with a 3px black border. The comment box is blank, with no hint about what it's for.

**Fix:**
```html
{% if image_url %}<img src="{{ image_url }}" id="book_view_img" alt="Cover of {{ book['volumeInfo']['title'] }}">{% endif %}
```
```html
<textarea id="comment_body" name="comment_body" placeholder="Add a comment" required></textarea>
```

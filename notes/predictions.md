# My predictions

Write every guess here BEFORE running any code. A guess made after the output is not a guess.

## Step 0: The base

- Newsletter name: Kettlebird Tea's Steep Club
- Audience: Tea lovers and subscribers who want updates on new tea blends, monthly boxes, and club news.

## Step 1: Count your subscribers

- Total subscribers: 24
- daily-drinkers: 8
- gift-buyers: 8
- tea-curious: 8
- Modify task: subscribers who gave consent: 24 (all 24 rows have "waitlist form" in the consent column)

## Step 2 (13.9 Dates) — Run date: 2026-11-20
- Subscribers joined in the last 30 days: 7
- Does 2026-10-21 count? Yes, because 2026-11-20 minus 30 days is 2026-10-21 (inclusive boundary).
- Next send date (first Monday of the next month): 2026-12-07
- The send after that (first Monday of January 2027): 2027-01-04
- Does a join on 2026-10-20 count? No, because 2026-10-20 is 31 days before 2026-11-20, so it falls outside the last 30 days (which start on 2026-10-21).
- Does a join after the run date (such as 2026-11-25) count? No, because it is after 2026-11-20 and will only count in a future run.

## Step 3: The 30th of February
1. **Will Mailroom crash?** Yes, it will crash with an unhandled error because `2026-02-30` is not a valid calendar date.
2. **What will the last line of the error say?** `ValueError: day is out of range for month` (or `ValueError: Invalid isoformat string: '2026-02-30'`).
3. **Which of your functions will it name?** It will name the function in `mailroom.py` that reads and parses the subscriber dates (such as `count_recent_subscribers` or `parse_date`).

### Step 3: what actually happened (my readings)

**Error 1: bad date 2026-02-30 in data/subscribers.csv (Jonas Berg)**
- My reading: "day 30 ko aik range me hona chiey mean date ka format theek ho, joined countt ka function call huwa hai previous line se error aya hai, value ko theek se nhi dia gia or format theek nhi hai"
- Actual: `ValueError: day 30 must be in range 1..28 for month 2 in year 2026`, mailroom.py line 51 in count_joined_since (called from line 118).
- One sentence: mailroom.py line 51 in count_joined_since crashed with ValueError because data/subscribers.csv line 25 had 2026-02-30, a day that doesn't exist.
- Fix: the data, not the code (git restore data/subscribers.csv). Line 51 was given the wrong value; it didn't make it.

**Modify: renamed the column joined_on -> joined (in a temporary copy outside the project)**
- My reading: "iso format invalid, type value missing, count joined function call line 51 error"
- Actual: `ValueError: Invalid isoformat string: 'joined'`, line 51 in count_joined_since (called from line 118).
- One sentence: line 51 crashed because the header was renamed to `joined`, so line 50 (which skips the header only when it says "joined_on") didn't skip it, and the word 'joined' was read as a date.
- Lesson: read the traceback bottom-up; ask "did this line make the bad value, or was it given it?"

## Step 4 (13.11 Tests first)

### Part 1: move checks into pytest
- My prediction: pytest will find 6 tests, all 6 will pass, and 0 will fail (if the logic is right).

## Step 5: check_subject (tests first)

My 6 subject cases and answers (check_subject returns a list of problems, [] when fine):
- "The Steep Club opens Monday": no problems
- "Your Steep Club box ships on Monday with new teas." (50 characters): no problems
- "Your Steep Club box ships on Monday with fresh teas" (51 characters): one problem, too long
- an empty subject: one problem, empty
- a subject of only spaces: one problem, empty
- no Subject line at all: one problem, missing

## PRIMM: len, startswith, removeprefix, strip

My predictions (before running):
1. 3
2. 3
3. True
4. False
5. "Tea time" (no spaces left at start or end)
6. "Hello" (unchanged, nothing to remove)
7. "Tea time" (nothing left at start or end, only "Tea time")
8. True

Real output: 3, 4, True, False, "   Tea time  ", Hello, Tea time, True (6 out of 8 right)

My "why" for the 2 misses:
- Line 2: I didn't count the exclamation mark. "a b!" is a, space, b, ! = 4 characters.
- Line 5: .removeprefix only cut off "Subject:"; the spaces stayed. In line 7, .strip removes the blank spaces.

Modify: print(len("  Tea time  ".strip()))
- My prediction: Tea time
- Real output: 8. Why: .strip() gives "Tea time", then len() counts it: 7 letters + 1 space = 8 (a number, not text).

## Step 5 (Modify)

1. "subject: Tea time" (lowercase s): I expect no problems, and I think the current code will fail this case.
2. "Subject: Tea time " (extra spaces around a short subject): I expect no problems.
- Result: 18 passed, 1 failed. The lowercase case gave ["missing"].
- My reading: line 88 skips it because .startswith("Subject:") only checks capital S, not small s (it gives False).

- My decision: "SUBJECT:" (all capitals) should be allowed, not strict. Fix it with .lower().

## PRIMM: .lower()

My predictions (before running):
1. subject: tea
2. True
3. True
4. tea 50!
- Real output: subject: tea, True, True, tea 50! (4 out of 4 right)

Line 88 change: if line.lower().startswith("subject:"):
- My prediction: all three (Subject:, subject:, SUBJECT:) pass because .lower() turns all of them into "subject:". The or part can be removed.
- Real result: 20 passed. Right on both.

## Step 6: check the other 4 rules + the check command (tests first)

My cases and answers (before any code):
- Preview: 90 characters or fewer passes; more than 90 characters fails.
- Greeting: containing {{first_name}} passes; missing it fails.
- One link: 1 link passes; 0 links or 2+ links fails.
- Footer: having the required footer passes; missing it fails.
- Multiple problems: an issue with two problems at once (missing greeting and missing link) reports both, not just the first.
- `uv run mailroom.py check <issue file>` prints OK and exits 0 when all rules pass; otherwise one line per problem and exits 1.

## PRIMM: in, count, list +, sys.exit

My predictions (before running):
1. True
2. False
3. 2
4. 0
5. ["no link", "missing footer"]
6. ["missing greeting"]
7. No
8. 1
- Real output: True, False, 2, 0, ['no link', 'missing footer'], ['missing greeting'], "done!" did not print, echo $? showed 1. 8 out of 8 right (Python prints lists with ' quotes, same meaning).

## Step 6 extras: 3 more cases
- Empty preview ("Preview:" with nothing after it): one problem, preview empty
- Missing preview (no Preview line at all): one problem, preview missing
- Only one footer line (the "You're getting this because" line, no Unsubscribe line): one problem, missing footer

## Step 6 Modify: line numbers in the check command

My decisions:
1. Format: `line 2: preview too long`
2. Problems about something missing (subject missing, preview missing, missing greeting, no link, missing footer): no number at all, just the words.
   Problems on a real line: subject too long/empty and preview too long/empty use that line; too many links uses the line of the second link.
3. Counting starts at line 1 (like an editor).

## PRIMM: str()

My predictions (before running):
1. line 2: preview too long
2. 22
3. 4
4. 3
5. TypeError: can only concatenate str (not "int") to str
- Real output: line 2: preview too long, 22, 4, 3, then TypeError: can only concatenate str (not "int") to str. 5 out of 5 right.

Line numbers in the 4 existing tests (make_issue puts Subject on line 1, Preview on line 2, links on line 6):
- 91-character preview: ["line 2: preview too long"]
- empty preview: ["line 2: preview empty"]
- two links on one line: ["line 6: too many links"]
- missing ones stay the same, no number: "preview missing", "missing greeting", "no link", "missing footer"

## Step 7: how long is an emoji subject?

My prediction for "👍🏽 Thanks for joining" (before running):
- Visual characters: 22
- Python's len(): 22

## Step 7: swap our 2 emoji tests for the tutor's one

My prediction (before running uv run pytest):
1. 40 passed, 0 failed (kyunke pehle 41 the, 2 emoji tests hate aur 1 naya test laga).
2. Yeh naya test pass hoga kyunke len() se is subject ki length 51 banti hai aur check_subject pehle se len() use karta hai.
- Real output: 40 passed, 0 failed; the new test passed. 2 out of 2 right.

## PRIMM: package and module (tiny tea example)

My predictions (before running):
1. 3
2. value error
3. module not found
- Real output: 3, then ImportError: cannot import name 'count_cups' from 'tea' (tea\__init__.py),
  then ImportError: cannot import name 'count_mugs' from 'tea.cups' (tea\cups.py). 1 out of 3 right.

My "why":
1. In Error 2, Python looked inside `tea/__init__.py`, and in Error 3, it looked inside `tea/cups.py` (both files are listed in the brackets).
2. `ModuleNotFoundError` happens when the package or module (folder or file) name itself is wrong and Python cannot find the file at all—here, Python found the files, but the function names didn't exist inside them, which is why it raised an `ImportError`.

### Modify: `from tea.mugs import count_cups` (tea/mugs.py does not exist)

My prediction (before running):
1. It will crash because the file `tea/mugs.py` does not exist.
2. The error type on the last line will be `ModuleNotFoundError`.
3. The error message will say `'tea.mugs'` (`ModuleNotFoundError: No module named 'tea.mugs'`).
- Real output: `ModuleNotFoundError: No module named 'tea.mugs'` (line 1 of try_4.py). 3 out of 3 right.

## Step 8: move mailroom.py into src/mailroom/

My prediction (before running):
- When mailroom.py moves into src/mailroom/, all tests in test_mailroom.py will fail with ModuleNotFoundError because they still try to import from the old top-level mailroom module instead of src/mailroom/.
- Real output with the OLD imports (`from mailroom import read_subscribers, ...`): pytest stopped while collecting, no test ran:
  `ImportError: cannot import name 'read_subscribers' from 'mailroom' (...\src\mailroom\__init__.py)`.
  Not ModuleNotFoundError: the package `mailroom` WAS found (its `__init__.py`), but `read_subscribers` is not inside it.
- Real output with the NEW imports (`from mailroom.subscribers import ...`): 40 passed, 0 failed.

## Step 8 Modify: move next_send into its own module

My prediction (before running):
1. The new module is called `dates.py` (`src/mailroom/dates.py`).
2. After moving `next_send` out of `subscribers.py`, the tests for `next_send` will break with an
   `ImportError` because they still try to import `next_send` from `mailroom.subscribers`.
- Real output with the OLD imports: pytest stopped while collecting, 0 tests ran:
  `ImportError: cannot import name 'next_send' from 'mailroom.subscribers'` (test_mailroom.py, line 7).
  Error type right; but not only the next_send tests broke: the import is at the top of the file, so no test ran at all.
- Real output with the NEW imports (`from mailroom.dates import next_send`, in the tests and in commands.py): 42 passed, 0 failed.

## Step 10: a subscriber is a thing (Subscriber dataclass, Issue class)

Question: what will `print(subscriber)` show for Ayesha's row, once it is a `@dataclass` `Subscriber`?

My prediction (before running):
- Ab print(subscriber) chalega, toh dictionary ki curly brackets {...} khatam ho jayengi. Us ki jagah shuru mein
  class ka naam Subscriber likha aayega aur round brackets (...) ke andar fields aur unki values dikhengi, jaise:
  `Subscriber(email='...', first_name='...', ...)`
- Real output: `Subscriber(first_name='Ayesha', last_name='Khan', email='ayesha.khan@example.com', group='tea-curious', joined_on='2026-09-14', consent='waitlist form')`
  Right: the class name, round brackets, and `field='value'`. The fields come in the order the dataclass lists them
  (the CSV's column order), so `first_name` comes first, not `email`.

### New piece: `.replace()` (PRIMM before using it in personalize)

Code: `print("Hi {{first_name}}, bye {{first_name}}!".replace("{{first_name}}", "Ayesha"))`
My prediction (before running): it prints Ayesha instead of first_name.
- Real output: `Hi Ayesha, bye Ayesha!` Right. Both {{first_name}} were replaced, and the {{ }} went too.

### Tutor-style example: a tiny `@dataclass` Subscriber (first_name, email, group)

My prediction (before running): 1. `Ayesha` 2. `gift-buyers` 3. `Subscriber(first_name='Ayesha', email='ayesha.khan@example.com', group='tea-curious')` 4. `true`
- Real output: `Ayesha`, `gift-buyers`, `Subscriber(first_name='Ayesha', email='ayesha.khan@example.com', group='tea-curious')`, `True`.
  4 out of 4 right (Python writes `True` with a capital T). `==` on two dataclass objects compares every field.

### Tutor-style example: a tiny `Issue` class (`__init__`, `self`, a method, `@property`)

My prediction (before running): 1. `Tea time` 2. `8` 3. `Subject: Tea time` / `Hi Ayesha!` 4. `Subject: Tea time` / `Hi {{first_name}}!`
- Real output: exactly that. 4 out of 4 right. `greet` gave back a new text; `issue.text` itself did not change.

## Step 11: Marketing sent a messy file (data/new-signups.csv through a model)

Question: the model checks each field's shape (email looks like one, group is one of three, a real date,
consent not empty). Which of the 8 rows will it accept?

My prediction (before running):
- Accepted (4): Maria, Sara, Tom, Ines
- Rejected (4): Omar (email missing), Lena (consent missing), Kofi (wrong date), Hana (invalid email)

### Tutor-style example: a tiny Pydantic `Signup` model (EmailStr, Literal, try/except ValidationError)

My prediction (before running): `tea-curious`, then `refused, problems: 1`; "made it" does not print, because
"Gift Buyers" fails the Literal check and jumps straight to the except block.
- Real output: `tea-curious`, `refused, problems: 1`. 3 out of 3 right.
- Real output of `uv run mailroom import data/new-signups.csv`:
  accepted: Maria, Sara, Tom, Ines.
  rejected: Omar (email: ... must have an @-sign), Lena (consent: at least 1 character),
  Kofi (group: Input should be 'tea-curious', 'gift-buyers' or 'daily-drinkers'),
  Hana (joined_on: Input should be a valid date ...).

### Step 11 Modify: accept "Gift Buyers" by turning it into gift-buyers?

My decision: keep refusing (reject Kofi with the reason). I do not want the code guessing or silently fixing messy
input: rejecting with a clear error message ensures bad data never slips in silently and tells marketing exactly what to fix.

## Step 12: What the model let through (Sara at @gmail.com, Tom joined after the run date)

Question: which of the two rules can live inside the model, and which cannot? Why?

My prediction (before any code):
- Model ke andar kaun sa rule ja sakta hai? Sara ka @example.com wala rule (`Field(pattern=...)`), kyunke yeh ek
  fixed shape/pattern rule hai jo kisi bahari data par depend nahi karta.
- Model ke bahar (plain Python code mein) kaun sa rule jayega, aur kyun? Tom ka `joined_on <= run_date` wala rule,
  kyunke run_date bahar se command-line ke zariye aati hai aur har baar badal sakti hai: Pydantic model ke paas
  bahari context nahi hota.

### Tutor-style example: a tiny `Guest` model with `Field(pattern=r"@example\.com$")`

My prediction (before running): `ayesha@example.com`, then `refused: String should match pattern '@example\.com$'`
for `sara.ali@gmail.com`, and the same refusal for `tom@example.com.pk` (because `$` means the text must end right after `.com`).
- Real output: exactly that. 3 out of 3 right.

### Step 12 Modify: a row at @example.org in a copy (Nadia Rahman, /tmp/step12/new-signups-copy.csv)

My prediction (before running): 1. rejected 2. email format wrong and consent is empty 3. yes, only Maria and Ines.
- Real output: `rejected: Nadia (email: String should match pattern '@example\.com$')`; Maria and Ines still the only accepted rows.
- 1 and 3 right. 2 half right: the email reason was right, but consent was filled in ("waitlist form"), and the reason shows
  only the FIRST field the model refused.

## Step 13: One bad row, 999 good ones (lesson 14.6 Errors as design)

### Tutor-style examples (parcel clerk)

1. `raise ValueError(...)` in `check_weight(-40)`: I predicted `250`, then a ValueError stop. Right. But "the next parcel"
   never printed: an uncaught `raise` stops the whole program, so Python never reached that line.
2. `try` / `except ValueError as error`: I predicted "refused" for -40, then the next line prints. Right: real output
   `refused: weight must be zero or more`, `the next parcel`; "parcel accepted" was skipped.
3. Collect every problem in a list: I predicted 2 problems, P-102 weight -40 and P-103 city missing. Right:
   `P-102 weight must be zero or more`, `P-103 city is missing`, `2 problems`.
4. `except ValueError: pass` (a catch that hides the error): I predicted it shows 0 and no error. Right: `weight: 0`,
   `postage: 0 rupees`. The refusal was thrown away and a made-up 0 went out silently.
5. Exit codes: catching `FileNotFoundError` for a missing file, one plain sentence, `sys.exit(2)`. I predicted the sentence,
   no traceback, "read ... lines" never prints, exit code 2. Right: `No file at parcels.csv. Check the name and try again.`, exit code 2.

### Step 13: my first prediction (before any code, and before reading lesson 14.6)

Question: sort these five into "stop everything" and "report and carry on".
- The file does not exist → Stop everything: Without a file, there is nothing to read or check at all.
- The file has the wrong columns → Stop everything: If the columns don't match what we expect, the whole file structure
  is wrong, so checking row by row makes no sense.
- One row has a bad date → Report and carry on: Only that single row is broken; we should record the problem (row and
  field) and keep checking the rest of the rows so the user gets all errors at once.
- One row has a Gmail address → Report and carry on: It's a single-row rule violation, not a broken file. Report it and
  continue checking the remaining rows.
- An issue has two links → Report and carry on: When checking an issue, finding two links shouldn't stop the rest of the
  checks (like footer or greeting); we want to report every problem in the issue at once.

### Step 13 Predict: stop everything (A) or report and carry on (B)?

My prediction (before any code): 1. no file: A. 2. wrong columns: A. 3. a bad date in one row: B.
4. a Gmail address: B. 5. an issue with two links: B.

### Step 13 Investigate and Modify

- Investigate 2: who reads the exit code? Not Mailroom itself: whatever runs it (the terminal, my agent, a scheduled
  job, GitHub checks). With `import ... && send`, exit 1 skipped the send by itself; an all-good file (exit 0) let it run.
- Modify `--strict` (stop at the first problem). My prediction: 4 problems (Omar, Lena, Hana, Sara); Maria accepted; exit code: no idea.
- Real output: `accepted: Maria`, `line 3 Omar: email: ...`, exit code 1. Only ONE problem: --strict stops at the first one,
  so Lena, Kofi, Hana, Sara and Tom are never reported, and their owner has to come back 5 more times.
- My decision: remove `--strict`. Collecting every problem in one report is better for the person who owns the file.

## Part C

### Step 14 Predict: see the send before it happens (before any code)

- Run date in JSON: JSON has no date type, so `run_date` is stored as ISO text: `"2026-12-07"`.
- `{{company_address}}` → `12 Leaf Lane, Portland, OR 97201`.
- `{{unsubscribe_url}}` → `https://kettlebird.example/unsubscribe`.
- When an issue fails `check`: no `outbox/plan.json` is created, and the command exits with an error.

### Step 14 Investigate and Modify

- Investigate 1: in plan.json, the whole file is a list `[ ]` of 24 objects `{ }`; each object is one subscriber's entry,
  and `run_date` is a key inside it. My answer "the date is a real date" was wrong: `"2026-12-07"` is in quotes, so it is
  only text. `\n` is a new line (right). `\u00b7` is the dot `·`, written as a code by `json.dumps`.
- Investigate 2: `json.dumps({"run_date": day})` with a real date. My prediction: line 1 works, line 2 crashes. Right:
  `TypeError: Object of type date is not JSON serializable`.
- Modify `--from-plan`: I edited Ayesha's subject in plan.json to 60 characters. My prediction: Pydantic catches it. Right:
  `entry 1 ayesha.khan@example.com: subject: String should have at most 50 characters`, exit code 1.
  A file can be changed after we wrote it, so JSON from a file goes through a model again.


### Step 15 Predict: send one email (before any code)

- A good email sent to the practice server: status code `200`. The body: I don't know yet.

### Step 15 Run, Investigate and Modify

- Run on my computer: `status code: 200`, an `id`, `status: delivered`. My prediction 200 was right; the body holds the
  new email's `id` (its receipt number).
- Investigate 1: the key goes in the header line (`Authorization: Bearer ...`), never in the address, because addresses are
  written down everywhere (server logs, browser history, screenshots). Right.
- Investigate 2: Python data becomes the JSON body at `json=body`: httpx does the `json.dumps` for us (and `response.json()`
  does the `json.loads`).
- Modify: print when the server says the email was created. My prediction: ISO text. Right: `created at: 2026-12-16T08:26:27.989Z`.
  The `Z` means UTC, so 08:26Z is 1:26 PM in Pakistan. My choice (A): show it exactly as the server wrote it.
- Check (fresh session): 3 out of 3 Pass. It found a gap: `http://localhost:4000@api.resend.com` passed the localhost guard,
  but everything before the `@` is only a user name, so the real server is api.resend.com. My decision: refused.
  Fixed tests-first: an address with an `@` is refused.


### Step 16 Predict: when the server says no (before any code)

1. An email without a subject: `422` (the information is not complete).
2. `GET /emails/does-not-exist`: `404` (not found).
3. The server switched off: no status code at all, the connection is refused.

### Step 16 Break it, Investigate and Modify

- Break it: no subject → `422` `{"statusCode":422,"name":"validation_error","message":"Missing required field: subject"}`;
  `GET /emails/does-not-exist` → `404` `{"statusCode":404,"name":"not_found","message":"Email not found"}`;
  server stopped → no status code at all: `httpx.ConnectError: [WinError 10061] ... actively refused it` (a traceback).
  All 3 predictions right.
- Investigate 1: the error body has three fields; Mailroom shows only `message` (for people), and for a 404 its own
  sentence that names the unknown id.
- Investigate 2: a 422 is never retried: the same request gets the same answer. Retry only helps when the server may
  get better soon (429, 503).
- Modify: a 401 from the real service cannot happen (the localhost guard stops the request first). If a 401 ever comes,
  my choice (B): our own sentence `The key was refused (401). Check RESEND_API_KEY.`


### Step 17 (Twenty-four at once, five at a time): Predict

With `--latency 0.3` (a 0.3-second wait before each request):
- (a) 24 emails one by one: **7.2 seconds** (24 × 0.3)
- (b) five at a time: **1.5 seconds** (24 emails = 5 rounds of up to 5, 5 × 0.3)

### Step 17: Run (on my PC)

- one by one: `sent 24 of 24 emails in 16.7 seconds, 1 at a time` (I predicted 7.2)
- five at a time: `sent 24 of 24 emails in 4.4 seconds, 5 at a time` (I predicted 1.5)
- Five at a time was about 3.8 times faster. Both are slower than 0.3 × 24, because each request also takes its own time
  (about 0.4 s on my PC, about 0.03 s on Claude's cloud server: 7.9 s and 2.0 s there).

### Step 17: Investigate

- Q1 (what does the program do while it waits at `await`?): "it does other work at the same time". Right: while one
  send waits, the others that are inside a window carry on (their waits overlap).
- Q2 (no limit, 10,000 subscribers?): "the server crashes or blocks us". Right: 10,000 requests at once; a real service
  answers 429 (too many) or refuses us. The limit (`Semaphore(5)`) keeps at most 5 going at a time.

### Step 17: Modify (predict first)

- `--at-once 1`: I predict **0.4 seconds**
- `--at-once 24`: I predict **9.6 seconds**
- Run: `--at-once 1` → **16.0 s** (one by one, the same as without --at-once); `--at-once 24` → **1.6 s** (one round).
- My two answers were swapped: 1 window = 24 rounds (slowest); 24 windows = all 24 in ONE round (fastest), about the time
  of one email plus a little. More windows = fewer rounds. (But no limit is unsafe on a real server: 429.)

### Step 18 (The vendor's own library): Predict

- (a) If the server does not answer, will the SDK try again by itself? **No, it will not retry.**
- (b) How long will it wait for an answer? **30 seconds.**
- Result (from the SDK's own source): (a) right, no retry anywhere (one `requests.request` call; "Max retries exceeded" in
  its error is urllib3's wording, with 0 retries); (b) right, `timeout: int = 30` in `resend/http_client_requests.py:13`.
- Found: without RESEND_API_URL the SDK goes to the REAL https://api.resend.com, so our localhost guard runs before it.

### Step 18: Investigate

- Q1 (without the key, how could a retry send twice?): I had no idea at first. Explained: the server sends the email,
  but its answer is lost on the way; Mailroom thinks it failed and retries; the server sends it again. With the key, the
  server sees the same key in its notebook and does not send it again.
- Q2 (httpx or the SDK?): **httpx**. Our retry, key, deadline and guards are our own code, proved by tests; the SDK never
  retries, waits 30 s, and without RESEND_API_URL would go to the real service. The SDK file stays for comparison only.

## Step 19: Your first pull request

My prediction: the new `mailroom report` command will touch `commands.py` and `checks.py` (and their tests).

### Step 19: Investigate

- Q1 (my list vs the pull request's files): my prediction was `commands.py` and `checks.py`. On "Files changed" I found
  `commands.py`, `AGENTS.md` and `test_mailroom.py`. The PR really has 5 files: `AGENTS.md`, `notes/predictions.md`,
  `src/mailroom/commands.py`, `src/mailroom/report.py` (new) and `test_mailroom.py`. `checks.py` did NOT change.
  Missed: `report.py`, the new module (a new job gets a new module), and `notes/predictions.md`.
- Q2 (commit vs pull request): "a commit saves the work; a pull request presents the work to be checked". Right.
  A commit is one saved copy on a branch; a pull request is the whole branch (here 3 commits) offered to master,
  one place to read every change before it is merged. My question: who checks it? Now: me (I read "Files changed"
  and only I say merge). Coming in Part D: real evidence in the PR (Step 20), checks GitHub runs by itself (Step 21),
  and a fresh-context reviewer (Step 19 Check, lesson 15.4).

### Step 19: Check (fresh session, 2026-12-18)

| Test | Result | What was found |
| --- | --- | --- |
| 1. Pull requests listed | Pass | 5, all merged. The report is PR 4, its follow-up PR 5 |
| 2. Description says what, why and how tested | Pass | PR 4 has all three; failing tests first, then 95 passing, plus a practice-server run; it said a failure report was not tested, PR 5 covered it |
| 3. Change came in through the merge | Pass (on GitHub) | Merge commits 6745564 (PR 4) and f47eb48 (PR 5); no report commit went straight to master |

Found: the lab says `main`, this repo uses `master`; my local master was 8 commits behind GitHub (`git pull --ff-only`).

- Q1 (why a PR, when the tests already passed?): "so someone can review the change before it reaches master". Right:
  tests only prove the cases you thought of; a reader can see what is missing.
- Q2 (how does the PR description help someone fixing it in three months?): "it tells them why the change was made".
  Right: the code shows what it does now, not what was meant; "how it was tested" shows what was already checked.
- In short: a pull request gives a review before the merge, and a record after it.

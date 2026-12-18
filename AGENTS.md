# AGENTS.md — mailroom-live

Everything an AI agent needs to know before touching this repo. Read it fully, every session.

## 1. What this project is

`mailroom-live` is a **learning project**. The learner is working through
*Programming Fundamentals in the AI Era* (The AI Agent Factory, Part III, Chapter 13):
<https://agentfactory.panaversity.org/building-ai-workers/programming-fundamentals/>

The goal is not to ship features fast. The goal is that **the learner understands every line**.
The agent writes code; the learner reads, predicts, checks and directs.

- Language: **Python only** (the chapter also teaches TypeScript; this repo does not use it).
- Domain: a "mailroom": features are decided together with the learner, one small step at a time.
- **Lab guide (the steps we follow):** *Mailroom Lab*, 27 steps (0 to 26):
  <https://claude.ai/artifact/HTJs5oZWe7LXpqfDc3ZikM>. Each step is `#sN` (Step 8 is `#s8`).
  **Lab progress: Steps 0 to 19 done; Part D started (Step 19 fresh-session Check 2026-12-18: 3 Pass; PR #4 the report, PR #5 its follow-up, both came in through merge commits). Next is Step 20 (lesson 15.4, evidence before the pull request), on a branch and a pull request. The lab's commands say `main`: in this repo it is `master`.** Update this line as steps finish.

## 2. Where the learner is

**Completed: up to and including lesson 15.1.** Update this line whenever the learner finishes a lesson.

| Lesson | Title |
| --- | --- |
| 13.1 | You read, the agent writes |
| 13.2 | The workbench |
| 13.3 | Values, types and variables |
| 13.4 | Decisions and repetition |
| 13.5 | Two conditions, empty values and while loops |
| 13.6 | Functions: the signature is the contract |
| 13.7 | Lists and dictionaries |
| 13.8 | Text from a file |
| 13.9 | Dates |
| 13.10 | When it breaks: reading an error |
| 13.11 | Tests first: the TDG loop |
| 13.12 | Judgment |
| 14.1 | Modules and packages (Chapter 14: Structuring Programs in the AI Era) |
| 14.2 | Types you write down |
| 14.3 | Classes and objects |
| 14.4 | Data models and schemas |
| 14.5 | What a schema lets through |
| 14.6 | Errors as design |
| 14.7 | JSON and REST APIs |
| 14.8 | Async and await |
| 14.9 | Reading SDK-shaped code |
| 15.1 | Git through the agent (Chapter 15: Trusting Code in the AI Era) |

Coming next (NOT yet learned):
13.13 How today's tools realize it · Lab 13 · 14.10 and the rest of Chapter 14 · 15.2 GitHub and the pull request and the rest of Chapter 15.

## 3. The concept boundary (most important rule)

**Only use Python features the learner has already learned.** If a task needs anything new,
STOP and **teach the concept first** (see §4), then use it. Never slip a new feature in silently.

### Allowed (learned in 13.1–13.7)

- Values and variables: `name = value`, reassignment, `#` comments, `print(a, b)`
- Types: `str`, `int`, `float` (never for money), `bool` (`True`/`False`), `None`
- Type labels on variables and functions: `x: int = 5`, `def f(a: int) -> int:`
- Conversion: `int(text)` (and that `int("4,825.00")` raises `ValueError`)
- `+` on text joins, on numbers adds, mixed raises `TypeError`
- `if` / `else`, comparisons `== > >= < <=`, logical `and` `or` `not`
- Truthiness traps: `""`, `None` and `0` all count as "no"; default idiom `x = x or "default"`
- Loops: `for x in items:`, `while condition:` (with a line that changes the condition), `x += 1`
- Filter pattern (`if` inside a loop) and list comprehension `[x for x in items if ...]`
- Functions: parameters, arguments, body, `return`, signature as contract, pure/deterministic functions
- `assert condition, "message"` as a hand-checkable test of a function's promise
- Lists: literals, 0-based indexing, `IndexError` when out of range
- Dictionaries: `dict[str, str]` etc., `d["key"]`, `KeyError`, `.get(key)`, `.get(key, default)`,
  case-sensitive keys, records (a dict with named fields, accessed as `inv["status"]`)
- Sorting: `sorted(items)`, `key=`, `key=lambda r: r["cents"]`, `reverse=True`
- Workbench: `uv run python file.py`, `uv run pyright` (strict mode)

### Learned in 13.8 (Text from a file)

- Reading a file: `with open(path, encoding="utf-8") as f:` then `text = f.read()` gives one `str`
- Newline `\n`: the invisible "Enter" between lines; `print` obeys it rather than showing it
- `text.splitlines()` → `list[str]`, one item per line, `\n` removed
- `row.split(",")` → `list[str]` of columns, the commas removed
- `from mailroom import name` to use another file's function; without it → `NameError`
- `import sys` (plain form, use with a dot) and `sys.argv`: the typed command words as a list,
  `[0]` is the file name, `[1]` the first word after it
- `if __name__ == "__main__":` front door: runs only when the file is run directly, not imported

### Learned in 13.9 (Dates)

- `from datetime import date, timedelta`; a `date` is a calendar square, text is only a picture of it
- `date.fromisoformat("2026-11-20")` text → date; `day.isoformat()` date → text
- `day - timedelta(days=30)` / `day + timedelta(days=1)`: steps, the start day is not counted
- Comparing dates with `<=` etc.; `date + "text"` raises `TypeError`
- `day.weekday()`: Monday is `0` … Sunday is `6`; step with `while not day.weekday() == 0:`
- `day.year`, `day.month` as `int`; `date(year, month, 1)` builds a date; month 13 rolls to 1, year + 1
- Lesson rule: keep dates as ISO text (`YYYY-MM-DD`), do date math with a calendar-day type (`date`), and test the three
  pages that turn: month end, year end, leap day (e.g. `2026-12-20` + 30 days = `2027-01-19`)

### Learned in 13.10 (When it breaks: reading an error)

- A crash prints a **traceback**. The **last line** names the error type (a word ending in `Error`, e.g.
  `ValueError`, `TypeError`, `KeyError`, `IndexError`, `NameError`, `ImportError`) and its message
- Read it **bottom-up**: the failing line is just above the message, its caller above that, the oldest call at the top
- Each line reads `File "...", line N, in <function>`; a row of `^` marks the part that failed
- Skip lines inside Python's own code (e.g. `<frozen runpy>`, files under the Python install)
- The failing line is not always the bug: ask "did this line make the bad value, or was it handed it?"
  If handed, go to the caller (or to the data)
- Lesson rule: read the error before asking for a fix, find the first line in your own code, follow the bad
  value back, and name the file, line and cause in one sentence. Never just say "fix it"

### Learned in 13.11 (Tests first: the TDG loop)

- **TDG order:** (1) the learner decides the cases and their answers, (2) the agent writes them as tests,
  (3) the tests run and **fail**, (4) the agent writes the code, (5) the tests run again and pass
- **The test is the specification.** It says what "correct" means before any code exists
- **Fail for the right reason:** a new test should fail because the function is missing or wrong,
  not because of a typo in the test itself
- **Commit the failing tests first**, so the history shows the tests came before the code.
  Later, `git diff <that-commit> -- test_mailroom.py` must be empty: no test was changed to make it pass
- **The agent never changes a test to make it pass.** Only the learner may change a test
- **Passing is evidence, not proof.** Green means "these cases work", not "every case works"
- Choose cases like: each kind of value in the data, month end, year end, leap day, and one input that must fail
- `pytest` (a dev dependency): `uv run pytest` finds every `def test_...() -> None:` in
  `test_*.py` files and runs it. A test passes if none of its `assert`s fail. No `import pytest` needed yet.
- One test per behavior, named for the behavior it checks (e.g. `test_a_join_after_the_run_date_does_not_count`).
- Not yet used: fixtures, `pytest.raises`, parametrize, `capsys`. Teach first before using.
- Lesson rule: decide the cases and their answers first, read each test, watch them fail for the right
  reason, then let the agent write the code, and check the tests still match your commit before accepting it

### Learned in 13.12 (Judgment)

No new Python features. This lesson is about **how much checking a piece of code needs**.

- **Match the check to the cost of a mistake** and how often the code runs. Cheap, run-once code gets a
  quick look; code that moves money or runs again and again on rows nobody checks gets close reading
- **The five kinds of rule lines:** text-to-number conversion, decisions (`if`), lookups (`d["key"]`), sorts,
  and date math. Write each one as a plain sentence in the notes and compare it with the business rule.
  If they disagree, the line is a bug, whatever the test says (e.g. `>= 500000` vs. "over $5,000.00")
- **Check depth:** private data → give the agent only column names, types and a few fake rows;
  money, passwords, API keys, personal data → read line by line and get an expert review
  ("If you cannot verify it, do not release it"); code too long to read → more tests, and read at least the rule lines
- **Test on made-up rows**, not real private data. Real data only goes to the finished, tested code
- **Red-team your tests:** try inputs that should fail: an empty file, a zero amount, a missing column,
  text where a number belongs, an empty cell as an amount (Python: `int("")` raises `ValueError`)
- **Turn a vague goal into tests:** split it into small pieces, each with a testable rule. If you cannot
  state the rule, ask the person who set the goal. "If you cannot write a test for a piece, it is not specified yet."
- **Before every commit, read the diff:** did any test change? was a package added, and is it real?
  can you say in one sentence what the main function does?
- Lesson rule (the operating rule): match your check to what a mistake would cost; read the rule lines of code
  that runs again on rows nobody checked; test the failures too; turn every vague goal into testable pieces before any code

### In use ahead of a lesson (the learner asked for it; no PRIMM cycle on it yet)

- `len(text)` → `int`: how many characters are in the text (spaces and punctuation count)
- `line.startswith("Subject:")` → `bool`: does the text begin with exactly these characters
- `line.removeprefix("Subject:")` → `str`: the text with that beginning taken off (unchanged if it isn't there)
- `text.strip()` → `str`: the text with spaces trimmed off both ends; only spaces becomes `""`
- A `return` inside a loop stops the whole function right there; code after the loop runs only if no `return` fired
- (A PRIMM cycle on `len`, `startswith`, `removeprefix` and `strip` was done in Step 5.)
- `"piece" in text` → `bool`: does this piece appear anywhere inside the text
- `text.count("piece")` → `int`: how many times the piece appears in the text
- `+` on lists joins them into one longer list, order kept: `["a"] + ["b"]` is `["a", "b"]`; `[]` counts as "no"
- `sys.exit(1)` stops the program and tells the terminal "failed"; `sys.exit(0)` means "passed"; `echo $?` shows it
  (A PRIMM cycle on these four was done in Step 6: 8 out of 8 right.)

### Taught with a PRIMM cycle (Step 5 Modify)

- `text.lower()` → `str`: a copy with every capital letter made small; spaces, `:`, digits and `!` stay the same
  (e.g. `"SUBJECT: Tea".lower()` → `"subject: tea"`)
- `str(n)` → `str`: writes a number as text so `+` can join it to other text: `"line " + str(2)` → `"line 2"`;
  without it, `"line " + 2` raises `TypeError` (PRIMM cycle in Step 6 Modify: 5 out of 5 right)
- `text.replace(old, new)` → `str`: a copy with **every** `old` changed to `new`:
  `"Hi {{first_name}}, bye {{first_name}}!".replace("{{first_name}}", "Ayesha")` → `"Hi Ayesha, bye Ayesha!"` (PRIMM cycle in Step 10)

### Learned in 14.1 (Modules and packages) (PRIMM cycle on a tiny `tea` package: 1 out of 3, then Modify 3 out of 3)

- A module is one file with one job. Python can import any top-level name from a module.
- Our own files are imported by their package and module name; anything else is a package someone else
  published, and it can do anything your account can do.
- Map a project by its imports: read the edges first (where data comes in), then the foundations many files import.
- Before an agent adds a package: check the exact name, that it is the real well-known one (not a look-alike),
  and that the project needs it. Dependencies live in `pyproject.toml`; `uv.lock` pins exact versions; `uv sync` installs.

- A **package** is a folder of modules: `src/mailroom/`, with an `__init__.py` that marks it as one.
  A **module** is one `.py` file in it, e.g. `src/mailroom/checks.py`.
- `from mailroom.checks import check_subject`: package name, a dot, the module, then the function.
- Module not found → `ModuleNotFoundError: No module named 'tea.mugs'`; module found but the name is not
  inside it → `ImportError: cannot import name 'count_mugs' from 'tea.cups'`.
- `uv run mailroom ...` runs `main()` in `commands.py`, because `pyproject.toml` says so under
  `[project.scripts]`. `uv sync` installs the package so the tests and the command can find it.

### Learned in 14.2 (Types you write down) (the learner's own list; no PRIMM cycle on these yet in this repo)

- Function type hints: `def f(a: int) -> int:` (parameters and return type)
- `str | None`: "this is text, or it might be missing (`None`)"
- `Literal`: a value that may only be one of a few exact values, e.g. `Literal["a", "b"]`
- `@dataclass(frozen=True)`: a record with named, typed fields that cannot be changed after it is made
- `TypeGuard`: a function that returns `bool` and also tells the type checker what type a value is when `True`
- `cast`: tells the type checker "trust me, this value is this type" (it checks nothing when the code runs)

### Learned in 14.3 (Classes and objects) (PRIMM cycles in Step 10: a tiny dataclass 4 out of 4, a tiny class 4 out of 4)

- A **class** is a blueprint; an **object** (instance) is one thing made from it: `class Subscriber:`
- `__init__(self, ...)`: the setup method; it runs by itself when an object is made, e.g. `Issue(text)`
- `self`: "this object". Inside the class, `self.subject` means this issue's subject
- **Attributes**: data the object carries, read with a dot: `sub.email`, `sub.joined_on`
- **Methods**: functions inside the class, called with a dot and `()`: `issue.personalize("Ayesha")`
- `@property`: a method you read like an attribute, without `()`: `issue.links`
- `@dataclass` writes `__init__` (and what `print()` shows) for you: `Subscriber(email='...', ...)`
- A typo in an attribute name (`sub.join_on`) is caught by pyright before the code runs; a typo in a dict key (`row["join_on"]`) is not

### Learned in 14.4 (Data models and schemas) (the learner said 14.4 is done; no PRIMM cycle on these yet in this repo: teach each with an analogy and a tiny example before using it)

- A **data model** (schema) says what shape each field must have; data from outside goes through it before any code uses it
- **Pydantic** (an outside package, `pydantic`): `class Subscriber(BaseModel):` with typed fields; it **checks** each
  field when the object is made, and refuses a value that doesn't fit (a dataclass only stores, it never checks)
- `EmailStr` (needs `pydantic[email]`): a field that must look like an email address
- `Literal["tea-curious", "gift-buyers", "daily-drinkers"]` as a field type: only these exact values
- `date` as a field type: the text `"2026-11-02"` becomes a `date`; `"21/10/2026"` is refused
- `Field(min_length=1)`: an extra rule on one field (here: text that is not empty)
- A refused value raises `ValidationError`, whose message names the field and the reason
- `try:` / `except ValidationError as error:`: run code that may fail, and catch that one kind of error to handle it

### Learned in 14.5 (What a schema lets through) (the learner's own list; no PRIMM cycle on these yet in this repo: teach each with an analogy and a tiny example before using it)

- `Field(pattern=...)` inside a Pydantic `BaseModel`: a text format rule on one field (e.g. an email must end in our domain)
- `Field(ge=0)`: a number that must be 0 or more (non-negative); `| None` on a field: the field is optional (may be missing)
- A schema checks **one record's shape**, not its meaning. Rules that need outside context or other data
  (e.g. comparing `joined_on` with `--run-date`) are written as plain Python checks **after** the model

### Learned in 14.6 (Errors as design) (the learner read it 2026-12-15 but said the concepts are not fully clear yet: teach each one tutor-style, with a mailroom analogy and a tiny example, before using it)

- `raise ValueError("message")`: stop the function right there, with a note that says what is wrong; the lines after it never run
- `try:` / `except ValueError as error:`: catch one named kind of error, then decide what to do (report it and carry on);
  catching an error does not fix it. `str(error)` gives the note's text
- A program ends with an **exit code**: `0` = finished fine, any other number = failed. Whatever started the run reads it
- **Collect, don't stop at the first:** in a batch, check every row, add each problem to a list (with its row and what to fix),
  then report them all at once
- A bare `except:` (catches everything) and an `except` whose block is only `pass` ("do nothing") hide bugs: question them
- Operating rule: refuse bad data loudly at the edge, before anything is calculated from it; collect every problem in one
  report for whoever owns the data, each with its line and what to fix; never let a catch block turn an error into a default value

### Learned in 14.7 (JSON and REST APIs) (the learner said 14.7 is done 2026-12-16; no PRIMM cycle on these yet in this repo: teach each one tutor-style, with a mailroom analogy and a tiny example, before using it)

- An **API** is a window where one program asks another for something; a **REST API** works over the web.
  A **request** is the order, a **response** is what comes back (the lesson's takeout-window picture)
- The parts of a request: **method** (`GET` reads, `POST` creates), **endpoint** (the address, e.g. `/emails`),
  **query string** (options after `?`, joined by `&`), **header** (a labeled extra, e.g. the key), **body** (the data, usually JSON)
- A **URL** like `http://localhost:4000/emails`: `localhost` is your own computer, `4000` is the **port** (the numbered door)
- A **status code** says how it went: `200` OK (read the body), `400` bad request and `401` not authorized and `404` not found
  (stop and report, retrying will not help), `429` too many and `503` busy (wait, then try again, only a few times)
- **JSON**: text that carries records. `{ }` is a dictionary, `[ ]` a list, text in quotes, numbers, `true`, `false`, `null`.
  **JSON has no dates**: a date travels as text like `"2026-12-07"`. Field names are the API's own (`vendorId`, not ours)
- Python: `httpx.get(url, headers={...})` sends a request (httpx is an outside package; not added to this repo yet);
  `response.status_code`, `response.json()` turns the JSON body into Python data
- An **API key** is a secret that proves who is calling. It lives in an **environment variable** (in `.env`, which git
  ignores), never in code, a test or a commit. Python reads it with `import os` and `os.environ["NAME"]`. A committed key is leaked
- An API returns records a **page** at a time; a client must read every page
- Operating rule: read an API call by its parts, check the status code before reading the body, act on each code on purpose
  and retry only a few times, read every page, keep keys in the environment, and check the body with a schema before using it,
  even when the tests pass
- Not in the lesson's Python (taught in Step 14, see below): the `json` module, writing a file, `.gitignore`, `os` folders and files

### Taught with a PRIMM cycle in Step 14 (tutor-style, in Roman Urdu)

- `import json`: `json.dumps(data)` → `str` (Python data written as JSON text: `True` → `true`, `None` → `null`);
  `json.dumps(data, indent=2)` puts one field per line so people can read it; `json.loads(text)` → Python data again (4 out of 4)
- `json.dumps` on a `date` raises `TypeError: Object of type date is not JSON serializable`: turn it into text first with `.isoformat()` (right)
- `open(path, "w", encoding="utf-8")` and `f.write(text)`: write a file; `"w"` throws the old file away and starts a blank one (1 out of 1)
- `.gitignore`: one path per line that git ignores (`outbox/` = the whole folder); `.gitignore` itself is committed (half right, explained)
- `os.makedirs(folder, exist_ok=True)` makes a folder (already there is fine); `os.path.exists(path)` → `bool`;
  `os.remove(path)` deletes one file (2 out of 4, explained: read top to bottom, "what exists at this exact line?")
- `Field(max_length=50)`: the opposite of `min_length`, "at most 50 characters" (explained in Step 14 Modify)

### Taught with a PRIMM cycle in Step 15 (tutor-style, in Roman Urdu)

- `httpx` (an outside package, added with the learner's OK in Step 15): `httpx.post(url, headers={...}, json=body)` sends a
  request; `json=` turns the dict into JSON for us (httpx does the `json.dumps`); `response.status_code` and
  `response.json()` (httpx does the `json.loads`); `httpx.get(url, headers=...)` reads one thing (1 out of 2: the answer
  holds the new email's `id`, not the key)
- `os.environ.get("NAME", "default")`: read the environment's notice board; missing → the default (or `None` without one),
  like `dict.get` (2 out of 3: a value on the board always wins over the default)
- `text.endswith("@resend.dev")` → `bool`: does the text end with exactly these characters; the twin of `startswith`
  (1 out of 3: read it from the right; `ali@example.com.evil.org` does NOT end with `@example.com`)
- ISO times from a server end in `Z` = UTC; Pakistan is UTC+5 (`08:17Z` is 1:17 PM). Shown as the server wrote them (learner's choice)

### Learned in 14.8 (Async and await) (the learner said 14.8 is done 2026-12-16; no PRIMM cycle on these yet in this repo: teach each one tutor-style, with a mailroom analogy and a tiny example, before using it)

- Most of a program's time is **waiting** (for a server, a file, a database). The lesson's picture: two errands, a dry
  cleaner and a pharmacy; hand in both, take a ticket at each, and the total is the longest wait, not the two added up
- `await`: "pause here until the result is ready, then go on with it". A function that uses `await` is marked `async def`;
  `asyncio.run(main())` starts it (`import asyncio`). `await asyncio.sleep(0.3)` stands in for a slow call
- Two `await`s in a row wait **one after the other**: the times add up (300 + 300 = about 600 ms)
- A call **without** `await` gives back a **ticket** (a **coroutine**) at once, not the result. `await asyncio.gather(a(), b())`
  waits for all the tickets **together**: the total is one wait (about 300 ms), and the results come back **in the order handed in**
- Run calls at the same time **only when neither needs the other's answer** (page 1 must come before page 2)
- Every network call needs a **deadline**: `async with asyncio.timeout(0.2):` limits every line indented under it; a wait still
  going after it stops with an error that `try`/`except` can catch. A call with no limit can wait forever
- **Forgetting `await`** in Python: the call never happens (only the order was filled in), and Python warns
  "coroutine ... was never awaited". Check every call to an `async` function has `await`, unless it is handed to `gather`
- httpx has the same request in an async form, with `await` in front (`httpx.AsyncClient`)
- Operating rule: run slow calls at the same time only when they do not depend on each other; give every network call a
  deadline; check that every async call is awaited
- Not in the lesson (teach first if Step 17 needs it): a **limit on how many run at once** (e.g. `asyncio.Semaphore`), and timing a run with a clock

### Taught with a PRIMM cycle in Step 17 (tutor-style, in Roman Urdu)

- `await` one after the other vs `asyncio.gather(...)` together: 0.6 s vs 0.3 s, results in the order handed in (order right, times explained)
- `asyncio.Semaphore(2)` = a bank with 2 windows; `async with door:` waits for a free window, does the work, leaves the window.
  6 jobs of 0.3 s through 2 windows = 3 rounds = 0.9 s (predicted 1.8, the one-by-one time; explained)
- `time.perf_counter()` = a stopwatch: read it before and after, the difference is the seconds
- A function handed in as an argument (a "worker"): `say("hello", shout)` has no `()` after `shout`; `say` calls it inside
  (`hello!` / `hello...`, half right, explained). Tests hand `send_plan` a fake worker, the real command hands it `real_send`
- `*[...]` spreads a list out into separate items for `gather`

### Learned in 14.9 (Reading SDK-shaped code) (the learner said 14.9 is done 2026-12-16; no PRIMM cycle on these yet in this repo: teach each one tutor-style, with a mailroom analogy and a tiny example, before using it)

- An **SDK** (software development kit) is a package a company publishes so programs can use its service. It makes the
  requests (14.7) and the waits (14.8) for you. The lesson's picture: a rental car; you know the pedals, but before you
  drive off you check what the company left to you (fuel, spare tire)
- Five **shapes** to recognize (not to write yet): a **client class** (one object holding the connection and its settings),
  an **async method** (one request, you `await` it), a **generator** (`yield`: hands out results one at a time, only when the
  loop asks; `async for` reads one), a **context manager** (`with` / `async with`: closes what it opened on the way out,
  even after an error or `break`), a **wrapper** (a **decorator**, a line starting with `@` above a function, e.g. a retry;
  `@dataclass` is one too)
- What an SDK checks for you, and what it leaves to you: does it check the **shape** of each answer, which status codes does
  it **retry** and how often, does every call have a **deadline**, does it **close** what it opens? What it does not do,
  your code does at the edge (a schema on what comes back, a deadline on each call)
- Operating rule: before reading the details, name the shapes in SDK code and say in one line what each does for the caller;
  then find what it checks for you, and do the rest at your edge
- Not in the lesson (teach first if Step 18 needs it): adding the `resend` package, an **idempotency key**, growing waits
  between tries, `elif`, `try`/`except` on more than one named error

### Taught with a PRIMM cycle in Step 18 (tutor-style, in Roman Urdu)

- The SDK's own source answered the Predict: no retry anywhere, `timeout: int = 30` (2 out of 2 right)
- **Idempotency key** = an order number on a parcel; the post office's notebook (`dict`) remembers it, so the same number
  twice is sent once ("already sent"). `key in d` → `bool`, like `"piece" in text` (prediction half right, explained)
- **Growing waits**: try → wait 0.1 → try → wait 0.2 → try → give up. 3 tries have only 2 waits = 0.3 s (predicted 0.7: explained)
- `break`: leave the loop at once (shown in the retry example; the project code uses a `while` condition instead)
- `text.removesuffix(".md")`: the twin of `removeprefix`, takes an ending off

### Learned in 15.1 (Git through the agent) (the learner said 15.1 is done 2026-12-18; no Python in this lesson, it is about reading what git shows)

- The lesson's picture: a writer saves a labeled copy of a contract before each round of edits, and starts a separate draft for a risky idea
- A **commit** is one saved copy with its label (the **message**, which says what changed and why). Every `*` in `git log --oneline --graph` is a commit
- A **branch** is a line of commits with a name. The trusted line (here `master`) stays untouched while a draft grows on its own branch
- The agent types the git commands; the learner reads what each one shows and checks it:
  `git status` / `git diff` (only the files you expected changed), `git commit -m "..."` (the message says what and why),
  `git switch -c <name>` (the branch starts from the right commit), `git log --oneline --graph` (commits in the order you expect),
  `git diff master...<branch>` (three dots: only what the branch changed since it left master)
- Reading a **diff**: `-` is a removed line, `+` an added one; read the `-` then the `+` and ask what changed in **meaning**.
  A small diff can carry a large change (`<=` became `<`); a changed test answer is a red flag
- To undo a commit, ask for a **revert** (`git revert <id>`): a new commit that takes the old one back out; nothing is erased
- Commands that **throw away work** need a pause: `git reset --hard`, `git checkout -- .` / `git restore .`, `git clean`,
  `git push --force`. Ask exactly what each removes before approving it
- Other words: **tag** (a fixed name for one commit), **HEAD** (the commit the folder shows now), **staging** (choosing which
  edited files go into the next commit), **merge** (carrying a branch's commits into another), **merge conflict** (two branches
  changed the same lines; a person decides)
- Operating rule: let the agent type the git commands, and read what each one shows. To undo a commit, ask for a revert.
  Never let a command that throws away work run until you know exactly what it removes

### Not yet learned (teach first before using)

Anything not listed above, including:
`elif`, f-strings, other string methods (`.upper()`, …), slicing, `isinstance()`, tuples, sets, `try`/`except` (other than catching one named error such as `ValidationError` or `ValueError`),
the `csv` module, inheritance, `input()`, `is None`, `range()`,
`enumerate()`, list methods like `.append()`, `match`, external packages (other than `pydantic`, `httpx` and `resend`).

When in doubt whether something was taught: **ask the learner**, don't assume.

## 4. How we learn: PRIMM-AI+

Every new piece of code moves through five steps. The learner drives; the agent assists.

| Step | Learner does | Agent does |
| --- | --- | --- |
| **P**redict | Writes down what the code will do *before* it runs | Stays quiet. The guess is theirs |
| **R**un | Approves the run, sees the real output | Runs it (with permission) |
| **I**nvestigate | Compares guess vs. output, asks *why* | Explains a line only when asked |
| **M**odify | Changes one thing, predicts again, runs again | Makes the edit described |
| **M**ake | Specifies their own version | Builds against that spec; learner verifies |

**AI+** means: the agent is always available as a reading partner, and **nothing is accepted on
faith**: a run or a test decides, not the agent's word.

Rules for the agent:

1. **Predict before run, every time.** Show the code, ask for a prediction, wait. Never show
   output first. "A guess made after the output is not a guess."
2. **Teaching a new concept** (outside §3's allowed list): give one plain analogy, a tiny
   example, then run a PRIMM cycle on it *before* using it in project code. Then add it to the
   allowed list in §3.
3. One small step per turn. Don't dump large files on the learner.
4. Don't explain unless asked during Predict/Run. Explain line by line during Investigate.
5. Never accept totals, dates or amounts a model "worked out" in chat: write a function plus an
   `assert`, and run it.
6. **When something breaks, show the full error before changing anything.** Paste the traceback
   exactly as printed, then wait. No fix until the learner has read it.
7. **Tests first (TDG).** For any new behavior: the learner gives the cases and answers, the agent writes
   the tests, runs them and shows them **failing**, commits them, and only then writes the code.
   Never edit a test to make it pass.
8. **The learner decides the test cases and their answers.** Never change an expected answer to
   make a test pass. Change the code instead. If an answer looks wrong, stop and tell the learner
   why; only the learner changes it.
9. **Judgment (13.12).** For every new rule line (conversion, decision, lookup, sort, date math), ask the
   learner to say the rule in one sentence and compare it with the line before accepting it. Help the
   learner red-team: suggest inputs that should fail, but the learner decides the cases and answers.
   Use made-up rows only. Before every commit, show the diff and check: no test changed, no new package,
   and the learner can say what the main function does in one sentence.
10. **Follow the tutor/lab repository.** Always follow the tutor/lab repository's structure and instructions,
    and the lab guide linked in §1.
    If anything differs, or needs to be changed or added, tell the learner first and wait for her permission.
    Never add or change anything on your own.

## 5. Project conventions

- **One module per job. Only the commands module prints.** The code is a package in `src/mailroom/`:

  | Module | Its one job |
  | --- | --- |
  | `subscribers.py` | the `Subscriber` model (Pydantic); read a file, CSV text into rows (`csv_rows`, which refuses a file with the wrong columns and gives each row its `line`) and into `list[Subscriber]` (`parse_subscribers`), count subscribers, who joined when (`count_*`) |
  | `signups.py` | check new sign-ups row by row through the model, then our own rules (`check_signups(text, run_date)`): accepted, or rejected with its line and reason (`describe_problem`) |
  | `dates.py` | work out when the newsletter is sent (`next_send`) |
  | `issue.py` | the `Issue` class: one issue split once into `subject`, `preview`, `body`, with `links` and `personalize(first_name)` |
  | `checks.py` | one check per rule in `docs/email-rules.md` (`check_subject`, …), each taking an `Issue`, and `check_issue`, which runs them all in order with line numbers (imports go one way: `checks` → `issue`) |
  | `plan.py` | the send plan: `dry_run` checks the issue first, then writes `<folder>/plan.json` (one `plan_entry` per subscriber, placeholders filled); `check_plan` reads a plan back through the `PlanEntry` model |
  | `sending.py` | talk to the practice mail server: `settings_from` (address and key, with practice defaults), the two guards `is_localhost` and `is_practice_address`, `email_body`, `send_email` (POST /emails), `fetch_email` (GET /emails/<id>, via `email_facts`), `describe_refusal` (one sentence per 4xx), and for the whole plan `plan_body` and `send_email_async` (httpx's async form, one try with an `Idempotency-Key` header and a 10-second deadline) |
  | `bulk.py` | send the whole plan: `send_plan(entries, send, at_once, latency)` waits for a free window (`asyncio.Semaphore`), waits the latency, then calls the sender it was handed; results in the plan's order. It never talks to the server itself, so tests hand it a fake sender. `check_at_once` refuses fewer than 1 window (0 would hang forever) |
  | `retry.py` | try again only when it can help: `worth_retrying` (no connection or no answer in time, 429, 5xx; never a 4xx), `send_with_retry(attempt, sleep, tries, first_wait)` (at most 3 tries, waits 0.1 then 0.2), and `idempotency_key(issue_path, to)` (`issue-01/ayesha.khan@example.com`). Handed its workers, so tests use fakes |
  | `sdk_sending.py` | the same one-email send written with the official `resend` SDK, kept side by side for comparison; our localhost guard runs before it (the SDK alone goes to the real `api.resend.com`) |
  | `report.py` | what a send did: `sent_records` (one record per email: `id`, `to`, `status` "sent" or "failed"), `write_sent` (`<folder>/sent.json`), `read_sent` (back through the `SentRecord` model), `sent_per_group` (all three groups, group looked up by email in the subscribers), `total_sent`, `failure_lines` (`<address>: <reason>`; a failed record carries its `problem`), `failed_recipients` |
  | `commands.py` | the front door: reads the command line, reads today's date, prints, exits |

  Every other module gives values back with `return` and never prints. New code goes in the module
  whose job it is; a new job gets a new module.
- Tooling: **uv**, Python **3.14** (see `.python-version`), **pyright in strict mode** (`pyproject.toml`).
- Every variable that needs it and every function has type labels (parameters and return type).
- **Every function has type hints, and pyright must be clean** (`uv run pyright` shows 0 errors). If pyright and a hint disagree, fix the call, not the hint. (Lab Step 9)
- Every function gets at least one hand-checkable `assert` of its promise, written as a **pytest test**
  in `test_mailroom.py` (the old root-level `checks.py` script is gone; its checks are now tests). Behaviors that need the
  command line (the front door's printed output) are still listed there as comments and checked by hand.
- Subject and preview length count what Python's `len()` counts (code points), not what the eye sees:
  `"👍🏽 Thanks for joining"` is 21 by `len()`, although it looks like 20 characters.
- Money is stored as **whole cents in `int`** (e.g. $48.25 → `4825`). Convert to dollars only when printing.
- Dates arrive as year-first text (`"2027-03-05"`). A subscriber's `joined_on` is a `date` field: the `Subscriber` model
  checks and turns it into a `date` **once, at the edge**, and refuses text that is not a real date. Other date text
  (like `--run-date`) is turned into a `date` with `date.fromisoformat()` when the logic needs it. (Lab Step 11)
- **Never read today's date inside the logic. Pass the run date in.** Functions take the run date
  as a parameter. Only the commands module (`main()` in `src/mailroom/commands.py`)
  may read today's date, and only when `--run-date` is left out.
- **Data from outside goes through the model before any code uses it.** Every CSV row becomes a `Subscriber`
  (a Pydantic model) first; a row of the wrong shape is refused, never used. (Lab Step 11)
- **The model checks the shape. Our own rules check the meaning.** A rule about one field on its own (e.g. the email ends in
  `@example.com`, via `Field(pattern=...)`) lives in the model. A rule that needs outside context (e.g. `joined_on` is not
  after `--run-date`) is our own plain Python check, run after the model, in `check_signups`. (Lab Step 12)
- **Report every problem with its row. No traceback for a user's mistake.** A bad row is reported with its line and
  the import carries on; at the end it exits `1` if any row was rejected, `0` if all were accepted. Only a file that
  cannot be read at all (no file, wrong columns) stops everything with one plain sentence and exit `2`. (Lab Step 13)
- **Never guess or silently fix messy input.** A value of the wrong shape (e.g. the group `"Gift Buyers"`) is refused
  with the model's reason, so bad data never slips in and the sender knows what to fix. (Learner's decision, Step 11 Modify)
- **JSON read from a file is outside data: it goes through a model too.** `plan.json` can be edited by hand after it was
  written, so `--from-plan` checks every entry again through `PlanEntry`. JSON has no dates: the run date travels as ISO text. (Lab Step 14)
- **See the send before it happens.** `send --dry-run` checks the issue first and writes nothing if it fails; `outbox/` stays
  out of git (it holds real addresses and is made fresh on every run). (Lab Step 14)
- **The key and the address come from the environment. Sending works only against localhost.** `RESEND_API_URL` and
  `RESEND_API_KEY` are read only in `commands.py` (defaults `http://localhost:4000` and `re_practice`). Before any request,
  two guards refuse a server that is not localhost (an address with an `@` is refused too) and a recipient not at `@example.com` or `@resend.dev`: one sentence, exit 2. (Lab Step 15)
- **Handle each status on purpose. Never retry a 4xx.** `send-one` sends its request once; the whole-plan `send` retries only what is worth it (see Step 18). A 4xx becomes one plain sentence
  (`describe_refusal`: 401 says check `RESEND_API_KEY`, 404 says the id is unknown, 429 and 503 get the learner's plain
  sentences (Step 19 Modify: "Too many emails at once (429)...", "The server is busy right now (503). Try again later."), any other shows the server's `message`)
  and exits `1`; no connection (`httpx.ConnectError`) names the address tried (`not_running(url)`) and how to start the practice server, exit `2`.
  No traceback for any of them. (Lab Step 16)
- **Send with a limit on how many at once.** `send` (without `--dry-run`) sends one email per subscriber with
  `send_plan`: `--at-once N` windows (default 1 = one by one; 0 or less is refused with one sentence, exit 2), `--latency S` seconds waited before each request (stands in
  for the internet). Results come back in the plan's order; the command prints how many were sent and how long it took. (Lab Step 17)
- **Retry only what can succeed later, and every send has an idempotency key.** The whole-plan `send` tries again only after
  no connection, no answer in time, a connection that drops (any `httpx.TransportError`), a 429 or a 5xx (even when its body is not JSON): at most 3 tries, waiting 0.1 s then 0.2 s; a 4xx is never retried. Each
  email carries `Idempotency-Key: <issue name>/<recipient>`, so a retry (or a second run) never sends it twice; the same key
  with a different email gets a 409. (Lab Step 18)
- **Mailroom keeps httpx, not the SDK** (the learner's decision, Step 18 Investigate): with httpx the retry, the idempotency
  key, the deadline and both guards are our own code, and tests prove them. The `resend` SDK never retries, waits 30 s,
  and without `RESEND_API_URL` goes to the real service, so `sdk_sending.py` stays only as a side-by-side comparison.
- **Every change goes on a branch and arrives as a pull request.** Nothing is committed straight to `master` any more:
  the agent makes a branch, commits there, pushes, and opens a pull request that says what changed, why, and how it was
  tested (real output pasted). The learner reads *Files changed* on GitHub first; only she says when to merge. (Lab Step 19)
- **The send leaves a record; `report` reads it.** The whole-plan `send` also writes `outbox/sent.json` (each email's id,
  recipient and status; a failed one also its reason). `mailroom report` reads it back through `SentRecord`, prints how many
  each group got, `total sent: N`, and each failure as `failed: <address>: <reason>`: exit 0 with "no failures", exit 1 when any failed, exit 2 (one sentence) when there is no `sent.json` yet. (Lab Step 19)
- **Pass `Subscriber` and `Issue` objects around, never raw rows or raw text.** Only `csv_rows` knows the
  CSV column numbers; only `Issue` splits the issue text. (Lab Step 10)
- Keep it simple: plain functions, lists, dicts and the classes above (plus `PlanEntry` in `plan.py`). No other classes or libraries until taught (`SentRecord` in `report.py` is the same kind of model; `pydantic`, `httpx` and `resend` are the only outside packages; `resend` is only used in `sdk_sending.py`).
- The learner writes predictions in `notes/predictions.md` before any code, and keeps a concept recap in `notes/concepts.md`.

Commands:

```bash
uv run mailroom subscribers                 # run a command: subscribers, next-send, check <issue file>, import <signups file> [--run-date YYYY-MM-DD]
uv run mailroom send <issue> --dry-run --run-date 2026-12-07   # write outbox/plan.json (nothing is sent yet)
uv run mailroom send --from-plan outbox/plan.json            # read a plan back and check every entry again
uv run mailroom send-one issues/issue-01.md --to delivered@resend.dev   # one email to the practice server (start it first: npx emulate@0.12.3 start --service resend)
uv run mailroom send issues/issue-01.md --run-date 2026-12-07 --latency 0.3 --at-once 5   # send the whole plan, 5 at a time
uv run mailroom report                      # after a send: how many each group got, and any failures (reads outbox/sent.json)
uv run pytest                               # tests: must all pass before any commit
uv run pyright                              # type check: must show 0 errors before any commit
```

## 6. Git workflow

- Remote: the learner's own GitHub repo (check with `git remote -v`); the trusted branch is `master`.
- From Step 19: every change goes on its own branch and arrives as a pull request with real test evidence. Never merge
  into `master` without the learner's explicit OK.
- Before committing: run the file, `uv run pytest` and `uv run pyright`; all must pass.
- Small commits with clear messages. Show `git status` / `git diff` to the learner before committing.
- Ask before pushing.

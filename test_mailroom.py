# test_mailroom.py: tests for the tools in the mailroom package (src/mailroom)
# Run with: uv run pytest
# pytest finds every function whose name starts with "test_" and runs it.
# A test passes if none of its asserts fail.

import asyncio
import json
import os

import httpx

from mailroom.subscribers import Subscriber, read_subscribers, parse_subscribers, count_emails, count_group, count_consent
from mailroom.subscribers import count_joined_since, count_joined_between, csv_rows
from mailroom.dates import next_send
from mailroom.checks import check_subject, check_preview, check_link, check_footer, check_issue
from mailroom.issue import Issue
from mailroom.signups import SignupResult, check_signups, describe_problem
from mailroom.plan import dry_run, check_plan, plan_entry
from mailroom.report import SentRecord, sent_records, write_sent, read_sent, sent_per_group, failed_recipients
from mailroom.report import total_sent, failure_lines
from mailroom.bulk import send_plan, check_at_once
from mailroom.retry import send_with_retry, idempotency_key
from mailroom.sending import send_email_async
from mailroom.sending import settings_from, is_localhost, is_practice_address, email_body, email_facts, describe_refusal, send_email


# Behavior 1
def test_reading_the_file_gives_back_text() -> None:
    subscribers: str = read_subscribers("data/subscribers.csv")
    assert isinstance(subscribers, str), "reading the file should give back text (str)"


# Behavior 2
def test_the_file_has_24_emails() -> None:
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    assert count_emails(subscribers) == 24, "there should be 24 emails"


# Behavior 3
def test_the_daily_drinkers_group_has_8_rows() -> None:
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    assert count_group(subscribers, "daily-drinkers") == 8, "daily-drinkers should have 8 rows"


# Behavior 5: the consent column is not empty
def test_24_subscribers_gave_consent() -> None:
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    assert count_consent(subscribers) == 24, "there should be 24 subscribers with consent"


# Behavior 6
def test_7_joined_in_the_30_days_before_2026_11_20() -> None:
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    assert count_joined_since(subscribers, "2026-11-20", 30) == 7, "7 should have joined in the last 30 days"


# Behavior 7: 2026-11-20 minus 30 days is 2026-10-21 (inclusive)
def test_the_edge_day_counts() -> None:
    edge: str = "first_name,last_name,email,group,joined_on,consent\nSam,Lee,sam@example.com,tea-curious,2026-10-21,waitlist form\n"
    assert count_joined_since(parse_subscribers(edge), "2026-11-20", 30) == 1, "a join on 2026-10-21 should count"


# Behavior 9: 2026-10-20 is 31 days before 2026-11-20
def test_one_day_too_early_does_not_count() -> None:
    too_early: str = "first_name,last_name,email,group,joined_on,consent\nAli,Raza,ali@example.com,gift-buyers,2026-10-20,waitlist form\n"
    assert count_joined_since(parse_subscribers(too_early), "2026-11-20", 30) == 0, "a join on 2026-10-20 should not count"


# Behavior 10: it belongs to a future run
def test_a_join_after_the_run_date_does_not_count() -> None:
    too_late: str = "first_name,last_name,email,group,joined_on,consent\nMia,Chen,mia@example.com,daily-drinkers,2026-11-25,waitlist form\n"
    assert count_joined_since(parse_subscribers(too_late), "2026-11-20", 30) == 0, "a join on 2026-11-25 should not count"


# Behavior 11
def test_12_joined_from_2026_10_01_to_2026_11_20() -> None:
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    assert count_joined_between(subscribers, "2026-10-01", "2026-11-20") == 12, "12 should have joined from 2026-10-01 to 2026-11-20"


# Behavior 12: inclusive
def test_the_since_day_itself_counts() -> None:
    since_edge: str = "first_name,last_name,email,group,joined_on,consent\nZara,Ahmed,zara@example.com,tea-curious,2026-10-01,waitlist form\n"
    assert count_joined_between(parse_subscribers(since_edge), "2026-10-01", "2026-11-20") == 1, "a join on 2026-10-01 should count"


# Behavior 8
def test_the_next_send_is_the_first_monday_of_next_month() -> None:
    assert next_send("2026-11-20") == "2026-12-07", "after 2026-11-20 the next send is 2026-12-07"
    assert next_send("2026-12-07") == "2027-01-04", "after 2026-12-07 the next send is 2027-01-04 (year end)"


# Behavior 13: check_subject(issue_text) gives back a list of problems; [] means the subject is fine.
# The rule (docs/email-rules.md): the first line is `Subject: ...`, 50 characters or fewer.
# The learner decided these cases and their answers. Never change an answer to make a test pass.
def test_a_normal_subject_has_no_problems() -> None:
    issue: str = "Subject: The Steep Club opens Monday\nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == [], "a normal subject should have no problems"


def test_a_50_character_subject_has_no_problems() -> None:
    issue: str = "Subject: Your Steep Club box ships on Monday with new teas.\nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == [], "50 characters is allowed"


def test_a_51_character_subject_is_too_long() -> None:
    issue: str = "Subject: Your Steep Club box ships on Monday with fresh teas\nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == ["too long"], "51 characters is one too many"


# We count with len(), not by what a reader sees: a skin-tone emoji like 👍🏽 is a thumb plus a
# skin-tone dot, so it counts as 2. This subject looks like 49 characters but len() counts 51.
def test_a_skin_tone_emoji_counts_as_two_characters() -> None:
    issue: str = "Subject: 👍🏽 Your Steep Club box ships on Monday, new teas 👋🏽\nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == ["too long"], "each skin-tone emoji counts as 2, so this is 51"


def test_an_empty_subject_is_empty() -> None:
    issue: str = "Subject:\nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == ["empty"], "a subject with nothing in it is empty"


def test_a_subject_of_only_spaces_is_empty() -> None:
    issue: str = "Subject:     \nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == ["empty"], "a subject of only spaces counts as empty"


def test_no_subject_line_is_missing() -> None:
    issue: str = "Preview: Your monthly tea box.\n\nHi {{first_name}},\n"
    assert check_subject(Issue(issue)) == ["missing"], "an issue with no Subject line is missing its subject"


# Step 5 Modify: two more learner-decided cases
def test_a_lowercase_subject_label_has_no_problems() -> None:
    issue: str = "subject: Tea time\nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == [], "a lowercase 'subject:' label should have no problems"


def test_a_short_subject_with_extra_spaces_has_no_problems() -> None:
    issue: str = "Subject: Tea time \nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == [], "extra spaces around a short subject should have no problems"


# Step 5 Modify 2: learner's decision: an all-capitals "SUBJECT:" label is allowed
def test_an_all_capitals_subject_label_has_no_problems() -> None:
    issue: str = "SUBJECT: Tea time\nPreview: Your monthly tea box.\n"
    assert check_subject(Issue(issue)) == [], "an all-capitals 'SUBJECT:' label should have no problems"


# Behavior 14: check_issue(issue_text) checks every rule in docs/email-rules.md and gives back
# all the problems, in the order the rules are written; [] means the issue is fine.
# The learner decided these cases and their answers. Never change an answer to make a test pass.

# The good pieces of an issue. Each test swaps in one broken piece to see one problem.
SUBJECT: str = "Subject: The Steep Club opens Monday"
PREVIEW: str = "Preview: Your monthly tea box, chosen by our blenders."
GREETING: str = "Hi {{first_name}},"
ONE_LINK: str = "[Join The Steep Club](https://kettlebird.example/steep-club)"
SIGN_OFF: str = "Steep well,\nThe Kettlebird Tea team"
FOOTER: str = (
    "You're getting this because you joined the Kettlebird Tea waitlist.\n"
    + "Kettlebird Tea, {{company_address}} · Unsubscribe: {{unsubscribe_url}}"
)


def make_issue(preview: str, greeting: str, links: str, footer: str) -> str:
    """Promise: put the pieces together into one issue, a blank line between each part."""
    return SUBJECT + "\n" + preview + "\n\n" + greeting + "\n\n" + links + "\n\n" + SIGN_OFF + "\n\n" + footer + "\n"


def test_issue_01_has_no_problems() -> None:
    issue: str = read_subscribers("issues/issue-01.md")  # read_subscribers reads any file as text
    assert check_issue(Issue(issue)) == [], "issue-01.md follows every rule"


def test_a_90_character_preview_has_no_problems() -> None:
    preview: str = "Preview: Your monthly tea box, chosen by our blenders. Founding members get the first box for free."
    assert check_issue(Issue(make_issue(preview, GREETING, ONE_LINK, FOOTER))) == [], "90 characters is allowed"


def test_a_91_character_preview_is_too_long() -> None:
    preview: str = "Preview: Your monthly tea box, chosen by our blenders. Founding members get the first box for free!!"
    assert check_issue(Issue(make_issue(preview, GREETING, ONE_LINK, FOOTER))) == ["line 2: preview too long"], "91 is one too many"


def test_no_first_name_is_a_missing_greeting() -> None:
    issue: str = make_issue(PREVIEW, "Hi there,", ONE_LINK, FOOTER)
    assert check_issue(Issue(issue)) == ["missing greeting"], "the greeting must use {{first_name}}"


def test_two_links_are_too_many() -> None:
    links: str = ONE_LINK + " or [see the teas](https://kettlebird.example/teas)"  # two links on one line
    assert check_issue(Issue(make_issue(PREVIEW, GREETING, links, FOOTER))) == ["line 6: too many links"], "exactly one link"


def test_no_link_at_all_is_no_link() -> None:
    issue: str = make_issue(PREVIEW, GREETING, "Visit our shop soon.", FOOTER)
    assert check_issue(Issue(issue)) == ["no link"], "exactly one link: zero is not enough"


def test_no_footer_is_a_missing_footer() -> None:
    assert check_issue(Issue(make_issue(PREVIEW, GREETING, ONE_LINK, ""))) == ["missing footer"], "the footer is required"


def test_no_greeting_and_no_link_are_two_problems() -> None:
    issue: str = make_issue(PREVIEW, "Hello,", "Visit our shop soon.", FOOTER)
    assert check_issue(Issue(issue)) == ["missing greeting", "no link"], "both problems, in rule order"


# Step 6 extras: three more learner-chosen cases
def test_an_empty_preview_is_empty() -> None:
    assert check_issue(Issue(make_issue("Preview:", GREETING, ONE_LINK, FOOTER))) == ["line 2: preview empty"], "nothing after Preview:"


def test_no_preview_line_is_missing() -> None:
    assert check_issue(Issue(make_issue("", GREETING, ONE_LINK, FOOTER))) == ["preview missing"], "no line starts Preview:"


def test_only_one_footer_line_is_a_missing_footer() -> None:
    footer: str = "You're getting this because you joined the Kettlebird Tea waitlist."
    assert check_issue(Issue(make_issue(PREVIEW, GREETING, ONE_LINK, footer))) == ["missing footer"], "both lines needed"


# Step 6 Modify: problems on a real line show its number (counting from 1); missing things have no number
def test_a_too_long_subject_shows_line_1() -> None:
    long_subject: str = "Subject: Your Steep Club box ships on Monday with fresh teas"  # 51 characters after "Subject:"
    issue: str = long_subject + "\n" + PREVIEW + "\n\n" + GREETING + "\n\n" + ONE_LINK + "\n\n" + SIGN_OFF + "\n\n" + FOOTER + "\n"
    assert check_issue(Issue(issue)) == ["line 1: subject too long"], "the Subject line is line 1"


# Bug fix: preview label should be case-insensitive, like subject
def test_a_lowercase_preview_label_has_no_problems() -> None:
    issue: str = "Subject: Tea time\npreview: Your monthly tea box.\n"
    assert check_preview(Issue(issue)) == [], "a lowercase 'preview:' label should have no problems"


def test_an_all_capitals_preview_label_has_no_problems() -> None:
    issue: str = "Subject: Tea time\nPREVIEW: Your monthly tea box.\n"
    assert check_preview(Issue(issue)) == [], "an all-capitals 'PREVIEW:' label should have no problems"


def test_a_mixed_case_preview_label_has_no_problems() -> None:
    issue: str = "Subject: Tea time\npReViEw: Your monthly tea box.\n"
    assert check_preview(Issue(issue)) == [], "a mixed-case 'pReViEw:' label should have no problems"


# Bug fix: check_link should count plain URLs, not only Markdown links
def test_a_plain_https_url_counts_as_one_link() -> None:
    issue: str = "Check out https://kettlebird.example/steep-club for details.\n"
    assert check_link(Issue(issue)) == [], "a plain https:// URL is one link, so no problem"


def test_a_plain_http_url_counts_as_one_link() -> None:
    issue: str = "Check out http://kettlebird.example/steep-club for details.\n"
    assert check_link(Issue(issue)) == [], "a plain http:// URL is one link, so no problem"


def test_a_markdown_link_plus_a_plain_url_is_too_many() -> None:
    issue: str = "[Join](https://kettlebird.example/steep-club) or visit https://kettlebird.example/blog\n"
    assert check_link(Issue(issue)) == ["too many links"], "a Markdown link plus a plain URL is two links"


def test_two_plain_urls_is_too_many() -> None:
    issue: str = "Visit https://kettlebird.example/steep-club and https://kettlebird.example/blog\n"
    assert check_link(Issue(issue)) == ["too many links"], "two plain URLs is two links"


# Learner's decision (hidden choice #11): the footer is case-insensitive, like Subject and Preview
def test_a_lowercase_footer_line_has_no_problems() -> None:
    footer: str = "you're getting this because you joined the Kettlebird Tea waitlist.\nUnsubscribe: {{unsubscribe_url}}\n"
    assert check_footer(Issue(footer)) == [], "a lowercase 'you're getting this because' line is a valid footer line"


def test_a_lowercase_unsubscribe_line_has_no_problems() -> None:
    footer: str = "You're getting this because you joined the Kettlebird Tea waitlist.\nunsubscribe: {{unsubscribe_url}}\n"
    assert check_footer(Issue(footer)) == [], "a lowercase 'unsubscribe:' line is a valid footer line"


# Behaviors still checked by hand (they need the command line, not a function):
#
# Behavior 4: `uv run mailroom subscribers` reads data/subscribers.csv and prints exactly:
#
#   24 emails
#   daily-drinkers: 8
#   gift-buyers: 8
#   tea-curious: 8
#   consent: 24
#
# `uv run mailroom subscribers --since-days 30 --run-date 2026-11-20` prints
# the same 5 lines, then ends with:
#
#   7 joined in the last 30 days
#
# `uv run mailroom subscribers --since 2026-10-01 --run-date 2026-11-20` prints
# the same 5 lines, then ends with:
#
#   12 joined since 2026-10-01
#
# `uv run mailroom next-send --run-date 2026-11-20` prints exactly:
#
#   next send: 2026-12-07
#
# Leaving out --run-date uses today's date. Today's date is read only in the
# commands module (`main()` in src/mailroom/commands.py), never inside the logic.
#
# Behavior 15: `uv run mailroom check issues/issue-01.md` prints exactly `OK`,
# and `echo $?` right after it prints `0`.
#
# Behavior 16: `uv run mailroom check <a broken issue file>` prints each problem on its
# own line (the same words check_issue gives back, in the same order), and `echo $?` prints `1`.
#
# Step 13 (the learner's cases 4 and 5):
# `uv run mailroom import data/missing.csv` prints exactly one sentence, no traceback:
#
#   No file at data/missing.csv. Check the name and try again.
#
# and `echo $?` prints `2` (could not even start).
# `uv run mailroom import data/new-signups.csv --run-date 2026-11-20` prints every problem with its line,
# and `echo $?` prints `1` (problems found). A file where every row is accepted ends with `echo $?` printing `0`.


# Step 9 Break it: a teammate passes the run date as the text "2026-11-20".
# Expected answer 7 is the learner's own answer from Behavior 6.
def test_the_run_date_given_as_text() -> None:
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    assert count_joined_since(subscribers, "2026-11-20", 30) == 7, "7 should have joined in the last 30 days"


# Step 10: an Issue is a thing. Cases and answers are the learner's own.
def test_issue_01_has_one_link() -> None:
    issue: Issue = Issue(read_subscribers("issues/issue-01.md"))
    assert issue.links == ["https://kettlebird.example/steep-club"], "issue-01 should have exactly this one link"


def test_personalize_puts_the_first_name_in_and_leaves_the_unsubscribe_url() -> None:
    issue: Issue = Issue(read_subscribers("issues/issue-01.md"))
    text: str = issue.personalize("Ayesha")
    assert "Hi Ayesha," in text, "Ayesha should be where {{first_name}} was"
    assert "{{first_name}}" not in text, "no {{first_name}} should be left"
    assert "{{unsubscribe_url}}" in text, "{{unsubscribe_url}} should be left as it is"


# Step 10 Modify: full_name is a property built from first_name and last_name. The learner's case and answer.
def test_ayesha_s_full_name_is_ayesha_khan() -> None:
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    ayesha: Subscriber = subscribers[0]  # the first row of data/subscribers.csv
    assert ayesha.full_name == "Ayesha Khan", "full_name should be first_name, one space, last_name"


# Step 12: our own rules check the meaning. Cases and answers are the learner's own.
# Sara's address must be at @example.com (a pattern inside the model); Tom must not join after the run date (our own check).
def test_with_run_date_2026_11_20_only_maria_and_ines_are_accepted() -> None:
    results: list[SignupResult] = check_signups(read_subscribers("data/new-signups.csv"), "2026-11-20")
    accepted: list[str] = [result.first_name for result in results if result.accepted]
    assert accepted == ["Maria", "Ines"], "only Maria and Ines have the right shape and the right meaning"


def test_with_run_date_2026_11_20_six_rows_are_rejected() -> None:
    results: list[SignupResult] = check_signups(read_subscribers("data/new-signups.csv"), "2026-11-20")
    rejected: list[str] = [result.first_name for result in results if not result.accepted]
    assert rejected == ["Omar", "Lena", "Kofi", "Hana", "Sara", "Tom"], "these six rows are wrong in shape or in meaning"


def test_tom_is_rejected_because_he_joined_after_the_run_date() -> None:
    results: list[SignupResult] = check_signups(read_subscribers("data/new-signups.csv"), "2026-11-20")
    tom: list[SignupResult] = [result for result in results if result.first_name == "Tom"]
    assert tom[0].reason == "joined_on: after the run date 2026-11-20", "Tom's reason should name the run date"


def test_someone_who_joined_on_the_run_date_is_accepted() -> None:
    text: str = (
        "first_name,last_name,email,group,joined_on,consent\n"
        + "Zara,Khan,zara.khan@example.com,tea-curious,2026-11-20,waitlist form\n"
    )
    results: list[SignupResult] = check_signups(text, "2026-11-20")
    assert results[0].accepted, "joining ON the run date counts; only a date after it is rejected"


def test_all_24_subscribers_still_read_with_no_refusals() -> None:
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    assert len(subscribers) == 24, "every row in data/subscribers.csv is at @example.com, so none is refused"


# Step 13: one bad row, 999 good ones. Report every problem with its line; stop only when the file cannot be read.
# Cases and answers are the learner's own (cases 1 to 3; 4 and 5 need the command line, see the comments above).
def test_new_signups_give_2_accepted_and_6_problems() -> None:
    results: list[SignupResult] = check_signups(read_subscribers("data/new-signups.csv"), "2026-11-20")
    accepted: list[SignupResult] = [result for result in results if result.accepted]
    problems: list[SignupResult] = [result for result in results if not result.accepted]
    assert len(accepted) == 2, "Maria and Ines are the 2 good subscribers"
    assert len(problems) == 6, "every bad row is reported, not only the first"


def test_each_problem_carries_its_line_in_the_file() -> None:
    results: list[SignupResult] = check_signups(read_subscribers("data/new-signups.csv"), "2026-11-20")
    lines: list[str] = [result.first_name + " " + str(result.line) for result in results if not result.accepted]
    assert lines == ["Omar 3", "Lena 4", "Kofi 5", "Hana 6", "Sara 7", "Tom 8"], "line 1 is the header, Maria is line 2"


def test_a_problem_line_names_the_line_the_person_and_the_field() -> None:
    results: list[SignupResult] = check_signups(read_subscribers("data/new-signups.csv"), "2026-11-20")
    omar: list[SignupResult] = [result for result in results if result.first_name == "Omar"]
    text: str = describe_problem(omar[0])
    assert text.startswith("line 3 Omar: email: value is not a valid email address"), "line, name, field, then the reason"


def test_wrong_columns_stop_with_one_sentence() -> None:
    text: str = (
        "first_name,last_name,email,group,joined,consent\n"
        + "Zara,Khan,zara.khan@example.com,tea-curious,2026-11-02,waitlist form\n"
    )
    message: str = "no error"
    try:
        csv_rows(text)
    except ValueError as error:
        message = str(error)
    assert message == "wrong columns: expected first_name,last_name,email,group,joined_on,consent", "stop with one sentence"


# Step 13 Check found a crash: a row with too few columns raised IndexError and stopped the whole import.
# The learner's decision: report that row with its line, and carry on. Cases and answers are the learner's own.
# (By hand: `uv run mailroom import <this file>` shows no traceback, and `echo $?` prints `1`.)
def test_a_row_with_too_few_columns_is_reported_and_the_next_row_is_still_checked() -> None:
    text: str = (
        "first_name,last_name,email,group,joined_on,consent\n"
        + "Amir,Shah,amir.shah@example.com\n"
        + "Zara,Khan,zara.khan@example.com,tea-curious,2026-11-02,waitlist form\n"
    )
    results: list[SignupResult] = check_signups(text, "2026-11-20")
    assert describe_problem(results[0]) == "line 2 Amir: wrong number of columns: expected 6, found 3", "Amir's short row"
    assert results[1].first_name == "Zara" and results[1].accepted, "Zara's good row after it is still checked"


# Step 14: the dry run (the learner's cases and answers). dry_run writes <folder>/plan.json only if the issue passes the check.
# (By hand: `uv run mailroom send issues/issue-01.md --dry-run --run-date 2026-12-07` exits 0; with a failing issue,
#  it prints the problems, `echo $?` prints `1`, and no plan.json is written.)
def test_a_dry_run_of_issue_01_writes_24_entries() -> None:
    issue: Issue = Issue(read_subscribers("issues/issue-01.md"))
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    problems: list[str] = dry_run(issue, subscribers, "2026-12-07", "outbox")
    plan: list[dict[str, str]] = json.loads(read_subscribers("outbox/plan.json"))
    assert problems == [], "issue-01 passes the check"
    assert len(plan) == 24, "one entry per subscriber: 24"


def test_the_first_entry_goes_to_ayesha_with_every_placeholder_filled() -> None:
    issue: Issue = Issue(read_subscribers("issues/issue-01.md"))
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    dry_run(issue, subscribers, "2026-12-07", "outbox")
    plan: list[dict[str, str]] = json.loads(read_subscribers("outbox/plan.json"))
    first: dict[str, str] = plan[0]
    assert first["to"] == "ayesha.khan@example.com", "the first entry goes to Ayesha"
    assert "Hi Ayesha" in first["text"], "the greeting has her first name"
    assert first["run_date"] == "2026-12-07", "the run date is ISO text"
    assert "{{" not in first["text"], "no {{...}} placeholder is left"


def test_an_issue_that_fails_the_check_writes_no_plan() -> None:
    folder: str = "outbox/failing-issue"
    if os.path.exists(folder + "/plan.json"):  # start clean: no plan.json from an earlier run
        os.remove(folder + "/plan.json")
    text: str = read_subscribers("issues/issue-01.md").replace(
        "Subject: The Steep Club opens Monday", "Subject: Your Steep Club box ships on Monday with fresh teas"
    )  # a 51-character subject: one over the limit
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    problems: list[str] = dry_run(Issue(text), subscribers, "2026-12-07", folder)
    assert not problems == [], "the too-long subject is a problem"
    assert not os.path.exists(folder + "/plan.json"), "no plan is written"


# Step 14 Modify: --from-plan reads plan.json back through the PlanEntry model and checks it again (the learner's cases).
# A file can be edited by hand after it was written, so JSON read from a file is outside data.
# (By hand: `uv run mailroom send --from-plan outbox/plan.json` prints OK and exits 0; with a problem it prints it and exits 1.)
def test_the_real_plan_from_issue_01_has_no_problems() -> None:
    issue: Issue = Issue(read_subscribers("issues/issue-01.md"))
    subscribers: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    dry_run(issue, subscribers, "2026-12-07", "outbox/from-plan")
    assert check_plan(read_subscribers("outbox/from-plan/plan.json")) == [], "the plan we wrote passes again"


def test_a_60_character_subject_in_the_plan_is_one_problem() -> None:
    text: str = (
        '[{"to": "ayesha.khan@example.com", '
        + '"subject": "Your Steep Club box ships on Monday with fresh teas and cups", '
        + '"text": "Hi Ayesha", "run_date": "2026-12-07"}]'
    )  # the subject was edited by hand to 60 characters
    problems: list[str] = check_plan(text)
    assert len(problems) == 1, "one problem"
    assert "entry 1" in problems[0] and "ayesha.khan@example.com" in problems[0], "it names the entry and who"
    assert ": subject:" in problems[0], "it names the field: subject"


def test_a_gmail_address_in_the_plan_is_one_problem() -> None:
    text: str = (
        '[{"to": "sara.ali@gmail.com", "subject": "The Steep Club opens Monday", '
        + '"text": "Hi Sara", "run_date": "2026-12-07"}]'
    )
    problems: list[str] = check_plan(text)
    assert len(problems) == 1, "one problem"
    assert ": to:" in problems[0], "it names the field: to"


# Step 15: send one email to the practice server (the learner's cases and answers). None of these tests needs the server.
# (By hand, with the server running: `uv run mailroom send-one issues/issue-01.md --to delivered@resend.dev` prints
#  the status code and the id, then the email's status. A refused address or server prints one sentence and exits 2.)
def test_delivered_at_resend_dev_is_allowed() -> None:
    assert is_practice_address("delivered@resend.dev"), "a practice address at @resend.dev"


def test_ayesha_at_example_com_is_allowed() -> None:
    assert is_practice_address("ayesha.khan@example.com"), "a made-up address at @example.com"


def test_a_gmail_address_is_refused() -> None:
    assert not is_practice_address("sara.ali@gmail.com"), "a real-looking address is never sent to"


def test_the_practice_server_on_localhost_is_allowed() -> None:
    assert is_localhost("http://localhost:4000"), "the practice server on this computer"


def test_the_real_resend_service_is_refused() -> None:
    assert not is_localhost("https://api.resend.com"), "sending works only against localhost"


def test_with_nothing_on_the_board_the_settings_are_the_practice_defaults() -> None:
    settings: dict[str, str] = settings_from(None, None)  # no RESEND_API_URL and no RESEND_API_KEY
    assert settings["url"] == "http://localhost:4000", "the default address"
    assert settings["key"] == "re_practice", "the default key, sent as Bearer re_practice"


def test_the_email_body_has_from_to_subject_and_filled_text() -> None:
    issue: Issue = Issue(read_subscribers("issues/issue-01.md"))
    body: dict[str, str] = email_body(issue, "delivered@resend.dev")
    assert body["from"] == "onboarding@resend.dev", "the practice sender"
    assert body["to"] == "delivered@resend.dev", "the one recipient"
    assert body["subject"] == "The Steep Club opens Monday", "the issue's subject"
    assert "Hi there," in body["text"], "no first name for a test address, so the greeting says there"
    assert "{{" not in body["text"], "no {{...}} placeholder is left"


# Step 15 Modify: print when the server says the email was created. The learner's decision (A): show the server's
# text exactly as it is (ISO, in UTC: the Z), no time-zone change. A made-up server answer, so no server is needed.
def test_the_created_time_is_shown_exactly_as_the_server_wrote_it() -> None:
    answer: dict[str, str] = {"id": "abc", "status": "delivered", "created_at": "2026-12-16T08:17:18.630Z"}
    facts: dict[str, str] = email_facts(answer)
    assert facts["status"] == "delivered", "the email's status"
    assert facts["created_at"] == "2026-12-16T08:17:18.630Z", "the created time, unchanged"


# Step 15 Check found a gap: the localhost guard only looked at how the address starts. In
# http://localhost:4000@api.resend.com everything before the @ is only a user name; the real server is api.resend.com.
# The learner's decision: refused.
def test_a_localhost_address_hiding_another_server_after_an_at_sign_is_refused() -> None:
    assert not is_localhost("http://localhost:4000@api.resend.com"), "the real server after the @ is api.resend.com"


# Step 16: when the server says no (the learner's cases). Each failure is handled on purpose, and a 4xx is never retried.
# None of these tests needs the server. (By hand: send-one without a subject prints `subject missing`, because our own
# check stops it before the server; with the server stopped it prints how to start it. No traceback in either case.)
def test_a_422_shows_the_server_s_own_message() -> None:
    answer: dict[str, str] = {"name": "validation_error", "message": "Missing required field: subject"}
    assert describe_refusal(422, answer, "") == "Missing required field: subject", "the server's message"


def test_a_404_says_the_id_is_unknown() -> None:
    answer: dict[str, str] = {"name": "not_found", "message": "Email not found"}
    assert describe_refusal(404, answer, "does-not-exist") == "No email with the id does-not-exist.", "the id is unknown"


# Step 16 Check finding (the learner's new answer): the message names the address Mailroom tried,
# so a wrong address (server running on 4000, but we knocked on 4999) is easy to spot.
def test_no_connection_names_the_address_tried_and_how_to_start_the_server() -> None:
    settings: dict[str, str] = {"url": "http://localhost:4999", "key": "re_practice"}  # nothing runs on port 4999
    body: dict[str, str] = {"from": "onboarding@resend.dev", "to": "delivered@resend.dev", "subject": "Hi", "text": "Hi there"}
    sent: dict[str, str] = send_email(settings, body)
    assert sent["problem"] == (
        "Nothing answered at http://localhost:4999. Is the practice server running? "
        "Start it with: npx emulate@0.12.3 start --service resend"
    ), "no traceback: one sentence that names the address and says how to start the server"


# Step 16 Modify: a 401 means the key was refused. The learner's choice (B): our own sentence that says what to fix.
# (The real service never gets a request from us, because the localhost guard stops it first.)
def test_a_401_says_the_key_was_refused_and_what_to_check() -> None:
    answer: dict[str, str] = {"name": "missing_api_key", "message": "Missing API key in the authorization header"}
    assert describe_refusal(401, answer, "") == "The key was refused (401). Check RESEND_API_KEY.", "what to fix"



# Step 17: send the whole plan, at most N at once (the learner's cases). The tests use a fake sender ("nakli worker"),
# so they need no server. The fake waits a little, like a real server does.
def test_sending_at_once_keeps_the_plan_s_order() -> None:
    entries: list[dict[str, str]] = [  # the first one waits longest, so it finishes LAST
        {"to": "a@example.com", "wait": "0.03"},
        {"to": "b@example.com", "wait": "0.02"},
        {"to": "c@example.com", "wait": "0.01"},
    ]

    async def fake_send(entry: dict[str, str]) -> dict[str, str]:
        await asyncio.sleep(float(entry["wait"]))
        return {"to": entry["to"]}

    results: list[dict[str, str]] = asyncio.run(send_plan(entries, fake_send, 5, 0.0))
    assert [result["to"] for result in results] == ["a@example.com", "b@example.com", "c@example.com"], "the plan's order"


def test_never_more_than_5_run_at_once() -> None:
    entries: list[dict[str, str]] = [{"to": sub.email} for sub in parse_subscribers(read_subscribers("data/subscribers.csv"))]
    count: dict[str, int] = {"running": 0, "most": 0}  # the fake counts how many sends run at the same time

    async def fake_send(entry: dict[str, str]) -> dict[str, str]:
        count["running"] += 1
        if count["running"] > count["most"]:
            count["most"] = count["running"]
        await asyncio.sleep(0.01)  # a server takes a moment
        count["running"] -= 1
        return {"to": entry["to"]}

    results: list[dict[str, str]] = asyncio.run(send_plan(entries, fake_send, 5, 0.0))
    assert len(results) == 24, "every subscriber is sent to"
    assert count["most"] <= 5, "never more than 5 at once"
    assert count["most"] == 5, "really 5 at once, not one by one (the learner's red-team case)"


# Step 17 Check finding (the learner's choice A): --at-once 0 means 0 windows, so nobody ever gets in and the send
# hangs forever. It is refused before anything is sent, with one sentence (the command prints it and exits 2).
def test_at_once_0_is_refused_with_one_sentence() -> None:
    assert check_at_once(0) == "--at-once must be at least 1, not 0.", "0 windows would hang forever"


def test_at_once_5_is_fine() -> None:
    assert check_at_once(5) == "", "no problem"


# Step 18: our own retry (the learner's table, rows 1 to 8). A fake server answers from a list, one answer per try
# ("" = no connection), and a fake sleep only writes the waits down, so the tests need no server and never really wait.
def retry_with_answers(answers: list[str]) -> dict[str, str]:
    count: dict[str, int] = {"tries": 0}

    async def fake_try() -> dict[str, str]:
        status: str = answers[count["tries"]]
        count["tries"] += 1
        return {"status_code": status, "id": "id-" + status, "problem": "" if status == "200" else "answer " + status}

    async def fake_sleep(seconds: float) -> None:
        return None

    return asyncio.run(send_with_retry(fake_try, fake_sleep, 3, 0.1))


def test_retry_1_a_200_is_one_try() -> None:
    result: dict[str, str] = retry_with_answers(["200"])
    assert result["tries"] == "1" and result["problem"] == "", "sent on the first try"


def test_retry_2_503_503_200_is_three_tries_and_sent() -> None:
    result: dict[str, str] = retry_with_answers(["503", "503", "200"])
    assert result["tries"] == "3" and result["status_code"] == "200", "sent on the third try"


def test_retry_3_three_503s_gives_up_with_503() -> None:
    result: dict[str, str] = retry_with_answers(["503", "503", "503", "200"])
    assert result["tries"] == "3" and result["status_code"] == "503", "gave up after 3 tries, never a 4th"


def test_retry_4_429_then_200_is_two_tries() -> None:
    result: dict[str, str] = retry_with_answers(["429", "200"])
    assert result["tries"] == "2" and result["status_code"] == "200", "a 429 is tried again"


def test_retry_5_no_connection_then_200_is_two_tries() -> None:
    result: dict[str, str] = retry_with_answers(["", "200"])
    assert result["tries"] == "2" and result["status_code"] == "200", "no connection is tried again"


def test_retry_6_a_400_is_never_retried() -> None:
    result: dict[str, str] = retry_with_answers(["400", "200"])
    assert result["tries"] == "1" and result["status_code"] == "400", "a 4xx is never retried"


def test_retry_7_a_422_is_never_retried() -> None:
    result: dict[str, str] = retry_with_answers(["422", "200"])
    assert result["tries"] == "1" and result["status_code"] == "422", "a 4xx is never retried"


def test_retry_8_the_waits_grow_0_1_then_0_2() -> None:
    record: dict[str, list[float]] = {"waits": []}
    count: dict[str, int] = {"tries": 0}

    async def busy() -> dict[str, str]:
        count["tries"] += 1
        return {"status_code": "503", "id": "", "problem": "busy"}

    async def write_down(seconds: float) -> None:
        record["waits"] = record["waits"] + [seconds]

    asyncio.run(send_with_retry(busy, write_down, 3, 0.1))
    assert record["waits"] == [0.1, 0.2], "waits double, and only between tries"


# Step 18: the idempotency key (the learner's rows 9 and 10): made from the issue and the recipient
def test_key_9_is_the_issue_name_and_the_recipient() -> None:
    assert idempotency_key("issues/issue-01.md", "ayesha.khan@example.com") == "issue-01/ayesha.khan@example.com"


def test_key_10_another_recipient_gets_another_key() -> None:
    first: str = idempotency_key("issues/issue-01.md", "ayesha.khan@example.com")
    assert idempotency_key("issues/issue-01.md", "omar@example.com") != first, "one key per recipient"


# (By hand, against the practice server: the same key twice sends one email, and the same key with another subject
#  gets a 409 "The idempotency key was used with a different request".)


# Step 18 Modify (the learner's lines): every retry is written down in the result's "log", one line per retry
def test_log_shows_each_retry_with_its_try_number_and_wait() -> None:
    result: dict[str, str] = retry_with_answers(["503", "503", "200"])
    assert result["log"].splitlines() == ["try 2 after waiting 0.1 seconds", "try 3 after waiting 0.2 seconds"]


def test_no_retry_means_no_log_line() -> None:
    assert retry_with_answers(["200"])["log"] == "", "a first-try success has nothing to log"


# Step 18 Check findings (the learner's rows 11 and 12). A fake network (httpx.MockTransport) stands in for the server:
# it answers every request with the function below, so no server is needed.
def send_through_fake_network(answer: httpx.MockTransport) -> dict[str, str]:
    settings: dict[str, str] = {"url": "http://localhost:4000", "key": "re_practice"}
    body: dict[str, str] = {"from": "onboarding@resend.dev", "to": "delivered@resend.dev", "subject": "Hi", "text": "Hi there"}
    return asyncio.run(send_email_async(settings, body, "issue-01/delivered@resend.dev", answer))


def test_check_11_a_connection_that_drops_is_no_connection_with_one_sentence() -> None:
    def drop(request: httpx.Request) -> httpx.Response:
        raise httpx.RemoteProtocolError("Server disconnected without sending a response.", request=request)

    result: dict[str, str] = send_through_fake_network(httpx.MockTransport(drop))
    assert result["status_code"] == "", "treated like no connection, so it is retried"
    assert result["problem"] == "The connection to http://localhost:4000 dropped before the answer came."


def test_check_12_a_503_with_a_web_page_still_counts_as_503() -> None:
    def busy_page(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="<html><body>Service Unavailable</body></html>")

    result: dict[str, str] = send_through_fake_network(httpx.MockTransport(busy_page))
    assert result["status_code"] == "503", "the status code is read even when the body is not JSON"
    assert result["problem"] == "The server is busy right now (503). Try again later."  # the learner changed this answer in Step 19 Modify


# Step 19: the send also writes outbox/sent.json (each email's id, recipient and status), and `mailroom report`
# prints how many each group got, and any failures. The learner's case: after a send to all 24, the report says
# 8 per group and no failures. The send is faked here (no server needed): every one of the 24 answers 200 with an id.
# (By hand: after `uv run mailroom send issues/issue-01.md --run-date 2026-12-07`, `uv run mailroom report` prints
# tea-curious 8, gift-buyers 8, daily-drinkers 8 and "no failures", and exits 0.)
def a_send_to_all_24(everyone: list[Subscriber]) -> None:
    issue: Issue = Issue(read_subscribers("issues/issue-01.md"))
    entries: list[dict[str, str]] = [plan_entry(issue, subscriber, "2026-12-07") for subscriber in everyone]
    results: list[dict[str, str]] = [
        {"status_code": "200", "id": "fake-id-" + entry["to"], "problem": "", "log": ""} for entry in entries
    ]
    write_sent(sent_records(entries, results), "outbox/report-test")


def test_the_send_writes_sent_json_with_each_emails_id_recipient_and_status() -> None:
    a_send_to_all_24(parse_subscribers(read_subscribers("data/subscribers.csv")))
    sent: list[dict[str, str]] = json.loads(read_subscribers("outbox/report-test/sent.json"))
    assert len(sent) == 24, "one record per email: 24"
    assert sent[0] == {"id": "fake-id-ayesha.khan@example.com", "to": "ayesha.khan@example.com", "status": "sent"}


def test_after_a_send_to_all_24_the_report_says_8_per_group_and_no_failures() -> None:
    everyone: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    a_send_to_all_24(everyone)
    records: list[SentRecord] = read_sent(read_subscribers("outbox/report-test/sent.json"))  # read back through the model
    assert sent_per_group(records, everyone) == {"tea-curious": 8, "gift-buyers": 8, "daily-drinkers": 8}
    assert failed_recipients(records) == [], "no failures"


# Step 19 Modify (the learner's own change, a second pull request): the report also shows the total, and each failure
# with its reason, in words a person can read. Her answers:
# - all 24 sent: "total sent: 24" and "no failures"
# - Tom fails with a 503: gift-buyers 7, "total sent: 23",
#   "failed: tom.becker@example.com: The server is busy right now (503). Try again later."
# - a 503 says "The server is busy right now (503). Try again later." (test_check_12's answer, changed by her)
# - a 429 says "Too many emails at once (429). Try again later, or send fewer with --at-once."
# (By hand: `uv run mailroom report` prints "total sent: N" after the groups, and "failed: <address>: <reason>".)
def test_after_a_send_to_all_24_the_total_sent_is_24() -> None:
    everyone: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    a_send_to_all_24(everyone)
    records: list[SentRecord] = read_sent(read_subscribers("outbox/report-test/sent.json"))
    assert total_sent(records) == 24
    assert failure_lines(records) == [], "no failures"


def test_when_tom_gets_a_503_the_report_shows_23_sent_and_his_reason() -> None:
    everyone: list[Subscriber] = parse_subscribers(read_subscribers("data/subscribers.csv"))
    issue: Issue = Issue(read_subscribers("issues/issue-01.md"))
    entries: list[dict[str, str]] = [plan_entry(issue, subscriber, "2026-12-07") for subscriber in everyone]
    results: list[dict[str, str]] = [
        {"status_code": "200", "id": "fake-id-" + entry["to"], "problem": "", "log": ""} for entry in entries
    ]
    busy: str = "The server is busy right now (503). Try again later."
    results[1] = {"status_code": "503", "id": "", "problem": busy, "log": ""}  # entries[1] is Tom, a gift-buyer
    write_sent(sent_records(entries, results), "outbox/report-test-tom")
    records: list[SentRecord] = read_sent(read_subscribers("outbox/report-test-tom/sent.json"))
    assert sent_per_group(records, everyone) == {"tea-curious": 8, "gift-buyers": 7, "daily-drinkers": 8}
    assert total_sent(records) == 23
    assert failure_lines(records) == ["tom.becker@example.com: " + busy]


def test_a_429_says_too_many_at_once_in_plain_words() -> None:
    def too_many(request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, text="")

    result: dict[str, str] = send_through_fake_network(httpx.MockTransport(too_many))
    assert result["status_code"] == "429"
    assert result["problem"] == "Too many emails at once (429). Try again later, or send fewer with --at-once."

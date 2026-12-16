# sdk_sending.py: the same one-email send as send_email in sending.py, but written with the email company's own
# package (its SDK, `resend`). Kept side by side so we can compare what the SDK does for us, and what it leaves to us.

import resend
from resend.exceptions import ResendError

from mailroom.sending import is_localhost


def send_email_with_sdk(settings: dict[str, str], body: dict[str, str]) -> dict[str, str]:
    """Promise: POST the body once through the resend SDK, to the practice server only.
    Gives back the new email's id and "problem": "" when it worked, otherwise the SDK's error message."""
    if not is_localhost(settings["url"]):  # our guard: the SDK on its own would go to the REAL api.resend.com
        return {"id": "", "problem": "I only send to a server on localhost, not " + settings["url"] + "."}
    resend.api_url = settings["url"]  # where the SDK sends its requests
    resend.api_key = settings["key"]
    try:
        answer: resend.Emails.SendResponse = resend.Emails.send(
            {"from": body["from"], "to": body["to"], "subject": body["subject"], "text": body["text"]}
        )
    except ResendError as error:  # the SDK turns a refusal into an error
        return {"id": "", "problem": error.message}
    return {"id": answer["id"], "problem": ""}

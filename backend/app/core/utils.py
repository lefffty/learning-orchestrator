import re


def check_email(email: str) -> re.Match[str] | None:
    pattern = r"^[0-9a-zA-Z._+-]+@[0-9a-zA-Z._+-]+\.[0-9a-zA-Z._+-]+$"
    match = re.match(pattern, email)
    return match

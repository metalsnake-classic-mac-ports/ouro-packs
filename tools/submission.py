"""The library's Actions around a submission: the pack's link in the issue,
the maintainer's command in a comment, the texts of the answers.

Everything here reads text strangers wrote (the issue, the report of their
pack); it only reads it, picks out what matches a strict pattern and
writes Markdown. The workflows pass that text in environment variables,
never in the command line or the script.

  submission.py url            ISSUE_BODY -> the pack's download link
  submission.py command        COMMENT_BODY -> "approve <hash>", "reject" or nothing
  submission.py reason         COMMENT_BODY -> the reason after /reject
  submission.py comment REPORT the answer to a submission (Markdown)
  submission.py notes REPORT   the release notes of an approved pack
  submission.py no-pack        the answer when the issue has no link
  submission.py not-fetched    the answer when the link could not be downloaded
"""

import json
import os
import re
import sys

# An attachment of the issue, or a download of a release in a GitHub
# repository (for packs over the attachments' 25 MB).
ATTACHMENT = r"https://github\.com/user-attachments/files/\d+/[A-Za-z0-9._-]+\.zip"
RELEASE = r"https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9._-]+/releases/download/[A-Za-z0-9._+-]+/[A-Za-z0-9._-]+\.zip"
LINK = re.compile(f"({ATTACHMENT}|{RELEASE})")

# The first 12 hex digits of the pack's SHA-256 name the pack approved.
HASH_LENGTH = 12
COMMAND = re.compile(r"\A\s*/(approve|reject)\b[ \t]*([^\n]*)")

FORMAT_LINK = "https://github.com/metalsnake-classic-mac-ports/ouro-packs/blob/main/FORMAT.md"


def pack_link(body):
    """The first link to a zip the library may fetch, or None."""
    match = LINK.search(body or "")
    return match.group(1) if match else None


def command(body):
    """("approve", hash), ("reject", reason) or None."""
    match = COMMAND.match(body or "")
    if not match:
        return None
    word, rest = match.group(1), match.group(2).strip()
    if word == "approve":
        digits = rest.split()[0].lower() if rest else ""
        if re.fullmatch(f"[0-9a-f]{{{HASH_LENGTH}}}", digits):
            return ("approve", digits)
        return None
    return ("reject", rest)


def markdown_text(text):
    """Text from a pack, safe to show in a comment: no Markdown, no HTML,
    no mentions, on one line, not too long."""
    text = " ".join(str(text).split())[:300]
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"([\\`*_{}\[\]()#+!|~])", r"\\\1", text)
    return text.replace("@", "@​")


def size_text(size):
    """A size in bytes as MB, or KB below 1 MB."""
    if size >= 1_000_000:
        return f"{size / 1_000_000:.1f} MB"
    return f"{max(1, round(size / 1000))} KB"


def file_list(paths, limit=40):
    lines = [f"- `{markdown_text(path).replace(chr(96), '')}`" for path in paths[:limit]]
    if len(paths) > limit:
        lines.append(f"- ... and {len(paths) - limit} more")
    return "\n".join(lines)


def comment(report):
    manifest = report.get("manifest") or {}
    lines = []
    if report["ok"]:
        lines.append("**The pack passed the checks.** It waits for the review now.")
    else:
        lines.append(f"**The pack did not pass the checks.** Please fix what is listed and edit this issue with the new zip; the checks run again then. The format: {FORMAT_LINK}")
    lines.append("")
    if manifest:
        lines.append("| | |")
        lines.append("|---|---|")
        for key, label in [("name", "Name"), ("id", "Id"), ("version", "Version"), ("kind", "Kind"), ("game", "Game"), ("port", "Port versions"), ("licence", "Licence")]:
            lines.append(f"| {label} | {markdown_text(manifest.get(key, ''))} |")
        lines.append(f"| Authors | {markdown_text(', '.join(manifest.get('authors', [])))} |")
        lines.append(f"| Size | {size_text(report['size'])} |")
        if report.get("catalogue"):
            lines.append(f"| Checked against | {markdown_text(report['catalogue'])} |")
        lines.append("")
    if report["problems"]:
        lines.append("Problems:")
        lines.append("")
        lines.extend(f"- {markdown_text(problem)}" for problem in report["problems"][:50])
        lines.append("")
    if report["replaced"]:
        lines.append(f"<details><summary>Replaces {len(report['replaced'])} of the game's files</summary>\n")
        lines.append(file_list(report["replaced"]))
        lines.append("\n</details>\n")
    if report["added"]:
        lines.append(f"<details><summary>Brings {len(report['added'])} files of its own</summary>\n")
        lines.append(file_list(report["added"]))
        lines.append("\n</details>\n")
    if report["left_out"]:
        lines.append(f"Left out (added by zip tools): {len(report['left_out'])} files.")
        lines.append("")
    if report["ok"]:
        digits = report["sha256"][:HASH_LENGTH]
        lines.append(f"Maintainer: to approve exactly this zip, comment `/approve {digits}`; to reject, `/reject` and the reason.")
    return "\n".join(lines) + "\n"


def notes(report, issue):
    manifest = report["manifest"]
    return (
        f"{markdown_text(manifest['name'])} {manifest['version']}, a {manifest['kind']} for {manifest['game']} "
        f"(port versions {markdown_text(manifest['port'])}).\n\n"
        f"By {markdown_text(', '.join(manifest['authors']))}; licence {markdown_text(manifest['licence'])}.\n\n"
        f"{markdown_text(manifest['description'])}\n\n"
        f"Submitted in #{int(issue)}. SHA-256: `{report['sha256']}`\n"
    )


NO_PACK = f"""**No pack found in this issue.** Attach the zip (drag it into the issue, up to 25 MB), or give the link to it as a download of a release in your own GitHub repository (`https://github.com/you/repository/releases/download/...zip`, up to 50 MB). Then edit the issue; the checks run again. The format: {FORMAT_LINK}
"""

NOT_FETCHED = """**The pack could not be downloaded** (the link does not work, or the file is larger than 50 MB). Please check the link and edit the issue.
"""


def main(arguments):
    if not arguments:
        sys.exit(__doc__)
    what = arguments[0]
    if what == "url":
        link = pack_link(os.environ.get("ISSUE_BODY", ""))
        if not link:
            sys.exit(1)
        print(link)
    elif what == "command":
        found = command(os.environ.get("COMMENT_BODY", ""))
        if found and found[0] == "approve":
            print(f"approve {found[1]}")
        elif found:
            print("reject")
    elif what == "reason":
        found = command(os.environ.get("COMMENT_BODY", ""))
        reason = found[1] if found and found[0] == "reject" else ""
        print(markdown_text(reason) or "No reason given.")
    elif what == "comment":
        with open(arguments[1], encoding="utf-8") as file:
            print(comment(json.load(file)), end="")
    elif what == "notes":
        with open(arguments[1], encoding="utf-8") as file:
            print(notes(json.load(file), arguments[2]), end="")
    elif what == "no-pack":
        print(NO_PACK, end="")
    elif what == "not-fetched":
        print(NOT_FETCHED, end="")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])

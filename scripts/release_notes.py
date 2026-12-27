#  Copyright 2018-Present The CloudEvents Authors
#
#    Licensed under the Apache License, Version 2.0 (the "License"); you may
#    not use this file except in compliance with the License. You may obtain
#    a copy of the License at
#
#         http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
#    WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the
#    License for the specific language governing permissions and limitations
#    under the License.

"""Extract the GitHub release notes of a version from CHANGELOG.md.

Uses only the standard library, so the release workflow can run it without
installing the project.
"""

import argparse
import re
import sys
from pathlib import Path

REPOSITORY_URL = "https://github.com/cloudevents/sdk-python"

_LINK_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s+\S+")
_RELATIVE_LINK = re.compile(r"\]\((?![a-z][a-z0-9+.-]*:|[#/])(?:\./)?", re.IGNORECASE)
_BLOCK_START = re.compile(r"\s*(?:[-*+]|\d+\.)\s|#|```")


class ReleaseNotesError(Exception):
    """The changelog can't provide notes for the requested version."""


def _section(lines: list[str], version: str) -> list[str]:
    heading = f"## [{version}]"
    start = next((i for i, line in enumerate(lines) if line.startswith(heading)), None)
    if start is None:
        raise ReleaseNotesError(f"CHANGELOG has no section for version {version}")
    if not re.search(r"\d{4}-\d{2}-\d{2}\s*$", lines[start]):
        raise ReleaseNotesError(f"CHANGELOG section {version} has no release date")
    section = []
    for line in lines[start + 1 :]:
        if line.startswith("## "):
            break
        section.append(line)
    return section


def _unwrap(lines: list[str]) -> list[str]:
    """Join wrapped lines: GitHub renders each newline in a release as a line break."""
    result: list[str] = []
    in_code = False
    for line in lines:
        is_fence = line.lstrip().startswith("```")
        continues = (
            not in_code
            and line.strip()
            and result
            and result[-1].strip()
            and not result[-1].startswith("#")
            and not result[-1].lstrip().startswith("```")
            and not _BLOCK_START.match(line)
            and not is_fence
        )
        if continues:
            result[-1] = f"{result[-1].rstrip()} {line.strip()}"
        else:
            result.append(line)
        if is_fence:
            in_code = not in_code
    return result


def release_notes(changelog: str, version: str) -> str:
    """
    Return the changelog section of a version as self-contained Markdown.

    :param changelog: Full text of the changelog.
    :param version: Version as written in the changelog and used as the Git tag.
    :raises ReleaseNotesError: If the section is missing, undated or empty.
    """
    lines = changelog.splitlines()
    definitions = {
        match[1]: line for line in lines if (match := _LINK_DEFINITION.match(line))
    }
    section = [
        line for line in _section(lines, version) if not _LINK_DEFINITION.match(line)
    ]
    if not any(line.strip() and not line.startswith("#") for line in section):
        raise ReleaseNotesError(f"CHANGELOG section {version} is empty")

    body = "\n".join(_unwrap(section)).strip()
    body = _RELATIVE_LINK.sub(f"]({REPOSITORY_URL}/blob/{version}/", body)
    used = [line for label, line in definitions.items() if f"[{label}]" in body]
    return "\n".join([body, "", *used] if used else [body]) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("--changelog", type=Path, default=Path("CHANGELOG.md"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        notes = release_notes(args.changelog.read_text(encoding="utf-8"), args.version)
    except ReleaseNotesError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    args.output.write_text(notes, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

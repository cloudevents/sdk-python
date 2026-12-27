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

from pathlib import Path

import pytest
from release_notes import ReleaseNotesError, main, release_notes

CHANGELOG = """\
# Changelog

## [Unreleased]

### Added

- Not released yet. ([#9])

## [2.0.0] — 2026-03-24

### Added

- Added a [binding][spec]
  over two lines. ([#2])
- See [migration](./MIGRATION.md), [guide](docs/guide.md) and
   [site](https://example.com).

[spec]: https://example.com/spec

## [2.0.0-alpha1] — 2026-03-01

### Fixed

- Fixed `values[0]`. ([#1])

## [1.0.0] - 2020-01-01

### Changed

## [0.1.0] - 2019-01-01
- Initial release

[Unreleased]: https://example.com/compare/2.0.0...HEAD
[2.0.0]: https://example.com/compare/1.0.0...2.0.0
[#1]: https://example.com/pull/1
[#2]: https://example.com/pull/2
[#9]: https://example.com/pull/9
"""


def test_extracts_self_contained_section() -> None:
    blob = "https://github.com/cloudevents/sdk-python/blob/2.0.0"
    assert release_notes(CHANGELOG, "2.0.0") == (
        "### Added\n"
        "\n"
        "- Added a [binding][spec] over two lines. ([#2])\n"
        f"- See [migration]({blob}/MIGRATION.md), [guide]({blob}/docs/guide.md) and "
        "[site](https://example.com).\n"
        "\n"
        "[spec]: https://example.com/spec\n"
        "[#2]: https://example.com/pull/2\n"
    )


def test_does_not_confuse_prerelease_with_final_version() -> None:
    notes = release_notes(CHANGELOG, "2.0.0-alpha1")
    assert "Fixed `values[0]`" in notes
    assert "binding" not in notes


def test_last_section_excludes_link_footer() -> None:
    assert release_notes(CHANGELOG, "0.1.0") == "- Initial release\n"


@pytest.mark.parametrize("version", ["3.0.0", "2.0", "2x0.0"])
def test_missing_section(version: str) -> None:
    with pytest.raises(ReleaseNotesError, match="no section"):
        release_notes(CHANGELOG, version)


def test_section_with_only_headings_is_empty() -> None:
    with pytest.raises(ReleaseNotesError, match="is empty"):
        release_notes(CHANGELOG, "1.0.0")


def test_undated_section() -> None:
    with pytest.raises(ReleaseNotesError, match="no release date"):
        release_notes("## [3.0.0]\n\n- Something\n", "3.0.0")


def test_main_writes_utf8_file(tmp_path: Path) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text("## [1.0.0] — 2026-01-01\n- Añadido\n", encoding="utf-8")
    output = tmp_path / "notes.md"
    args = ["1.0.0", "--changelog", str(changelog), "--output", str(output)]
    assert main(args) == 0
    assert output.read_text(encoding="utf-8") == "- Añadido\n"


def test_main_reports_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(CHANGELOG, encoding="utf-8")
    output = tmp_path / "notes.md"
    args = ["3.0.0", "--changelog", str(changelog), "--output", str(output)]
    assert main(args) == 1
    assert "3.0.0" in capsys.readouterr().err
    assert not output.exists()

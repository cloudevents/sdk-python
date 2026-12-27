# Releasing CloudEvents SDK for Python

This repository is configured to automatically publish the corresponding [PyPI
package](https://pypi.org/project/cloudevents/), GitHub tag and
[GitHub release](https://github.com/cloudevents/sdk-python/releases) via GitHub Actions.

To release a new CloudEvents SDK, contributors should, in one pull request:

1. Bump `__version__` in `src/cloudevents/__init__.py` to reflect the new release version.
2. In `CHANGELOG.md`, move the `[Unreleased]` entries to a new `## [<version>] — <YYYY-MM-DD>`
   section, using exactly the same version, and update the comparison links at the bottom.

The changelog section becomes the text of the GitHub release. If it is missing, undated or
empty, the workflow fails before anything is published. To preview the text, run:

```bash
python scripts/release_notes.py <version> --output notes.md
```

On merge, the action
will automatically build and release to PyPI. This action gets called on all pushes to main
(such as a version branch being merged into main), but skips publishing and tagging when a
Git tag matching `__version__` already exists. Changes made after a release require a new
version number to be published.

After a version update is merged, a GitHub tag for the new cloudevents version is created
using `__version__`.
If publishing succeeds but tag creation fails, verify the published release and restore its
tag at the release commit before subsequent pushes; otherwise PyPI will reject the repeat
upload.

Once the tag exists, a GitHub release is created with the changelog section and the
published wheel and source distribution. Versions with a suffix, such as `2.0.0-alpha6`, are
marked as pre-releases. If only this step fails, use "Re-run failed jobs" on that workflow
run; a new push doesn't retry it, because the tag already exists.

View the GitHub workflow [pypi-release.yml](.github/workflows/pypi-release.yml) for
more information.

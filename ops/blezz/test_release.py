import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from release import fork_changes, next_tag, pull_request_notes, upstream_range


def upstream_release(tag):
    return {"tag_name": tag, "body": f"Official notes for {tag}"}


class ReleaseTests(unittest.TestCase):
    def test_first_revision_and_same_base_increment(self):
        self.assertEqual(next_tag(["blezz-v1.0.0"], "0.1.18"), "blezz-v0.1.18-r1")
        self.assertEqual(
            next_tag(["blezz-v0.1.18-r2", "blezz-v0.1.18-r10"], "0.1.18"),
            "blezz-v0.1.18-r11",
        )

    def test_new_base_resets_revision_and_regression_is_rejected(self):
        tags = ["blezz-v0.1.18-r7"]
        self.assertEqual(next_tag(tags, "0.1.23"), "blezz-v0.1.23-r1")
        with self.assertRaises(ValueError):
            next_tag(tags, "0.1.17")

    def test_every_published_server_release_in_the_range(self):
        releases = list(map(upstream_release, [
            "v0.1.18", "v0.1.17", "desktop-v0.8.19", "v0.1.15", "v0.1.14",
            "v0.1.13", "v0.1.19",
        ]))
        result = upstream_range(releases, "0.1.13", "0.1.18")
        self.assertEqual([r["tag_name"] for r in result], [
            "v0.1.14", "v0.1.15", "v0.1.17", "v0.1.18",
        ])
        self.assertEqual(upstream_range(releases, "0.1.18", "0.1.18"), [])
        with self.assertRaises(ValueError):
            upstream_range(releases, "0.1.13", "0.1.16")

    def test_pull_requests_are_limited_to_the_release_range_and_skip_upstream_syncs(self):
        def pull(number, commit, *, branch="feature", merged=True):
            return {
                "number": number,
                "title": f"Update [feature] {number}",
                "head": {"ref": branch},
                "merge_commit_sha": commit,
                "merged_at": "2026-12-10T00:00:00Z" if merged else None,
            }

        pulls = [
            pull(9, "release-head"),
            pull(8, "later"),
            pull(7, "sync", branch="sync/agentes-v0.1.29"),
            pull(6, "previous-release"),
            pull(5, "closed", merged=False),
            pull(4, "first"),
        ]
        self.assertEqual(
            pull_request_notes(pulls, ["first", "closed", "sync", "release-head"]),
            [
                r"Update \[feature\] 4 ([#4](https://github.com/blezzbr/blezz-agentes-chat/pull/4))",
                r"Update \[feature\] 9 ([#9](https://github.com/blezzbr/blezz-agentes-chat/pull/9))",
            ],
        )

    def test_nonempty_manual_notes_override_automatic_notes(self):
        with TemporaryDirectory() as directory, patch("release.gh") as gh:
            path = Path(directory) / "changes.json"
            path.write_text(json.dumps({"changes": ["Manual note"]}))
            args = SimpleNamespace(changes=str(path), auto_changes=True)
            self.assertEqual(fork_changes(args, "previous-release"), ["Manual note"])
            gh.assert_not_called()

    def test_empty_manual_notes_select_the_git_range_in_automatic_mode(self):
        with (
            TemporaryDirectory() as directory,
            patch("release.subprocess.run") as run,
            patch("release.subprocess.check_output", return_value="sync\n") as rev_list,
            patch("release.gh", return_value=[]) as gh,
        ):
            path = Path(directory) / "changes.json"
            path.write_text('{"changes": []}')
            args = SimpleNamespace(changes=str(path), auto_changes=True, ref="target")
            run.return_value.returncode = 0
            self.assertEqual(fork_changes(args, "previous-release"), [])
            rev_list.assert_called_once_with(
                ["git", "rev-list", "--first-parent", "--reverse", "previous-release..target"],
                text=True,
            )
            gh.assert_called_once_with(
                "repos/blezzbr/blezz-agentes-chat/pulls?state=closed&base=main&per_page=100", pages=True
            )


if __name__ == "__main__":
    unittest.main()

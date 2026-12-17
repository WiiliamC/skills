import argparse
import contextlib
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/worktree.py"
spec = importlib.util.spec_from_file_location("worktree", SCRIPT)
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)


class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="worktree-tests-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "repo with spaces"
        self.root.mkdir()
        self.git("init", "-b", "develop")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("config", "commit.gpgsign", "false")
        (self.root / ".gitignore").write_text("output/\n")
        (self.root / "file").write_text("base\n")
        self.git("add", ".")
        self.git("commit", "-m", "initial")
        self.args = argparse.Namespace(
            branch="feat_test",
            project_root=self.root,
            base_branch="develop",
            worktree_path=None,
            check=False,
            artifacts_reviewed=False,
        )
        self.task = self.root / ".worktree" / "feat_test"
        self.output = contextlib.redirect_stdout(io.StringIO())
        self.output.__enter__()
        self.addCleanup(self.output.__exit__, None, None, None)

    def git(self, *args):
        return w.git(self.root, *args)

    def create(self):
        w.create(self.args, w.validate(self.args))

    def remove(self):
        w.remove(self.args, w.validate(self.args))

    def assert_present(self):
        self.assertTrue(self.task.is_dir())
        self.assertEqual(
            len(
                [
                    e
                    for e in w.entries(self.root)
                    if e.get("branch") == "refs/heads/feat_test"
                ]
            ),
            1,
        )

    def test_legacy_listing_preserves_registration_and_lock(self):
        self.create()
        self.git("worktree", "lock", "--reason", "in use", str(self.task))
        original = w.git
        help_result = subprocess.CompletedProcess([], 129, b"usage: git worktree list --porcelain", b"")
        output = original(self.root, "worktree", "list", "--porcelain")
        with patch.object(w.subprocess, "run", return_value=help_result), patch.object(w, "git", return_value=output) as run_git:
            records = w.entries(self.root)
        run_git.assert_called_once_with(self.root, "worktree", "list", "--porcelain")
        task = next(e for e in records if e["worktree"] == str(self.task))
        self.assertEqual(task["branch"], "refs/heads/feat_test")
        self.assertEqual(task["locked"], "in use")

    def test_null_listing_preserves_newline_path(self):
        output = b"worktree /tmp/a\nb\0HEAD abc\0detached\0\0"
        help_result = subprocess.CompletedProcess([], 129, b"  -z  terminate with NUL", b"")
        with patch.object(w.subprocess, "run", return_value=help_result), patch.object(w, "git", return_value=output) as run_git:
            self.assertEqual(w.entries(self.root)[0]["worktree"], "/tmp/a\nb")
        run_git.assert_called_once_with(self.root, "worktree", "list", "--porcelain", "-z")

    def test_legacy_ambiguous_path_refused(self):
        help_result = subprocess.CompletedProcess([], 129, b"usage", b"")
        with patch.object(w.subprocess, "run", return_value=help_result), patch.object(w, "git", return_value=b"worktree /tmp/a\nb\nHEAD abc\n\n"), self.assertRaisesRegex(w.CheckError, "Ambiguous"):
            w.entries(self.root)

    def test_desktop_branch_and_external_path(self):
        self.args.branch = "codex/feat-search"
        task = self.root.parent / "feat-search" / self.root.name
        self.args.worktree_path = task
        self.create()
        self.assertTrue(task.is_dir())
        self.args.worktree_path = None
        self.remove()
        self.assertFalse(task.exists())

    def test_reject_nested_task_name(self):
        self.args.branch = "codex/one/two"
        with self.assertRaises(w.CheckError):
            self.create()

    def test_non_main_full_lifecycle(self):
        self.create()
        self.assertEqual(
            w.local_commit(self.root, "develop"), w.local_commit(self.root, "feat_test")
        )
        self.args.check = True
        self.remove()
        self.assert_present()
        self.args.check = False
        self.remove()
        self.assertFalse(self.task.exists())
        self.assertNotIn(
            b"refs/heads/feat_test", self.git("for-each-ref", "--format=%(refname)")
        )

    def test_explicit_base_not_current_head(self):
        self.git("checkout", "-b", "other")
        (self.root / "file").write_text("different")
        self.git("commit", "-am", "other")
        self.create()
        self.assertEqual((self.task / "file").read_text(), "base\n")

    def test_unmerged_refusal_preserves_files(self):
        self.create()
        (self.task / "file").write_text("new")
        w.git(self.task, "commit", "-am", "new")
        with self.assertRaises(w.CheckError):
            self.remove()
        self.assertEqual((self.task / "file").read_text(), "new")
        self.git("merge", "--no-ff", "feat_test", "-m", "merge")
        self.remove()

    def test_dirty_and_untracked_refusal(self):
        self.create()
        (self.task / "file").write_text("dirty")
        self.args.artifacts_reviewed = True
        with self.assertRaises(w.CheckError):
            self.remove()
        self.assertEqual((self.task / "file").read_text(), "dirty")
        w.git(self.task, "checkout", "--", "file")
        (self.task / "new").write_text("keep")
        with self.assertRaises(w.CheckError):
            self.remove()
        self.assertEqual((self.task / "new").read_text(), "keep")

    def test_ignored_requires_review(self):
        self.create()
        (self.task / "output").mkdir()
        (self.task / "output/data").write_text("result")
        with self.assertRaises(w.CheckError):
            self.remove()
        self.assertEqual((self.task / "output/data").read_text(), "result")
        self.args.artifacts_reviewed = True
        self.remove()
        self.assertFalse(self.task.exists())

    def test_lock_refusal(self):
        self.create()
        self.git("worktree", "lock", str(self.task))
        with self.assertRaises(w.CheckError):
            self.remove()
        self.assert_present()

    def test_duplicate_branch_and_path_refusal(self):
        self.create()
        with self.assertRaises(w.CheckError):
            self.create()
        self.args.branch = "feat_other"
        self.args.worktree_path = self.task
        with self.assertRaises(w.CheckError):
            self.create()
        self.assert_present()

    def test_existing_and_symlink_path_refusal(self):
        self.args.worktree_path = self.root.parent / "existing"
        self.args.worktree_path.mkdir()
        (self.args.worktree_path / "keep").write_text("keep")
        with self.assertRaises(w.CheckError):
            self.create()
        link = self.root.parent / "redirect"
        link.symlink_to(self.args.worktree_path, target_is_directory=True)
        self.args.worktree_path = link / "task"
        with self.assertRaises(w.CheckError):
            self.create()
        self.assertFalse((link / "task").exists())

    def test_custom_in_repository_path(self):
        self.task = self.root / "tasks" / "nested" / "feat_test"
        self.args.worktree_path = self.task
        self.create()
        self.assert_present()
        self.args.worktree_path = None
        self.remove()
        self.assertFalse(self.task.exists())

    def test_root_and_git_metadata_refused(self):
        for path in (self.root, self.root / ".git" / "nested"):
            with self.subTest(path=path):
                self.args.worktree_path = path
                with self.assertRaises(w.CheckError):
                    self.create()

    def test_invalid_branch_and_root(self):
        self.args.branch = "../escape"
        with self.assertRaises(w.CheckError):
            w.validate(self.args)
        self.args.branch = "develop"
        with self.assertRaises(w.CheckError):
            w.validate(self.args)
        self.args.branch = "feat_test"
        self.args.project_root = self.root / "nested"
        self.args.project_root.mkdir()
        with self.assertRaises(w.CheckError):
            w.validate(self.args)

    def test_missing_base(self):
        self.args.base_branch = "missing"
        with self.assertRaises(w.CheckError):
            self.create()
        self.assertFalse(self.task.exists())

    def test_source_worktree_refusal(self):
        self.create()
        self.args.project_root = self.task
        with self.assertRaises(w.CheckError):
            self.remove()
        self.assert_present()

    def test_primary_worktree_refusal(self):
        self.git("checkout", "-b", "feat_test")
        with self.assertRaises(w.CheckError):
            w.target(self.root, self.args)
        self.assertTrue((self.root / "file").exists())

    def test_changed_state_between_checks(self):
        self.create()
        real_inspect = w.inspect
        count = 0

        def mutate(root, args):
            nonlocal count
            count += 1
            if count == 2:
                (self.task / "output").mkdir()
                (self.task / "output/new").write_text("new artifact")
            return real_inspect(root, args)

        self.args.artifacts_reviewed = True
        with patch.object(w, "inspect", side_effect=mutate), self.assertRaises(
            w.CheckError
        ):
            self.remove()
        self.assert_present()

    def test_registration_resolves_custom_path(self):
        self.args.worktree_path = self.root.parent / "custom worktree"
        self.create()
        self.task = self.args.worktree_path
        self.args.worktree_path = None
        self.remove()
        self.assertFalse(self.task.exists())

    def test_wrapper(self):
        result = subprocess.run(
            [
                "bash",
                str(SCRIPT.parent / "add_worktree.sh"),
                "feat_test",
                "--project-root",
                str(self.root),
                "--base-branch",
                "develop",
            ],
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_present()
        result = subprocess.run(
            ["bash", str(SCRIPT.parent / "remove_worktree.sh"), "feat_test",
             "--project-root", str(self.root), "--base-branch", "develop"],
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse(self.task.exists())

    def test_in_progress_operation(self):
        self.create()
        marker = Path(
            os.fsdecode(
                w.git(self.task, "rev-parse", "--git-path", "MERGE_HEAD")
            ).strip()
        )
        marker.write_bytes(w.local_commit(self.root, "develop") + b"\n")
        with self.assertRaises(w.CheckError):
            self.remove()
        self.assert_present()

    def test_project_created_slash_branch(self):
        self.args.branch = "feature/search"
        self.git("worktree", "add", "-b", self.args.branch, str(self.task), "develop")
        self.remove()
        self.assertFalse(self.task.exists())

    def test_initialized_submodule_refusal(self):
        sub = self.root.parent / "sub"
        sub.mkdir()
        w.git(sub, "init")
        w.git(sub, "config", "user.name", "Test")
        w.git(sub, "config", "user.email", "test@example.invalid")
        (sub / ".gitignore").write_text("results/\n")
        w.git(sub, "add", ".")
        w.git(sub, "-c", "commit.gpgsign=false", "commit", "-m", "initial")
        self.git(
            "-c", "protocol.file.allow=always", "submodule", "add", str(sub), "module"
        )
        self.git("commit", "-am", "add submodule")
        self.create()
        w.git(
            self.task,
            "-c",
            "protocol.file.allow=always",
            "submodule",
            "update",
            "--init",
        )
        w.git(self.task, "config", "submodule.module.ignore", "all")
        (self.task / "module/results").mkdir()
        (self.task / "module/results/valuable").write_text("preserve")
        (self.task / "output").mkdir()
        (self.task / "output/log").write_text("reviewed")
        self.args.artifacts_reviewed = True
        with self.assertRaisesRegex(w.CheckError, "Initialized submodules"):
            self.remove()
        self.assertEqual(
            (self.task / "module/results/valuable").read_text(), "preserve"
        )

    def test_reference_cas_preserves_concurrent_update(self):
        self.create()
        original = w.git

        def move_ref(root, *args):
            if args[:2] == ("update-ref", "-d"):
                new = (
                    original(
                        self.root,
                        "-c",
                        "user.name=Test",
                        "-c",
                        "user.email=test@example.invalid",
                        "commit-tree",
                        "develop^{tree}",
                        "-p",
                        "develop",
                        "-m",
                        "concurrent",
                    )
                    .strip()
                    .decode()
                )
                original(self.root, "update-ref", "refs/heads/feat_test", new)
            return original(root, *args)

        with patch.object(w, "git", side_effect=move_ref), self.assertRaises(
            w.CheckError
        ):
            self.remove()
        self.assertNotEqual(
            w.local_commit(self.root, "feat_test"), w.local_commit(self.root, "develop")
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)

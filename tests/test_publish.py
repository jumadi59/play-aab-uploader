import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
import publish


class PublishTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.aab = self.root / "example.aab"
        self.aab.write_bytes(b"mock")
        self.key = self.root / "test.json"
        self.key.write_text("{}")
        self.argv = ["publish.py", "--package", "com.example.app", "--aab",
                     str(self.aab), "--service-account", str(self.key)]

    def parse(self, *flags):
        with patch("sys.argv", self.argv + list(flags)):
            return publish.parse_args()

    def test_default_internal(self):
        self.assertEqual(self.parse().track, "internal")

    def test_production_requires_explicit_flag(self):
        config = self.root / "config.json"
        config.write_text(json.dumps({"track": "production", "confirm-production": True}))
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.parse("--config", str(config))
        self.assertTrue(self.parse("--config", str(config), "--confirm-production").confirm_production)

    def test_production_dry_run_does_not_require_commit_flag(self):
        self.assertTrue(self.parse("--track", "production", "--dry-run").dry_run)

    def test_dry_run_calls_validate_and_delete_without_commit(self):
        edits = Mock()
        edits.insert.return_value.execute.return_value = {"id": "test-edit"}
        with patch("sys.argv", self.argv + ["--dry-run"]), \
             patch.object(publish.service_account.Credentials, "from_service_account_file"), \
             patch.object(publish, "build") as build, \
             patch.object(publish, "upload", return_value={"versionCode": 2}), \
             contextlib.redirect_stdout(io.StringIO()):
            build.return_value.edits.return_value = edits
            publish.main()
        edits.validate.assert_called_once_with(packageName="com.example.app", editId="test-edit")
        edits.delete.assert_called_once_with(packageName="com.example.app", editId="test-edit")
        edits.commit.assert_not_called()

    def test_non_http_failure_discards_uncommitted_edit(self):
        edits = Mock()
        edits.insert.return_value.execute.return_value = {"id": "test-edit"}
        with patch("sys.argv", self.argv), \
             patch.object(publish.service_account.Credentials, "from_service_account_file"), \
             patch.object(publish, "build") as build, \
             patch.object(publish, "upload", side_effect=RuntimeError("mock upload failure")), \
             contextlib.redirect_stdout(io.StringIO()), self.assertRaises(RuntimeError):
            build.return_value.edits.return_value = edits
            publish.main()
        edits.delete.assert_called_once_with(packageName="com.example.app", editId="test-edit")
        edits.commit.assert_not_called()

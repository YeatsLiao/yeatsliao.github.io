import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import sync_stars


class StarsSyncTests(unittest.TestCase):
    def test_curated_copy_and_categories_survive(self):
        data = {"categories": [{"id": "tools", "items": [{"name": "Owner/Kept", "desc": "手写中文说明", "lang": "Java"}, {"name": "owner/gone"}]}]}
        repos = {"owner/kept": {"full_name": "owner/kept", "description": "API text"}, "owner/new": {"full_name": "owner/new"}}
        result, added, removed = sync_stars.merge_stars(data, repos)
        self.assertEqual(result["categories"][0]["items"], [data["categories"][0]["items"][0]])
        self.assertEqual((added, removed), (1, 1))
        self.assertEqual(result["categories"][1]["id"], "inbox")
        self.assertEqual(len(data["categories"][0]["items"]), 2)

    def test_later_page_failure_never_changes_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "stars.yml"
            original = "categories: []\n"
            path.write_text(original, encoding="utf-8")
            batch = [{"full_name": f"owner/repo{i}"} for i in range(100)]
            with patch.object(sync_stars, "fetch_page", side_effect=[batch, RuntimeError("page two failed")]):
                with self.assertRaises(RuntimeError):
                    sync_stars.sync(path, "YeatsLiao", "")
            self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_pagination_uses_explicit_public_user(self):
        first = [{"full_name": f"owner/repo{i}"} for i in range(100)]
        with patch.object(sync_stars, "fetch_page", side_effect=[first, [{"full_name": "owner/last"}]]) as fetch:
            result = sync_stars.fetch_stars("YeatsLiao", "installation-token")
        self.assertEqual(len(result), 101)
        self.assertIn("/users/YeatsLiao/starred?", fetch.call_args_list[0].args[0])
        self.assertIn("page=2&", fetch.call_args_list[1].args[0])

    def test_temporary_server_failure_is_retried(self):
        error = HTTPError("https://api.github.com/test", 503, "unavailable", {}, None)
        with patch.object(sync_stars, "urlopen", side_effect=[error, io.BytesIO(b"[]")]) as get, patch.object(sync_stars.time, "sleep"):
            self.assertEqual(sync_stars.fetch_page("https://api.github.com/test", ""), [])
        self.assertEqual(get.call_count, 2)

    def test_invalid_authentication_is_not_retried(self):
        error = HTTPError("https://api.github.com/test", 401, "unauthorized", {}, None)
        with patch.object(sync_stars, "urlopen", side_effect=error) as get:
            with self.assertRaisesRegex(RuntimeError, "401"):
                sync_stars.fetch_page("https://api.github.com/test", "invalid")
        self.assertEqual(get.call_count, 1)

    def test_rate_limit_respects_short_retry_after(self):
        error = HTTPError("https://api.github.com/test", 429, "rate limited", {"Retry-After": "3"}, None)
        with patch.object(sync_stars, "urlopen", side_effect=[error, io.BytesIO(b"[]")]), patch.object(sync_stars.time, "sleep") as sleep:
            self.assertEqual(sync_stars.fetch_page("https://api.github.com/test", ""), [])
        sleep.assert_called_once_with(3)

    def test_retries_are_bounded(self):
        error = HTTPError("https://api.github.com/test", 503, "unavailable", {}, None)
        with patch.object(sync_stars, "urlopen", side_effect=error) as get, patch.object(sync_stars.time, "sleep"):
            with self.assertRaisesRegex(RuntimeError, "after retries"):
                sync_stars.fetch_page("https://api.github.com/test", "", attempts=3)
        self.assertEqual(get.call_count, 3)

    def test_invalid_or_private_api_data_is_rejected(self):
        for response in [{"message": "error"}, [{"full_name": "owner/repo", "private": True}], [{"name": "missing-owner"}]]:
            with self.subTest(response=response), patch.object(sync_stars, "urlopen", return_value=io.BytesIO(json.dumps(response).encode())):
                with self.assertRaises(RuntimeError):
                    sync_stars.fetch_page("https://api.github.com/test", "")

    def test_empty_remote_list_really_removes_unstarred_items(self):
        result, added, removed = sync_stars.merge_stars({"categories": [{"id": "tools", "items": [{"name": "owner/repo"}]}]}, {})
        self.assertEqual(result["categories"][0]["items"], [])
        self.assertEqual((added, removed), (0, 1))


if __name__ == "__main__":
    unittest.main()

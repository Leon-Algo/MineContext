import importlib
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

import yaml


class _DummyLogger:
    def remove(self, *args, **kwargs):
        return None

    def add(self, *args, **kwargs):
        return 1

    def bind(self, **kwargs):
        return self

    def debug(self, *args, **kwargs):
        return None

    def info(self, *args, **kwargs):
        return None

    def warning(self, *args, **kwargs):
        return None

    def error(self, *args, **kwargs):
        return None

    def exception(self, *args, **kwargs):
        return None


def install_fake_loguru():
    module = types.ModuleType("loguru")
    module.logger = _DummyLogger()
    sys.modules["loguru"] = module


class AtomicWriteTextFileTests(unittest.TestCase):
    def test_atomic_write_creates_new_file(self):
        from opencontext.utils.file_utils import atomic_write_text_file

        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "settings.yaml"

            self.assertTrue(atomic_write_text_file(str(target), "hello: world\n"))
            self.assertEqual(target.read_text(encoding="utf-8"), "hello: world\n")

    def test_atomic_write_overwrites_existing_file(self):
        from opencontext.utils.file_utils import atomic_write_text_file

        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "settings.yaml"
            target.write_text("old: value\n", encoding="utf-8")

            self.assertTrue(atomic_write_text_file(str(target), "new: value\n"))
            self.assertEqual(target.read_text(encoding="utf-8"), "new: value\n")

    def test_atomic_write_cleans_up_temp_file_when_replace_fails(self):
        from opencontext.utils import file_utils

        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir) / "settings.yaml"
            target.write_text("stable: true\n", encoding="utf-8")

            with mock.patch("opencontext.utils.file_utils.os.replace", side_effect=OSError("boom")):
                self.assertFalse(file_utils.atomic_write_text_file(str(target), "broken: true\n"))

            self.assertEqual(target.read_text(encoding="utf-8"), "stable: true\n")
            remaining = [path.name for path in Path(temp_dir).iterdir()]
            self.assertEqual(remaining, ["settings.yaml"])


class AtomicWriteIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        install_fake_loguru()

    def test_save_user_settings_uses_atomic_write_helper(self):
        config_manager = importlib.import_module("opencontext.config.config_manager")

        with tempfile.TemporaryDirectory() as temp_dir:
            settings_path = Path(temp_dir) / "user_settings.yaml"
            settings_path.write_text(yaml.safe_dump({"vlm_model": "old-model"}), encoding="utf-8")

            manager = config_manager.ConfigManager()
            manager._config = {"user_setting_path": str(settings_path)}

            with mock.patch(
                "opencontext.config.config_manager.atomic_write_text_file",
                return_value=True,
                create=True,
            ) as atomic_write:
                result = manager.save_user_settings(
                    {"vlm_model": "new-model", "logging": {"level": "INFO"}}
                )

            self.assertTrue(result)
            atomic_write.assert_called_once()
            written_path, written_content = atomic_write.call_args.args
            self.assertEqual(written_path, str(settings_path))

            parsed = yaml.safe_load(written_content)
            self.assertEqual(parsed["vlm_model"], "new-model")
            self.assertEqual(parsed["logging"]["level"], "INFO")
            self.assertEqual(manager._config["vlm_model"], "new-model")

    def test_save_prompts_uses_atomic_write_helper(self):
        prompt_manager = importlib.import_module("opencontext.config.prompt_manager")

        with tempfile.TemporaryDirectory() as temp_dir:
            prompt_config_path = Path(temp_dir) / "prompts_en.yaml"
            prompt_config_path.write_text(
                yaml.safe_dump({"assistant": {"summary": "original"}}),
                encoding="utf-8",
            )

            manager = prompt_manager.PromptManager(str(prompt_config_path))

            with mock.patch(
                "opencontext.config.prompt_manager.atomic_write_text_file",
                return_value=True,
                create=True,
            ) as atomic_write:
                result = manager.save_prompts({"assistant": {"summary": "line1\nline2"}})

            self.assertTrue(result)
            atomic_write.assert_called_once()
            written_path, written_content = atomic_write.call_args.args
            self.assertEqual(written_path, str(Path(temp_dir) / "user_prompts_en.yaml"))
            self.assertIn("summary: |", written_content)
            self.assertEqual(
                yaml.safe_load(written_content),
                {"assistant": {"summary": "line1\nline2"}},
            )
            self.assertEqual(manager.prompts["assistant"]["summary"], "line1\nline2")


if __name__ == "__main__":
    unittest.main()

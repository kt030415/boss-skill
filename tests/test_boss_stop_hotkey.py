import importlib.util
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "boss-job-apply-assistant"
    / "scripts"
    / "boss_stop_hotkey.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("boss_stop_hotkey", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BossStopHotkeyTests(unittest.TestCase):
    def test_stop_flag_helpers_create_check_and_clear_flag(self):
        hotkey = load_module()

        with tempfile.TemporaryDirectory() as directory:
            flag = Path(directory) / "stop.flag"

            self.assertFalse(hotkey.is_stop_requested(flag))
            hotkey.request_stop(flag)
            self.assertTrue(hotkey.is_stop_requested(flag))
            self.assertIn("F8", flag.read_text(encoding="utf-8"))
            hotkey.clear_stop(flag)
            self.assertFalse(hotkey.is_stop_requested(flag))

    def test_clear_command_reports_cleared_flag(self):
        hotkey = load_module()

        with tempfile.TemporaryDirectory() as directory:
            flag = Path(directory) / "stop.flag"
            flag.write_text("old", encoding="utf-8")

            result = hotkey.run_clear(SimpleNamespace(flag=flag))

            self.assertEqual(result, {"ok": True, "stopRequested": False, "flag": str(flag)})
            self.assertFalse(flag.exists())

    def test_status_command_reports_flag_state(self):
        hotkey = load_module()

        with tempfile.TemporaryDirectory() as directory:
            flag = Path(directory) / "stop.flag"

            self.assertEqual(
                hotkey.run_status(SimpleNamespace(flag=flag)),
                {"ok": True, "stopRequested": False, "flag": str(flag)},
            )
            hotkey.request_stop(flag)
            self.assertEqual(
                hotkey.run_status(SimpleNamespace(flag=flag)),
                {"ok": True, "stopRequested": True, "flag": str(flag)},
            )

    def test_parser_exposes_listen_status_and_clear_commands(self):
        hotkey = load_module()

        parser = hotkey.build_parser()
        self.assertEqual(parser.parse_args(["listen"]).command, "listen")
        self.assertEqual(parser.parse_args(["status"]).command, "status")
        self.assertEqual(parser.parse_args(["clear"]).command, "clear")


if __name__ == "__main__":
    unittest.main()

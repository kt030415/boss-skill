import csv
import importlib.util
import tempfile
from pathlib import Path
from types import SimpleNamespace
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "boss-job-apply-assistant"
    / "scripts"
    / "boss_application_log.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("boss_application_log", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BossApplicationLogTests(unittest.TestCase):
    def test_record_application_creates_csv_and_detects_existing_company_role(self):
        log = load_module()

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "applications.csv"

            first = log.record_application(
                path,
                company="NIO蔚来",
                role="数据分析实习生",
                target_type="internship",
                location="上海",
                action="apply",
                notes="score=88",
            )
            duplicate = log.record_application(
                path,
                company=" NIO蔚来 ",
                role="数据分析实习生",
                target_type="internship",
            )

            self.assertTrue(first["recorded"])
            self.assertFalse(duplicate["recorded"])
            self.assertTrue(duplicate["duplicate"])

            with path.open("r", encoding="utf-8-sig", newline="") as handle:
                rows = list(csv.DictReader(handle))

            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["company"], "NIO蔚来")
            self.assertEqual(rows[0]["role"], "数据分析实习生")
            self.assertEqual(rows[0]["dedupe_key"], "nio蔚来|数据分析实习生")

    def test_check_application_matches_existing_csv_after_restart(self):
        log = load_module()

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "applications.csv"
            log.record_application(path, company="小红书", role="数据挖掘实习生")

            loaded = log.load_records(path)
            result = log.check_application(
                path,
                company="小红书",
                role="数据挖掘实习生",
            )

            self.assertEqual(len(loaded), 1)
            self.assertTrue(result["duplicate"])
            self.assertEqual(result["match"]["company"], "小红书")

    def test_cli_add_and_check_commands_return_json_serializable_results(self):
        log = load_module()

        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "applications.csv"
            add_result = log.run_add(
                SimpleNamespace(
                    log=path,
                    company="示例公司",
                    role="商业分析实习生",
                    target_type="internship",
                    location="上海",
                    action="apply",
                    notes="batch=1",
                )
            )
            check_result = log.run_check(
                SimpleNamespace(
                    log=path,
                    company="示例公司",
                    role="商业分析实习生",
                )
            )

            self.assertTrue(add_result["recorded"])
            self.assertTrue(check_result["duplicate"])
            self.assertEqual(check_result["match"]["role"], "商业分析实习生")


if __name__ == "__main__":
    unittest.main()

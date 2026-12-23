import ast
from datetime import datetime
from pathlib import Path
import subprocess
import sys
import json
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
from app.ai.knowledge_tracing import update_mastery, initial_mastery
from app.ai.fsrs_lite import schedule_next, MAX_INTERVAL_DAYS

class CoreQuality(unittest.TestCase):
    def test_all_python_parses(self):
        for f in (ROOT / "backend/app").rglob("*.py"):
            ast.parse(f.read_text(encoding="utf-8-sig"), filename=str(f))

    def test_spa_fallback_comes_after_api_routes(self):
        source = (ROOT / "backend/app/main.py").read_text()
        self.assertGreater(source.index('@app.get("/{full_path:path}"'), source.rindex("app.include_router"))
        self.assertLess(source.index('@app.get("/api/health")'), source.index('@app.get("/{full_path:path}"'))

    def test_review_horizon_is_bounded_and_forgot_resets(self):
        interval, ease = 1.0, 2.5
        now = datetime(2026, 1, 1)
        for _ in range(100):
            result = schedule_next(interval, ease, 3, now)
            interval, ease = result.interval_days, result.ease
            self.assertLessEqual(interval, MAX_INTERVAL_DAYS)
        self.assertEqual(interval, MAX_INTERVAL_DAYS)
        self.assertEqual((result.due_at - now).days, MAX_INTERVAL_DAYS)
        self.assertEqual(schedule_next(interval, ease, 0, now).interval_days, 0.5)

    def test_browser_math_parity(self):
        # Real backend formula vs JavaScript port on defined answer/review sequences.
        p = initial_mastery()
        output = []
        for correct in [True, False, True, True]:
            p = update_mastery(p, correct)
            output.append(p)
        interval, ease = 1.0, 2.5
        reviews = []
        for rating in [2, 1, 0, 3]:
            result = schedule_next(interval, ease, rating, datetime(2026, 1, 1))
            interval, ease = result.interval_days, result.ease
            reviews.append([interval, ease])
        browser = json.loads(subprocess.check_output(["node", "tests/browser-parity.mjs"], cwd=ROOT, text=True))
        for a, b in zip(browser["mastery"], output):
            self.assertAlmostEqual(a, b)
        for a, b in zip(browser["reviews"], reviews):
            for x, y in zip(a, b):
                self.assertAlmostEqual(x, y)

if __name__ == "__main__":
    unittest.main()

import unittest
from datetime import datetime, timezone

from temporal_context import current_poland_context, poland_now, runtime_calendar_context


class TemporalContextTests(unittest.TestCase):
    def test_session_context_uses_warsaw_time(self) -> None:
        instant = datetime(2026, 3, 28, 23, 30, tzinfo=timezone.utc)
        self.assertIn("Sunday, 2026-03-29, 00:30", current_poland_context(instant))

    def test_runtime_context_resolves_next_days(self) -> None:
        thursday = datetime(2026, 11, 26, 10, 0, tzinfo=timezone.utc)
        context = runtime_calendar_context(thursday)
        self.assertIn("Tomorrow in Poland: piątek, 2026-11-27", context)
        self.assertIn("Day after tomorrow in Poland: sobota, 2026-11-28", context)

    def test_poland_now_converts_utc(self) -> None:
        instant = datetime(2026, 11, 29, 17, 0, tzinfo=timezone.utc)
        self.assertEqual(18, poland_now(instant).hour)


if __name__ == "__main__":
    unittest.main()

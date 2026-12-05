import datetime
import unittest
from zoneinfo import ZoneInfo

import recipe_worker


CAIRO = ZoneInfo("Africa/Cairo")


class ScheduleRecoveryTests(unittest.TestCase):
    def test_regular_cairo_windows_remain_approved_in_winter(self):
        now = datetime.datetime(2026, 11, 20, 9, 0, tzinfo=CAIRO)
        for hour in (9, 10, 11, 12):
            cron = f"0 {hour - 2} * * *"
            with self.subTest(cairo_hour=hour):
                self.assertTrue(recipe_worker.should_run_scheduled_event(cron, now))

    def test_thirteenth_hour_recovery_is_approved_in_winter(self):
        now = datetime.datetime(2026, 11, 20, 13, 0, tzinfo=CAIRO)
        self.assertTrue(recipe_worker.should_run_scheduled_event("0 11 * * *", now))

    def test_thirteenth_hour_recovery_is_approved_in_summer(self):
        now = datetime.datetime(2026, 7, 20, 13, 0, tzinfo=CAIRO)
        self.assertTrue(recipe_worker.should_run_scheduled_event("0 10 * * *", now))

    def test_fifteen_minute_retries_cover_all_cairo_windows_in_both_seasons(self):
        summer = datetime.datetime(2026, 7, 20, 13, 15, tzinfo=CAIRO)
        winter = datetime.datetime(2026, 11, 20, 13, 15, tzinfo=CAIRO)
        self.assertTrue(recipe_worker.should_run_scheduled_event("15 10 * * *", summer))
        self.assertTrue(recipe_worker.should_run_scheduled_event("15 11 * * *", winter))
        self.assertFalse(recipe_worker.should_run_scheduled_event("15 12 * * *", winter))

    def test_unapproved_later_cron_is_rejected(self):
        now = datetime.datetime(2026, 11, 20, 14, 0, tzinfo=CAIRO)
        self.assertFalse(recipe_worker.should_run_scheduled_event("0 12 * * *", now))

    def test_configured_hour_range_cron_is_accepted_only_inside_cairo_windows(self):
        winter = datetime.datetime(2026, 12, 5, 9, 0, tzinfo=CAIRO)
        summer = datetime.datetime(2026, 7, 20, 9, 0, tzinfo=CAIRO)
        winter_recovery = datetime.datetime(2026, 12, 5, 13, 0, tzinfo=CAIRO)
        before_window = datetime.datetime(2026, 12, 5, 8, 0, tzinfo=CAIRO)
        after_window = datetime.datetime(2026, 12, 5, 13, 51, tzinfo=CAIRO)
        self.assertTrue(recipe_worker.should_run_scheduled_event("0 6-11 * * *", winter))
        self.assertTrue(recipe_worker.should_run_scheduled_event("0 6-11 * * *", summer))
        self.assertTrue(recipe_worker.should_run_scheduled_event("0 6-11 * * *", winter_recovery))
        self.assertFalse(recipe_worker.should_run_scheduled_event("0 6-11 * * *", before_window))
        self.assertFalse(recipe_worker.should_run_scheduled_event("0 6-11 * * *", after_window))

    def test_hour_range_cron_still_rejects_wrong_current_utc_hour(self):
        winter = datetime.datetime(2026, 12, 5, 9, 0, tzinfo=CAIRO)
        self.assertFalse(recipe_worker.should_run_scheduled_event("0 8-11 * * *", winter))


if __name__ == "__main__":
    unittest.main()

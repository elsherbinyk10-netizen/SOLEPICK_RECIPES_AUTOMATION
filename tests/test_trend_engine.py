import unittest
from datetime import datetime, timezone

from trend_engine import rank_trending_recipes, score_recipe_trends, has_direct_trend_match, collect_all_food_trend_signals, fetch_social_trend_monitor_signals, fetch_monthly_recipe_ranking_signals


class RecipeTrendTests(unittest.TestCase):
    # [validate-recipe-library] CI-only verification; no Shopify publishing.
    def test_matching_current_trend_ranks_recipe_first(self):
        recipes = [
            {"title": "Creamy Tomato Pasta", "tags": ["pasta", "dinner"]},
            {"title": "High Protein Cottage Cheese Bowl", "tags": ["high protein", "cottage cheese"]},
            {"title": "Lemon Herb Chicken", "tags": ["chicken"]},
        ]
        signals = [
            "TikTok creators are sharing high protein cottage cheese bowls this week",
            "The cottage cheese bowl is a popular high protein lunch trend",
        ]
        ranked = rank_trending_recipes(recipes, signals)
        self.assertEqual(ranked[0]["title"], "High Protein Cottage Cheese Bowl")

    def test_only_direct_search_or_social_trends_qualify_for_publication(self):
        recipe = {"title": "High Protein Cottage Cheese Bowl", "tags": ["breakfast"]}
        self.assertTrue(has_direct_trend_match(recipe, [
            {"text": "High protein cottage cheese bowl", "source": "google_trends"}
        ]))
        self.assertTrue(has_direct_trend_match(recipe, [
            {"text": "High protein cottage cheese bowl", "source": "tiktok_creative_center"}
        ]))
        self.assertFalse(has_direct_trend_match(recipe, [
            {"text": "High protein cottage cheese bowl", "source": "google_news"}
        ]))
        self.assertFalse(has_direct_trend_match(recipe, []))

    def test_live_search_trend_can_match_two_specific_recipe_ingredients(self):
        recipe = {
            "title": "Crispy Weeknight Quesadillas",
            "tags": ["dinner", "Mexican-inspired"],
            "ingredients": ["2 cups shredded chicken", "4 flour tortillas", "cheddar cheese", "bell pepper"],
        }
        self.assertTrue(has_direct_trend_match(recipe, [
            {"text": "chicken tortillas recipes rising in searches", "source": "google_trends"}
        ]))
        self.assertFalse(has_direct_trend_match(recipe, [
            {"text": "chicken dinner ideas", "source": "google_trends"}
        ]))

    def test_direct_trend_gate_rejects_google_news_only_and_accepts_search_trend(self):
        recipe = {"title": "High Protein Cottage Cheese Breakfast Bowl"}
        self.assertFalse(has_direct_trend_match(recipe, [
            {"text": "High protein cottage cheese breakfast bowl", "source": "google_news"}
        ]))
        self.assertTrue(has_direct_trend_match(recipe, [
            {"text": "High protein cottage cheese breakfast bowl", "source": "google_trends"}
        ]))

    def test_no_signals_preserves_rotation_order(self):
        recipes = [{"title": "A"}, {"title": "B"}]
        self.assertEqual(rank_trending_recipes(recipes, []), recipes)

    def test_unrelated_signals_preserve_rotation_order(self):
        recipes = [{"title": "Lemon Herb Chicken"}, {"title": "Tomato Pasta"}]
        self.assertEqual(rank_trending_recipes(recipes, ["Space telescope discovers a galaxy"]), recipes)

    def test_score_uses_recipe_tags_as_well_as_title(self):
        recipe = {"title": "Simple Weeknight Bowl", "tags": ["cottage cheese", "high protein"]}
        self.assertGreater(score_recipe_trends(recipe, ["High protein cottage cheese bowls are trending"]), 0)

    def test_search_and_social_signals_receive_stronger_weights(self):
        recipe = {"title": "Cottage Cheese Protein Bowl", "tags": ["high protein", "breakfast"]}
        news = [{"text": "Cottage cheese protein bowl", "source": "google_news"}]
        search = [{"text": "Cottage cheese protein bowl", "source": "google_trends", "traffic": "500K+"}]
        social = [{"text": "Cottage cheese protein bowl", "source": "tiktok_creative_center"}]
        news_score = score_recipe_trends(recipe, news)
        search_score = score_recipe_trends(recipe, search)
        social_score = score_recipe_trends(recipe, social)
        self.assertGreater(search_score, news_score)
        self.assertGreater(social_score, news_score)

    def test_signal_objects_and_legacy_strings_are_both_supported(self):
        recipe = {"title": "Lemon Herb Chicken", "tags": ["chicken"]}
        self.assertGreater(score_recipe_trends(recipe, ["lemon herb chicken"]), 0)
        self.assertGreater(score_recipe_trends(recipe, [{"text": "lemon herb chicken", "source": "google_trends"}]), 0)



    def test_recent_high_view_social_monitor_signal_qualifies(self):
        recipe = {"title": "Crispy Chicken Quesadillas"}
        signal = {
            "text": "Crispy Chicken Quesadillas chicken quesadilla",
            "source": "social_trend_monitor",
            "views": 1_500_000,
            "published_at": "2026-12-05T00:00:00+00:00",
        }
        self.assertTrue(has_direct_trend_match(recipe, [signal]))

    def test_stale_or_low_view_social_monitor_signal_does_not_qualify(self):
        recipe = {"title": "Crispy Chicken Quesadillas"}
        stale = {
            "text": "Crispy Chicken Quesadillas chicken quesadilla",
            "source": "social_trend_monitor",
            "views": 1_500_000,
            "published_at": "2026-11-01T00:00:00+00:00",
        }
        low = dict(stale, published_at="2026-12-05T00:00:00+00:00", views=10_000)
        self.assertFalse(has_direct_trend_match(recipe, [stale]))
        self.assertFalse(has_direct_trend_match(recipe, [low]))


    def test_one_time_seed_never_substitutes_unverified_social_evidence(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"ONE_TIME_TREND_SEED": "chicken-quesadilla"}), \
             patch("trend_engine.fetch_food_trend_signals", return_value=[]), \
             patch("trend_engine.fetch_google_search_trends", return_value=[]), \
             patch("trend_engine.fetch_tiktok_food_trends", return_value=[]), \
             patch("trend_engine.fetch_social_trend_monitor_signals", return_value=[]):
            signals = collect_all_food_trend_signals()
        self.assertEqual(signals, [])


    def test_current_monthly_recipe_ranking_returns_fresh_recipe_signal(self):
        from unittest.mock import patch
        page = """
        <h1>Recipes that grew on social media in December 2026</h1>
        <p>In progress as of Dec 9, 00:50 JST</p>
        <ul><li><a href="/recipe/korean-potatoes">Korean Chilli Garlic Potatoes 🌶️ | Soft &amp; Chewy Potato Snack</a>
        <span>30-day growth +240%2.8M views</span></li></ul>
        """
        now = datetime(2026, 12, 8, 18, 0, tzinfo=timezone.utc)
        with patch("trend_engine._fetch_text", return_value=page):
            signals = fetch_monthly_recipe_ranking_signals(now=now)
        self.assertEqual(len(signals), 1)
        self.assertEqual(signals[0]["source"], "recipe_rankings")
        self.assertEqual(signals[0]["views"], 2_800_000)
        self.assertTrue(has_direct_trend_match({"title": "Korean Chilli Garlic Crispy Potatoes"}, signals))

    def test_scrollsonar_parser_reads_multiple_current_recipe_rows(self):
        from unittest.mock import patch
        page = """
        Trending recipe videos this week. The week of Dec 7, 2026.
        ## Top recipe TikToks
        1. 1【13†Crispy Chicken Quesadillas 🌮🧀†www.tiktok.com】@thezachchoi · 1.4d old · ♪ original sound 1.9M views 1.4M/day
        2. AI Creamy Chicken Pot Pie Soup 🤖 @mattwalterfit · 3.6d old · ♪ original sound 4.4M views 1.2M/day
        3. 3【18†My Italian Grandma's Famous Cheese Pasta†www.tiktok.com】@katsi_tik · 4.6d old · ♪ Che La Luna 5.9M views 1.3M/day
        ## Want this list for your own niche?
        """
        now = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)
        with patch("trend_engine._fetch_text", return_value=page):
            signals = fetch_social_trend_monitor_signals(now=now)
        self.assertEqual(len(signals), 3)
        self.assertEqual(signals[0]["text"], "Crispy Chicken Quesadillas 🌮🧀")
        matt_signal = next(item for item in signals if item["creator"] == "@mattwalterfit")
        self.assertEqual(matt_signal["views"], 4_400_000)

    def test_scrollsonar_weekly_refresh_uses_monday_for_tuesday_runs(self):
        from unittest.mock import patch
        page = """
        Trending recipe videos this week. The week of Dec 7, 2026.
        ## Top recipe TikToks
        1. 1【13†Crispy Chicken Quesadillas†www.tiktok.com】@thezachchoi · 1.4d old · ♪ original sound 1.9M views 1.4M/day
        ## Want this list for your own niche?
        """
        now = datetime(2026, 12, 8, 12, 0, tzinfo=timezone.utc)
        with patch("trend_engine._fetch_text", return_value=page):
            signals = fetch_social_trend_monitor_signals(now=now)
        self.assertEqual(len(signals), 1)

    def test_current_scrollsonar_recipe_ranking_produces_dated_trend_signal(self):
        from unittest.mock import patch
        page = """
        Trending recipe videos this week. The week of Dec 7, 2026.
        ## Top recipe TikToks
        1. 1【13†Crispy Chicken Quesadillas 🌮🧀†www.tiktok.com】@thezachchoi · 1.4d old · original sound - thezachchoi 1.9M views 1.4M/day
        ## Want this list for your own niche?
        """
        now = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
        with patch("trend_engine._fetch_text", return_value=page):
            signals = fetch_social_trend_monitor_signals(now=now)
        self.assertEqual(len(signals), 1)
        self.assertEqual(signals[0]["views"], 1_900_000)
        self.assertEqual(signals[0]["views_per_day"], 1_400_000)
        self.assertTrue(has_direct_trend_match({"title": "Crispy Chicken Quesadillas"}, signals))


    def test_one_time_publish_prefers_live_dated_social_ranking(self):
        from unittest.mock import patch
        signal = {
            "text": "Crispy Chicken Quesadillas chicken quesadilla",
            "source": "social_trend_monitor",
            "views": 1_900_000,
            "views_per_day": 1_400_000,
            "published_at": "2026-12-06T00:00:00+00:00",
        }
        with patch.dict("os.environ", {"ONE_TIME_TREND_SEED": "scrollsonar-live"}), \
             patch("trend_engine.fetch_social_trend_monitor_signals", return_value=[signal]), \
             patch("trend_engine.fetch_monthly_recipe_ranking_signals", side_effect=AssertionError("monthly fallback should not run when social ranking is live")), \
             patch("trend_engine.fetch_google_search_trends", side_effect=AssertionError("fallback should not run when social ranking is live")), \
             patch("trend_engine.fetch_tiktok_food_trends", side_effect=AssertionError("fallback should not run when social ranking is live")):
            signals = collect_all_food_trend_signals()
        self.assertEqual(signals, [signal])
        self.assertTrue(has_direct_trend_match({"title": "Crispy Chicken Quesadillas"}, signals))

    def test_one_time_publish_falls_back_to_fresh_direct_search_trends(self):
        from unittest.mock import patch
        live_signal = {"text": "Creamy Lentil Curry", "source": "google_trends", "traffic": "200K+"}
        with patch.dict("os.environ", {"ONE_TIME_TREND_SEED": "scrollsonar-live"}), \
             patch("trend_engine.fetch_social_trend_monitor_signals", return_value=[]), \
             patch("trend_engine.fetch_monthly_recipe_ranking_signals", return_value=[]), \
             patch("trend_engine.fetch_google_search_trends", return_value=[live_signal]), \
             patch("trend_engine.fetch_tiktok_food_trends", return_value=[]), \
             patch("trend_engine.fetch_food_trend_signals", side_effect=AssertionError("Google News is not a publication trend signal")):
            signals = collect_all_food_trend_signals()
        self.assertEqual(signals, [live_signal])
        self.assertTrue(has_direct_trend_match({"title": "Creamy Lentil Curry"}, signals))

    def test_one_time_publish_does_not_use_cache_or_news_when_live_sources_fail(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"ONE_TIME_TREND_SEED": "scrollsonar-live"}), \
             patch("trend_engine.fetch_social_trend_monitor_signals", return_value=[]), \
             patch("trend_engine.fetch_monthly_recipe_ranking_signals", return_value=[]), \
             patch("trend_engine.fetch_google_search_trends", return_value=[]), \
             patch("trend_engine.fetch_tiktok_food_trends", return_value=[]), \
             patch("trend_engine.fetch_food_trend_signals", side_effect=AssertionError("Google News must not substitute for a direct trend")):
            self.assertEqual(collect_all_food_trend_signals(), [])

if __name__ == "__main__":
    unittest.main()

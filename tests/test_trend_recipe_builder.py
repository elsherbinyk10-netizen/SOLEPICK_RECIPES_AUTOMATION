import unittest

from trend_recipe_builder import generate_trend_recipe_candidates


class TrendRecipeBuilderTests(unittest.TestCase):
    def test_known_current_trend_creates_complete_new_recipe(self):
        signals = [
            {"text": "Cottage cheese bowls trending for high protein breakfast", "source": "google_trends"},
            {"text": "Creators share cottage cheese breakfast bowls", "source": "tiktok_creative_center"},
        ]
        recipes = generate_trend_recipe_candidates(signals, existing_slugs={"old-recipe"})
        self.assertEqual(len(recipes), 1)
        recipe = recipes[0]
        self.assertEqual(recipe["title"], "High-Protein Cottage Cheese Breakfast Bowl")
        self.assertTrue(recipe["ingredients"])
        self.assertGreaterEqual(len(recipe["instructions"]), 4)
        self.assertIn("seo_title", recipe)
        self.assertIn("google_trends", recipe["trend_sources"])

    def test_google_news_discovery_alone_does_not_generate_trending_recipe(self):
        recipes = generate_trend_recipe_candidates([
            {"text": "cottage cheese breakfast bowl", "source": "google_news"}
        ])
        self.assertEqual(recipes, [])

    def test_unmatched_trend_never_invents_a_recipe(self):
        recipes = generate_trend_recipe_candidates(
            [{"text": "A new viral purple moon dessert", "source": "google_trends"}]
        )
        self.assertEqual(recipes, [])

    def test_existing_recipe_is_not_generated_twice(self):
        slug = "high-protein-cottage-cheese-breakfast-bowl"
        recipes = generate_trend_recipe_candidates(
            [{"text": "cottage cheese breakfast bowl", "source": "google_trends"}], existing_slugs={slug}
        )
        self.assertEqual(recipes, [])

    def test_multiple_supported_trends_generate_multiple_candidates(self):
        signals = [
            {"text": "hot honey chicken is trending", "source": "google_trends"},
            {"text": "baked feta pasta is popular", "source": "google_trends"},
            {"text": "crispy salmon rice bowls", "source": "google_trends"},
        ]
        recipes = generate_trend_recipe_candidates(signals, limit=3)
        self.assertEqual(len(recipes), 3)
        self.assertEqual(len({item["slug"] for item in recipes}), 3)

    def test_generation_is_limited_to_three_per_run(self):
        signals = [
            {"text": "cottage cheese breakfast bowl", "source": "google_trends"},
            {"text": "hot honey chicken", "source": "google_trends"},
            {"text": "baked feta pasta", "source": "google_trends"},
            {"text": "crispy salmon rice", "source": "google_trends"},
        ]
        self.assertEqual(len(generate_trend_recipe_candidates(signals, limit=20)), 4)


    def test_curated_fallback_replenishes_only_unused_complete_patterns(self):
        from trend_recipe_builder import generate_curated_recipe_candidates
        candidates = generate_curated_recipe_candidates(
            existing_slugs={"high-protein-cottage-cheese-breakfast-bowl",
                            "hot-honey-chicken-rice-bowls",
                            "creamy-baked-feta-tomato-pasta",
                            "crispy-salmon-rice-bowls"},
            limit=3,
        )
        self.assertEqual(len(candidates), 3)
        self.assertTrue(all(item["ingredients"] and len(item["instructions"]) >= 4 for item in candidates))
        self.assertEqual(
            [item["slug"] for item in candidates],
            ["crispy-smash-burger-tacos", "chili-crisp-peanut-noodles", "creamy-marry-me-chickpeas"],
        )
        self.assertTrue(all(item["trend_evidence_count"] == 0 for item in candidates))

    def test_current_high_demand_search_topics_match_complete_recipes(self):
        signals = [
            {"text": "cheesy ramen recipes are rising in searches", "source": "google_trends"},
            {"text": "air fryer fries searches keep growing", "source": "google_trends"},
            {"text": "high protein pizza recipe trend", "source": "google_trends"},
        ]
        recipes = generate_trend_recipe_candidates(signals, limit=3)
        self.assertEqual(
            [item["slug"] for item in recipes],
            [
                "creamy-cheesy-ramen-with-garlic-and-spring-onions",
                "extra-crispy-air-fryer-french-fries",
                "easy-high-protein-greek-yogurt-pizza",
            ],
        )
        for recipe in recipes:
            self.assertTrue(recipe["ingredients"])
            self.assertGreaterEqual(len(recipe["instructions"]), 4)
            self.assertIn("seo_title", recipe)

    def test_november_search_demand_topics_match_complete_recipes(self):
        signals = [
            {"text": "dirty soda syrup recipes are rising", "source": "google_trends"},
            {"text": "pinsa pizza recipe ideas", "source": "google_trends"},
            {"text": "crock pot chicken recipes", "source": "google_trends"},
            {"text": "homemade tzatziki sauce", "source": "google_trends"},
        ]
        recipes = generate_trend_recipe_candidates(signals, limit=3)
        self.assertEqual(
            [item["slug"] for item in recipes],
            [
                "creamy-lime-dirty-soda-with-homemade-vanilla-syrup",
                "crispy-pinsa-style-pizza-with-tomato-and-mozzarella",
                "slow-cooker-garlic-herb-chicken-with-potatoes",
            ],
        )
        for recipe in recipes:
            self.assertGreaterEqual(len(recipe["ingredients"]), 5)
            self.assertGreaterEqual(len(recipe["instructions"]), 4)
            self.assertTrue(recipe["seo_title"].endswith("| SolePick Recipes"))


    def test_monthly_recipe_ranking_generates_korean_chilli_garlic_potatoes(self):
        signals = [{
            "text": "Korean Chilli Garlic Potatoes 🌶️ | Soft & Chewy Potato Snack",
            "source": "recipe_rankings",
            "views": 2_800_000,
            "growth_pct": 240,
            "ranked_at": "2026-12-08T15:50:00+00:00",
        }]
        recipes = generate_trend_recipe_candidates(signals)
        self.assertEqual(len(recipes), 1)
        self.assertEqual(recipes[0]["slug"], "korean-chilli-garlic-crispy-potatoes")
        self.assertGreaterEqual(len(recipes[0]["instructions"]), 4)

    def test_current_chicken_pot_pie_soup_trend_generates_complete_recipe(self):
        recipes = generate_trend_recipe_candidates([
            {"text": "AI creamy chicken pot pie soup is trending this week", "source": "google_trends"}
        ])
        self.assertEqual(len(recipes), 1)
        self.assertEqual(recipes[0]["slug"], "creamy-chicken-pot-pie-soup-with-flaky-herb-biscuits")
        self.assertGreaterEqual(len(recipes[0]["instructions"]), 4)

    def test_current_chicken_quesadilla_social_trend_generates_complete_recipe(self):
        recipes = generate_trend_recipe_candidates([
            {"text": "crispy chicken quesadillas recipe", "source": "tiktok_creative_center"}
        ])
        self.assertEqual(len(recipes), 1)
        self.assertEqual(recipes[0]["slug"], "crispy-chicken-quesadillas-with-cheddar-and-peppers")
        self.assertEqual(recipes[0]["video_url"], "https://www.youtube.com/watch?v=b4cz_zkMjUU")
        self.assertEqual(recipes[0]["video_channel_id"], "UC8Y-jrV8oR3s2Ix4viDkZtA")
        self.assertEqual(recipes[0]["image_source_type"], "wikimedia_commons")
        self.assertIn("CC0", recipes[0]["image_license"])
        self.assertGreaterEqual(len(recipes[0]["instructions"]), 4)


    def test_previously_published_egg_paratha_is_not_reintroduced(self):
        recipes = generate_trend_recipe_candidates([
            {"text": "egg stuffed paratha is trending", "source": "google_trends"}
        ])
        self.assertEqual(recipes, [])


    def test_social_monitor_viral_chicken_quesadilla_signal_generates_recipe(self):
        recipes = generate_trend_recipe_candidates([
            {
                "text": "Crispy Chicken Quesadillas chicken quesadilla",
                "source": "social_trend_monitor",
                "views": 1_500_000,
                "published_at": "2026-12-05T00:00:00+00:00",
            }
        ])
        self.assertEqual(len(recipes), 1)
        self.assertEqual(recipes[0]["slug"], "crispy-chicken-quesadillas-with-cheddar-and-peppers")

if __name__ == "__main__":
    unittest.main()



    def test_curated_fallback_replenishes_only_unused_complete_patterns(self):
        from trend_recipe_builder import generate_curated_recipe_candidates
        candidates = generate_curated_recipe_candidates(
            existing_slugs={"high-protein-cottage-cheese-breakfast-bowl",
                            "hot-honey-chicken-rice-bowls",
                            "creamy-baked-feta-tomato-pasta",
                            "crispy-salmon-rice-bowls"},
            limit=3,
        )
        self.assertEqual(len(candidates), 3)
        self.assertTrue(all(item["ingredients"] and len(item["instructions"]) >= 4 for item in candidates))
        self.assertEqual(
            [item["slug"] for item in candidates],
            ["crispy-smash-burger-tacos", "chili-crisp-peanut-noodles", "creamy-marry-me-chickpeas"],
        )
        self.assertTrue(all(item["trend_evidence_count"] == 0 for item in candidates))

"""Free, no-key trend discovery for SolePick's approved recipe catalogue.

Signals come from Google News RSS searches for current food/recipe coverage.
The module never generates ingredients or instructions; it only ranks recipes
that already exist in recipes.json. If RSS is unavailable, callers retain their
normal deterministic rotation.
"""
import html
import json
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

STOP_WORDS = {
    "the", "and", "with", "for", "from", "that", "this", "your", "how", "make",
    "made", "easy", "best", "quick", "recipe", "recipes", "food", "foods",
    "viral", "trending", "trend", "tiktok", "new", "style", "ideas", "video",
    "cook", "cooking", "meal", "meals", "dinner", "lunch", "breakfast",
}
TREND_QUERIES = (
    '"viral recipe" OR "trending recipe" OR "food trend"',
    '"TikTok recipe" OR "viral food" OR "popular recipe"',
    '"high protein recipe" OR "one pot recipe" OR "easy dinner trend"',
)


ARABIC_FOOD_ALIASES = {
    "دجاج": {"chicken"}, "فراخ": {"chicken"}, "دجاجة": {"chicken"},
    "مكرونة": {"pasta"}, "باستا": {"pasta"}, "أرز": {"rice"}, "رز": {"rice"},
    "بيض": {"eggs"}, "بطاطس": {"potato"}, "بطاطا": {"potato"},
    "جبنة": {"cheese"}, "جبن": {"cheese"}, "شوفان": {"oats"},
    "سلمون": {"salmon"}, "سمك": {"fish"}, "لحم": {"beef", "meat"},
    "سلطة": {"salad"}, "شوربة": {"soup"}, "حمص": {"chickpeas"},
    "عدس": {"lentils"}, "جمبري": {"shrimp"}, "روبيان": {"shrimp"},
    "طماطم": {"tomato"}, "أفوكادو": {"avocado"}, "خبز": {"bread"},
    "كفتة": {"kofta"}, "طحينة": {"tahini"}, "حلويات": {"dessert"},
    "كيك": {"cake"}, "شوكولاتة": {"chocolate"}, "فول": {"fava", "beans"},
}
def _tokens(value):
    raw = re.findall(r"[^\W_]+", html.unescape(str(value or "")).lower(), flags=re.UNICODE)
    result = set()
    for token in raw:
        if len(token) <= 2 or token in STOP_WORDS:
            continue
        result.add(token)
        result.update(ARABIC_FOOD_ALIASES.get(token, set()))
    return result


def fetch_food_trend_signals(timeout=10, now=None):
    """Return fresh headline/body signals from public Google News RSS; no API key."""
    now = now or datetime.now(timezone.utc)
    signals = []
    seen = set()
    english_markets = (("en-US", "US"), ("en-GB", "GB"), ("en-CA", "CA"),
                      ("en-AU", "AU"), ("en-EG", "EG"), ("en-SA", "SA"), ("en-AE", "AE"))
    arabic_markets = (("ar-EG", "EG"), ("ar-SA", "SA"), ("ar-AE", "AE"))
    arabic_queries = (
        '"وصفات رائجة" OR "ترند وصفات" OR "وصفات تيك توك"',
        '"أكلات ترند" OR "وصفات سهلة" OR "وصفات عالية البروتين"',
        '"وصفات دجاج" OR "وصفات مكرونة" OR "أكلات صحية"',
    )
    market_queries = [(hl, gl, TREND_QUERIES) for hl, gl in english_markets]
    market_queries.extend((hl, gl, arabic_queries) for hl, gl in arabic_markets)
    for hl, gl, queries in market_queries:
      for query in queries:
        params = urllib.parse.urlencode({
            "q": query, "hl": hl, "gl": gl, "ceid": f"{gl}:{hl.split('-')[0]}"
        })
        url = "https://news.google.com/rss/search?" + params
        request = urllib.request.Request(
            url, headers={"User-Agent": "SolePickTrendDiscovery/1.0 (+https://solepick.site)"}
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                root = ET.fromstring(response.read())
        except Exception as error:
            print(f"FOOD TREND RSS unavailable ({type(error).__name__}); continuing.")
            continue
        for item in root.findall(".//item"):
            title = html.unescape(item.findtext("title") or "").strip()
            description = html.unescape(item.findtext("description") or "").strip()
            text = re.sub(r"<[^>]+>", " ", title + " " + description)
            key = " ".join(_tokens(title))
            if not title or not key or key in seen:
                continue
            pub_date = item.findtext("pubDate")
            if pub_date:
                try:
                    published = parsedate_to_datetime(pub_date)
                    if published.tzinfo is None:
                        published = published.replace(tzinfo=timezone.utc)
                    if published < now - timedelta(hours=24):
                        continue
                except (TypeError, ValueError, OverflowError):
                    pass
            seen.add(key)
            signals.append({"text": text[:1800], "source": "google_news", "geo": gl, "language": hl})
    return signals


def score_recipe_trends(recipe, signals):
    """Rank recipes using search demand, food coverage and public social trend signals."""
    title_tokens = _tokens(recipe.get("title", ""))
    tag_tokens = _tokens(
        " ".join(recipe.get("tags", []) if isinstance(recipe.get("tags"), list) else [])
    )
    ingredient_tokens = _tokens(
        " ".join(recipe.get("ingredients", []) if isinstance(recipe.get("ingredients"), list) else [])
    )
    # Ingredient terms are valuable long-tail search intent (e.g. salmon + lemon),
    # even when a current trend headline does not repeat the full recipe title.
    recipe_tokens = title_tokens | tag_tokens | ingredient_tokens
    if not recipe_tokens:
        return 0.0
    weights = {
        "google_news": 1.0,
        "google_trends": 2.4,
        "tiktok_creative_center": 2.0,
        "youtube": 1.4,
        "pinterest": 1.2,
        "social_trend_monitor": 2.0,\n        "recipe_rankings": 2.2,
    }
    score = 0.0
    for signal in signals:
        signal_text = signal.get("text", "") if isinstance(signal, dict) else signal
        signal_tokens = _tokens(signal_text)
        overlap = recipe_tokens & signal_tokens
        title_overlap = title_tokens & signal_tokens
        ingredient_overlap = ingredient_tokens & signal_tokens
        if not overlap:
            continue
        source = signal.get("source", "google_news") if isinstance(signal, dict) else "google_news"
        weight = weights.get(source, 1.0)
        traffic = signal.get("traffic", "") if isinstance(signal, dict) else ""
        traffic_match = re.search(r"([0-9]+(?:\\.[0-9]+)?)\\s*([KMB]?)", str(traffic).upper())
        demand_boost = 1.0
        if traffic_match:
            amount = float(traffic_match.group(1))
            suffix = traffic_match.group(2)
            amount *= {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suffix, 1)
            demand_boost += min(1.5, amount / 1_000_000)
        overlap_score = min(
            14,
            len(overlap) * 2 + len(title_overlap) * 2 + len(ingredient_overlap),
        )
        score += overlap_score * weight * demand_boost
    return round(score, 2)



def has_direct_trend_match(recipe, signals):
    """Require a direct match to a live Google Trends or TikTok trend signal.

    Google News discovery coverage alone is not proof that a recipe is trending.
    At least two meaningful title tokens must match an actual search/social trend.
    """
    title_tokens = _tokens(recipe.get("title", ""))
    tag_tokens = _tokens(" ".join(recipe.get("tags", []) if isinstance(recipe.get("tags"), list) else []))
    ingredient_tokens = _tokens(" ".join(recipe.get("ingredients", []) if isinstance(recipe.get("ingredients"), list) else []))
    recipe_tokens = title_tokens | tag_tokens | ingredient_tokens
    if not recipe_tokens:
        return False
    for signal in signals or []:
        if not isinstance(signal, dict):
            continue
        source = signal.get("source")
        if source == "social_trend_monitor":
            try:
                published = datetime.fromisoformat(str(signal.get("published_at", "")).replace("Z", "+00:00"))
                fresh = datetime.now(timezone.utc) - published <= timedelta(days=7)
                demand = int(signal.get("views", 0)) >= 100_000
            except (TypeError, ValueError):
                fresh = demand = False
            if not (fresh and demand):
                continue
        elif source == "recipe_rankings":
            try:
                ranked_at = datetime.fromisoformat(str(signal.get("ranked_at", "")).replace("Z", "+00:00"))
                age_hours = (datetime.now(timezone.utc) - ranked_at).total_seconds() / 3600
                fresh = -6 <= age_hours <= 36
                demand = int(signal.get("views", 0)) >= 100_000 and int(signal.get("growth_pct", 0)) > 0
            except (TypeError, ValueError):
                fresh = demand = False
            if not (fresh and demand):
                continue
        elif source not in {"google_trends", "tiktok_creative_center"}:
            continue
        signal_tokens = _tokens(signal.get("text", ""))
        # A real recipe search may name its core ingredients rather than the
        # full editorial title (e.g. "chicken tortilla" for chicken quesadillas).
        # Require two meaningful recipe-specific tokens across title, tags or
        # ingredients; a generic one-word match can never qualify.
        if len(recipe_tokens & signal_tokens) >= 2:
            return True
    return False


def rank_trending_recipes(recipes, signals):
    """Stable trend ranking; original rotation order breaks ties and is the fallback."""
    indexed = list(enumerate(recipes))
    if not signals:
        return list(recipes)
    scored = [(score_recipe_trends(recipe, signals), index, recipe) for index, recipe in indexed]
    if not any(score > 0 for score, _, _ in scored):
        return list(recipes)
    scored.sort(key=lambda row: (-row[0], row[1]))
    return [recipe for _, _, recipe in scored]



def _fetch_text(url, timeout=10):
    request = urllib.request.Request(
        url, headers={"User-Agent": "Mozilla/5.0 (compatible; SolePickTrendDiscovery/1.0)"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def fetch_google_search_trends(timeout=10, now=None):
    """Read Google's public Trending Searches RSS for current search-demand topics."""
    now = now or datetime.now(timezone.utc)
    signals = []
    for geo in ("US", "GB", "CA", "AU", "EG", "SA", "AE", "IN", "FR", "DE", "JP", "BR", "ZA", "NG", "TR"):
        url = "https://trends.google.com/trending/rss?geo=" + geo
        try:
            root = ET.fromstring(_fetch_text(url, timeout))
        except Exception as error:
            print(f"GOOGLE SEARCH TRENDS unavailable for {geo} ({type(error).__name__}); continuing.")
            continue
        for item in root.findall(".//item"):
            title = html.unescape(item.findtext("title") or "").strip()
            traffic = item.findtext("{https://trends.google.com/trending/rss}approx_traffic") or ""
            if title:
                signals.append({"text": title, "source": "google_trends", "traffic": traffic, "geo": geo})
    print(f"GOOGLE SEARCH TRENDS: {len(signals)} current trending-search terms collected across 15 markets.")
    return signals


def fetch_tiktok_food_trends(timeout=10):
    """Best-effort public TikTok Creative Center signal; never required for publishing."""
    url = "https://ads.tiktok.com/business/creativecenter/inspiration/popular/hashtag/pc/en"
    signals = []
    try:
        page = _fetch_text(url, timeout)
        # Public Creative Center pages expose trend names in rendered/embedded page data.
        for match in re.findall(r'"hashtagName"\s*:\s*"([^"]+)"', page):
            name = html.unescape(match).strip().lstrip("#")
            if name:
                signals.append({"text": name.replace("_", " "), "source": "tiktok_creative_center"})
        for match in re.findall(r'"name"\s*:\s*"#?([A-Za-z][A-Za-z0-9_ ]{2,40})"', page):
            name = html.unescape(match).strip().lstrip("#")
            if name and any(word in name.lower() for word in ("food", "recipe", "cook", "meal", "bake", "pasta", "chicken", "protein")):
                signals.append({"text": name.replace("_", " "), "source": "tiktok_creative_center"})
    except Exception as error:
        print(f"TIKTOK CREATIVE CENTER unavailable ({type(error).__name__}); continuing with search/RSS signals.")
    unique = {}
    for item in signals:
        unique[item["text"].lower()] = item
    result = list(unique.values())
    print(f"TIKTOK CREATIVE CENTER: {len(result)} public trend signals collected.")
    return result



def fetch_social_trend_monitor_signals(timeout=8, now=None):
    """Read this week's public recipe rankings and return all fresh, high-view recipe rows."""
    now = now or datetime.now(timezone.utc)
    url = "https://scrollsonar.com/trends/niches/recipes"

    def parse_count(value):
        token = value.replace(",", "").upper()
        suffix = token[-1] if token[-1:] in {"K", "M", "B"} else ""
        amount = float(token[:-1] if suffix else token)
        return int(amount * {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suffix, 1))

    try:
        page = _fetch_text(url, timeout)
    except Exception as error:
        print(f"PUBLIC SOCIAL TREND MONITOR scrollsonar unavailable ({type(error).__name__}); continuing.")
        return []

    # The ranking is refreshed weekly on Monday. Compare with the Monday of
    # the current week (not today's date), otherwise a valid Tuesday-Sunday
    # ranking is incorrectly rejected as stale.
    week_start = (now - timedelta(days=now.weekday())).date()
    week_label = f"{week_start.strftime('%b')} {week_start.day}, {week_start.year}"
    plain = html.unescape(re.sub(r"</(?:li|h[1-6]|p|section|div|article)[^>]*>", "\n", page, flags=re.IGNORECASE))
    plain = re.sub(r"<[^>]+>", " ", plain)
    plain = re.sub(r"\s+", " ", plain)
    if not re.search(rf"week of {re.escape(week_label)}", plain, flags=re.IGNORECASE):
        print(f"PUBLIC SOCIAL TREND MONITOR: ranking is not refreshed for current week ({week_label}).")
        return []

    # Parse all ranked recipe-video rows on the public page (TikToks and
    # Shorts). Each entry must independently include a creator, age, total
    # views and daily views; unrelated numbered sections are rejected below.
    entries = re.split(r"(?=\b\d+\.\s+)", plain)
    signals = []
    seen = set()
    for entry in entries:
        match = re.search(
            r"^\s*\d+\.\s+(?:\d+\s*)?(?:【\d+†)?(?P<title>.*?)(?:†[^】]+】)?\s*@(?P<creator>[A-Za-z0-9._-]+)\s*[·•]?\s*(?P<age>[0-9]+(?:\.[0-9]+)?)d old(?P<rest>.*)$",
            entry, flags=re.IGNORECASE,
        )
        if not match:
            continue
        title = re.sub(r"【\d+†|†[^】]+】", "", match.group("title")).strip(" ·|")
        title = re.sub(r"^#+", "", title).strip()
        try:
            age_days = float(match.group("age"))
            views_match = re.search(r"([0-9][0-9,.]*(?:[KMB])?)\s+views", match.group("rest"), flags=re.IGNORECASE)
            daily_match = re.search(r"([0-9][0-9,.]*(?:[KMB])?)\s*/day", match.group("rest"), flags=re.IGNORECASE)
            if not views_match or not daily_match:
                continue
            views = parse_count(views_match.group(1))
            views_per_day = parse_count(daily_match.group(1))
        except (TypeError, ValueError):
            continue
        if age_days < 0 or age_days > 7 or views < 100_000:
            continue
        tokens = _tokens(title)
        if len(tokens) < 2:
            continue
        key = " ".join(sorted(tokens))
        if key in seen:
            continue
        seen.add(key)
        published = now - timedelta(days=age_days)
        signals.append({
            "text": title,
            "source": "social_trend_monitor",
            "views": views,
            "views_per_day": views_per_day,
            "published_at": published.isoformat(),
            "url": url,
            "creator": "@" + match.group("creator"),
        })

    signals.sort(key=lambda item: item["views_per_day"], reverse=True)
    print(
        "PUBLIC SOCIAL TREND MONITOR: "
        + json.dumps({
            "week": week_label,
            "qualified_recipe_rows": len(signals),
            "top_titles": [item["text"] for item in signals[:10]],
        })
    )
    return signals


def fetch_monthly_recipe_ranking_signals(timeout=8, now=None):
    """Fetch the current six-hourly public recipe-growth ranking as live trend evidence."""
    now = now or datetime.now(timezone.utc)
    url = f"https://trending-recipes.com/en/trends/{now.strftime('%Y-%m')}"
    try:
        page = _fetch_text(url, timeout)
    except Exception as error:
        print(f"MONTHLY RECIPE RANKINGS unavailable ({type(error).__name__}); continuing.")
        return []

    plain = html.unescape(re.sub(r"<[^>]+>", " ", page))
    plain = re.sub(r"\s+", " ", plain)
    stamp_match = re.search(
        r"In progress as of\s+([A-Za-z]{3,9}\s+\d{1,2},\s+\d{2}:\d{2})\s+JST",
        plain, flags=re.IGNORECASE,
    )
    if not stamp_match:
        print("MONTHLY RECIPE RANKINGS: missing dated refresh timestamp; refusing undated data.")
        return []
    try:
        ranked_at = datetime.strptime(stamp_match.group(1), "%b %d, %H:%M").replace(
            year=now.year, tzinfo=timezone(timedelta(hours=9))
        ).astimezone(timezone.utc)
    except ValueError:
        print("MONTHLY RECIPE RANKINGS: refresh timestamp could not be parsed.")
        return []
    age = (now - ranked_at).total_seconds()
    if age < -6 * 3600 or age > 36 * 3600:
        print(f"MONTHLY RECIPE RANKINGS: stale/future tally rejected (age_hours={age / 3600:.1f}).")
        return []

    def parse_count(value):
        token = value.replace(",", "").upper()
        suffix = token[-1] if token[-1:] in {"K", "M", "B"} else ""
        amount = float(token[:-1] if suffix else token)
        return int(amount * {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(suffix, 1))

    signals = []
    seen = set()
    # Parse each actual HTML list item: title is the first link; growth and
    # views must occur in the same row. This avoids relying on browser-added
    # citation markers or scraping unrelated category summaries.
    rows = re.findall(r"<li\b[^>]*>(.*?)</li>", page, flags=re.IGNORECASE | re.DOTALL)
    for row in rows:
        title_match = re.search(r"<a\b[^>]*>(.*?)</a>", row, flags=re.IGNORECASE | re.DOTALL)
        if not title_match:
            continue
        title = html.unescape(re.sub(r"<[^>]+>", " ", title_match.group(1)))
        title = re.sub(r"\s+", " ", title).strip()
        row_plain = html.unescape(re.sub(r"<[^>]+>", " ", row))
        metrics = re.search(
            r"30-day growth\s*\+?([0-9,]+)%\s*([0-9,.]+[KMB])\s*views",
            row_plain, flags=re.IGNORECASE,
        )
        if not metrics:
            continue
        tokens = _tokens(title)
        if len(tokens) < 2:
            continue
        key = " ".join(sorted(tokens))
        if key in seen:
            continue
        seen.add(key)
        try:
            growth = int(metrics.group(1).replace(",", ""))
            views = parse_count(metrics.group(2))
        except ValueError:
            continue
        signals.append({
            "text": title,
            "source": "recipe_rankings",
            "views": views,
            "growth_pct": growth,
            "ranked_at": ranked_at.isoformat(),
            "url": url,
        })
    signals.sort(key=lambda item: (item["growth_pct"], item["views"]), reverse=True)
    print("MONTHLY RECIPE RANKINGS: " + json.dumps({
        "ranked_at": ranked_at.isoformat(),
        "fresh_recipe_rows": len(signals),
        "top_titles": [item["text"] for item in signals[:10]],
    }))
    return signals


def collect_all_food_trend_signals():
    """Combine Google News, Google Trends, TikTok and dated high-view public social trend evidence."""
    if os.getenv("ONE_TIME_TREND_SEED") == "scrollsonar-live":
        # Prefer independently verified, dated high-view social rankings. If that
        # provider is unavailable, fall back only to freshly fetched live search
        # trend feeds; never to Google News headlines or a saved snapshot.
        social = fetch_social_trend_monitor_signals(timeout=8)
        if social:
            print("ONE-TIME PUBLISH: using refreshed, dated social trend ranking.")
            return social
        rankings = fetch_monthly_recipe_ranking_signals(timeout=8)
        if rankings:
            print("ONE-TIME PUBLISH: using current six-hourly recipe-growth rankings.")
            return rankings
        print("ONE-TIME PUBLISH: social/recipe rankings unavailable; checking live Google Trends and TikTok Creative Center.")
        live_search = fetch_google_search_trends(timeout=5)
        live_tiktok = fetch_tiktok_food_trends(timeout=5)
        direct = [
            signal for signal in (live_search + live_tiktok)
            if signal.get("source") in {"google_trends", "tiktok_creative_center"}
        ]
        if direct:
            print("ONE-TIME PUBLISH: using freshly fetched direct search/social trend signals; cached data and Google News excluded.")
            return direct
        print("ONE-TIME PUBLISH: no fresh direct search/social trend signals available; refusing cached or news-only substitutes.")
        return []
    combined = []
    combined.extend(fetch_food_trend_signals(timeout=4))
    combined.extend(fetch_google_search_trends(timeout=5))
    combined.extend(fetch_tiktok_food_trends(timeout=5))
    combined.extend(fetch_social_trend_monitor_signals(timeout=4))
    deduped = {}
    for signal in combined:
        # Keep source identity: a Google News discovery duplicate must never
        # overwrite or hide a genuine Google Trends/TikTok search signal.
        key = signal.get("source", "unknown") + ":" + " ".join(_tokens(signal.get("text", "")))
        if key:
            deduped.setdefault(key, signal)
    print("MULTI-SOURCE FOOD TRENDS: " + json.dumps({
        "google_news": sum(x["source"] == "google_news" for x in deduped.values()),
        "google_trends": sum(x["source"] == "google_trends" for x in deduped.values()),
        "tiktok_creative_center": sum(x["source"] == "tiktok_creative_center" for x in deduped.values()),
        "total": len(deduped),
    }))
    return list(deduped.values())

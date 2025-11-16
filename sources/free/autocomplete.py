"""Google Autocomplete scraper for search suggestions (FREE)"""
import requests
import time
from typing import List, Dict, Optional
import logging
import string

logger = logging.getLogger(__name__)


class GoogleAutocompleteSource:
    """
    Free Google Autocomplete API for search suggestions
    - Generate 1000+ keyword variations
    - Extract "near me" queries
    - Question-based suggestions
    """

    def __init__(self, cache_manager=None, cost_tracker=None, session_id=None):
        self.cache = cache_manager
        self.cost_tracker = cost_tracker
        self.session_id = session_id
        self.source_name = "google_autocomplete"
        self.base_url = "http://suggestqueries.google.com/complete/search"

    def _track_call(self, call_type: str):
        """Track API call (free, but track for stats)"""
        if self.cost_tracker and self.session_id:
            self.cost_tracker.track_call(
                self.session_id,
                self.source_name,
                call_type,
                count=1,
                cost=0.0  # FREE
            )

    def get_suggestions(self, keyword: str, language: str = 'en', country: str = 'us') -> List[str]:
        """
        Get autocomplete suggestions for a keyword

        Args:
            keyword: Base keyword
            language: Language code
            country: Country code

        Returns:
            List of suggested queries
        """
        cache_key = {
            'method': 'suggestions',
            'keyword': keyword,
            'language': language,
            'country': country
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for autocomplete: {keyword}")
                return cached

        try:
            params = {
                'client': 'firefox',  # or 'chrome'
                'q': keyword,
                'hl': language,
                'gl': country
            }

            response = requests.get(self.base_url, params=params, timeout=10)

            if response.status_code == 200:
                data = response.json()
                suggestions = data[1] if len(data) > 1 else []

                self._track_call('suggestions')

                # Cache results
                if self.cache:
                    self.cache.set(self.source_name, cache_key, suggestions)

                logger.debug(f"Got {len(suggestions)} suggestions for: {keyword}")
                return suggestions
            else:
                logger.warning(f"Autocomplete API returned status {response.status_code}")
                return []

        except Exception as e:
            logger.error(f"Error fetching autocomplete for '{keyword}': {e}")
            return []

    def generate_variations(self,
                           seed_keyword: str,
                           location: str,
                           max_variations: int = 1000) -> List[Dict]:
        """
        Generate keyword variations using autocomplete

        Strategy:
        1. Base keyword
        2. Keyword + location
        3. Keyword + location + alphabet
        4. Question prefixes
        5. "near me" variations

        Args:
            seed_keyword: Base keyword (e.g., 'pizza')
            location: Location string (e.g., 'Columbus OH', 'Glennross')
            max_variations: Max number of variations to generate

        Returns:
            List of variation dicts with metadata
        """
        variations = []
        seen = set()

        # 1. Base keyword
        logger.info(f"Generating variations for: {seed_keyword} + {location}")

        base_suggestions = self.get_suggestions(seed_keyword)
        for sug in base_suggestions:
            if sug not in seen:
                variations.append({
                    'keyword': sug,
                    'type': 'base',
                    'source': 'autocomplete'
                })
                seen.add(sug)
        time.sleep(0.5)

        # 2. Keyword + location
        location_query = f"{seed_keyword} {location}"
        location_suggestions = self.get_suggestions(location_query)
        for sug in location_suggestions:
            if sug not in seen:
                variations.append({
                    'keyword': sug,
                    'type': 'location',
                    'source': 'autocomplete'
                })
                seen.add(sug)
        time.sleep(0.5)

        # 3. Near me variations
        near_me_query = f"{seed_keyword} near me"
        near_suggestions = self.get_suggestions(near_me_query)
        for sug in near_suggestions:
            if sug not in seen:
                variations.append({
                    'keyword': sug,
                    'type': 'near_me',
                    'source': 'autocomplete'
                })
                seen.add(sug)
        time.sleep(0.5)

        # 4. Question prefixes
        question_words = ['how to', 'what is', 'where to', 'why', 'when', 'who']
        for q_word in question_words:
            q_query = f"{q_word} {seed_keyword}"
            q_suggestions = self.get_suggestions(q_query)
            for sug in q_suggestions:
                if sug not in seen:
                    variations.append({
                        'keyword': sug,
                        'type': 'question',
                        'source': 'autocomplete'
                    })
                    seen.add(sug)

            # With location
            q_loc_query = f"{q_word} {seed_keyword} {location}"
            q_loc_suggestions = self.get_suggestions(q_loc_query)
            for sug in q_loc_suggestions:
                if sug not in seen:
                    variations.append({
                        'keyword': sug,
                        'type': 'question_location',
                        'source': 'autocomplete'
                    })
                    seen.add(sug)

            time.sleep(0.5)

            if len(variations) >= max_variations:
                break

        # 5. Alphabet soup (keyword + a, b, c, etc.)
        if len(variations) < max_variations:
            for letter in string.ascii_lowercase:
                alpha_query = f"{seed_keyword} {letter}"
                alpha_suggestions = self.get_suggestions(alpha_query)
                for sug in alpha_suggestions:
                    if sug not in seen:
                        variations.append({
                            'keyword': sug,
                            'type': 'alphabet',
                            'source': 'autocomplete'
                        })
                        seen.add(sug)

                time.sleep(0.3)

                if len(variations) >= max_variations:
                    break

        # 6. Keyword + location + alphabet
        if len(variations) < max_variations:
            for letter in string.ascii_lowercase[:10]:  # First 10 letters
                alpha_loc_query = f"{seed_keyword} {location} {letter}"
                alpha_loc_suggestions = self.get_suggestions(alpha_loc_query)
                for sug in alpha_loc_suggestions:
                    if sug not in seen:
                        variations.append({
                            'keyword': sug,
                            'type': 'location_alphabet',
                            'source': 'autocomplete'
                        })
                        seen.add(sug)

                time.sleep(0.3)

                if len(variations) >= max_variations:
                    break

        logger.info(f"Generated {len(variations)} variations for '{seed_keyword}'")
        return variations[:max_variations]

    def bulk_generate(self,
                     seed_keywords: List[str],
                     location: str,
                     variations_per_keyword: int = 100) -> Dict:
        """
        Generate variations for multiple seed keywords

        Args:
            seed_keywords: List of seed keywords
            location: Location string
            variations_per_keyword: Max variations per seed

        Returns:
            Dict with all variations organized by seed keyword
        """
        results = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'location': location,
            'seed_keywords': seed_keywords,
            'total_variations': 0,
            'by_keyword': {}
        }

        for seed in seed_keywords:
            logger.info(f"Processing seed keyword: {seed}")

            variations = self.generate_variations(seed, location, max_variations=variations_per_keyword)
            results['by_keyword'][seed] = variations
            results['total_variations'] += len(variations)

            # Rate limiting
            time.sleep(1)

        logger.info(f"Bulk generation complete: {results['total_variations']} total variations")
        return results

    def get_local_suggestions(self,
                             category: str,
                             location: str,
                             modifiers: Optional[List[str]] = None) -> Dict:
        """
        Get suggestions for a local business category

        Args:
            category: Business category (e.g., 'restaurant', 'plumber', 'dentist')
            location: Location string
            modifiers: Additional modifiers (e.g., ['best', 'cheap', 'near me'])

        Returns:
            Dict with categorized suggestions
        """
        if modifiers is None:
            modifiers = ['best', 'near me', 'cheap', 'top', 'affordable', '24 hour', 'open now']

        results = {
            'category': category,
            'location': location,
            'suggestions': {
                'base': [],
                'modified': {},
                'questions': []
            }
        }

        # Base: category + location
        base_query = f"{category} {location}"
        results['suggestions']['base'] = self.get_suggestions(base_query)
        time.sleep(0.5)

        # With modifiers
        for modifier in modifiers:
            modified_query = f"{modifier} {category} {location}"
            suggestions = self.get_suggestions(modified_query)
            results['suggestions']['modified'][modifier] = suggestions
            time.sleep(0.5)

        # Questions
        questions = ['how to find', 'where to find', 'what is the best']
        for q in questions:
            q_query = f"{q} {category} {location}"
            suggestions = self.get_suggestions(q_query)
            results['suggestions']['questions'].extend(suggestions)
            time.sleep(0.5)

        return results

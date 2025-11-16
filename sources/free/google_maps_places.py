"""Google Maps Places API integration (FREE tier: 28,000 requests/month)"""
import requests
import time
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class GoogleMapsPlacesSource:
    """
    Google Maps Places API (FREE tier available)
    - Local business categories
    - Review analysis for common themes
    - Place search and details

    Free tier: 28,000 requests/month
    Get API key: https://console.cloud.google.com/google/maps-apis/
    """

    def __init__(self, api_key: str, cache_manager=None, cost_tracker=None, session_id=None):
        self.api_key = api_key
        self.cache = cache_manager
        self.cost_tracker = cost_tracker
        self.session_id = session_id
        self.source_name = "google_maps_places"
        self.base_url = "https://maps.googleapis.com/maps/api/place"
        self.requests_this_session = 0

    def _track_call(self, call_type: str):
        """Track API call (free tier but limited)"""
        self.requests_this_session += 1
        if self.cost_tracker and self.session_id:
            self.cost_tracker.track_call(
                self.session_id,
                self.source_name,
                call_type,
                count=1,
                cost=0.0  # FREE (within limits)
            )
        logger.debug(f"Maps API calls this session: {self.requests_this_session}")

    def nearby_search(self,
                     location: Tuple[float, float],
                     radius: int = 5000,
                     keyword: Optional[str] = None,
                     place_type: Optional[str] = None) -> List[Dict]:
        """
        Search for places near a location

        Args:
            location: (latitude, longitude)
            radius: Search radius in meters
            keyword: Keyword to search for
            place_type: Place type (e.g., 'restaurant', 'store')

        Returns:
            List of places
        """
        cache_key = {
            'method': 'nearby_search',
            'location': location,
            'radius': radius,
            'keyword': keyword,
            'type': place_type
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for nearby search")
                return cached

        if not self.api_key:
            logger.warning("Google Maps API key not provided")
            return []

        try:
            url = f"{self.base_url}/nearbysearch/json"
            params = {
                'key': self.api_key,
                'location': f"{location[0]},{location[1]}",
                'radius': radius
            }

            if keyword:
                params['keyword'] = keyword
            if place_type:
                params['type'] = place_type

            logger.info(f"Searching places near {location}, radius: {radius}m")

            response = requests.get(url, params=params, timeout=10)
            data = response.json()

            if data.get('status') == 'OK':
                places = data.get('results', [])
                self._track_call('nearby_search')

                # Cache results
                if self.cache:
                    self.cache.set(self.source_name, cache_key, places)

                logger.info(f"Found {len(places)} places")
                return places
            else:
                logger.warning(f"Places API returned status: {data.get('status')}")
                return []

        except Exception as e:
            logger.error(f"Error in nearby search: {e}")
            return []

    def text_search(self, query: str, location: Optional[Tuple[float, float]] = None) -> List[Dict]:
        """
        Text-based place search

        Args:
            query: Search query (e.g., "pizza in Columbus OH")
            location: Optional location bias

        Returns:
            List of places
        """
        cache_key = {
            'method': 'text_search',
            'query': query,
            'location': location
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for text search: {query}")
                return cached

        if not self.api_key:
            logger.warning("Google Maps API key not provided")
            return []

        try:
            url = f"{self.base_url}/textsearch/json"
            params = {
                'key': self.api_key,
                'query': query
            }

            if location:
                params['location'] = f"{location[0]},{location[1]}"

            logger.info(f"Text search: {query}")

            response = requests.get(url, params=params, timeout=10)
            data = response.json()

            if data.get('status') == 'OK':
                places = data.get('results', [])
                self._track_call('text_search')

                # Cache results
                if self.cache:
                    self.cache.set(self.source_name, cache_key, places)

                logger.info(f"Found {len(places)} places for '{query}'")
                return places
            else:
                logger.warning(f"Places API returned status: {data.get('status')}")
                return []

        except Exception as e:
            logger.error(f"Error in text search: {e}")
            return []

    def get_place_details(self, place_id: str, fields: Optional[List[str]] = None) -> Optional[Dict]:
        """
        Get detailed information about a place

        Args:
            place_id: Google Place ID
            fields: List of fields to retrieve (affects cost)

        Returns:
            Place details dict
        """
        if fields is None:
            # Basic fields (free)
            fields = ['name', 'rating', 'formatted_address', 'types', 'price_level']

        cache_key = {
            'method': 'place_details',
            'place_id': place_id,
            'fields': ','.join(sorted(fields))
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for place details: {place_id}")
                return cached

        if not self.api_key:
            logger.warning("Google Maps API key not provided")
            return None

        try:
            url = f"{self.base_url}/details/json"
            params = {
                'key': self.api_key,
                'place_id': place_id,
                'fields': ','.join(fields)
            }

            response = requests.get(url, params=params, timeout=10)
            data = response.json()

            if data.get('status') == 'OK':
                result = data.get('result', {})
                self._track_call('place_details')

                # Cache results
                if self.cache:
                    self.cache.set(self.source_name, cache_key, result)

                return result
            else:
                logger.warning(f"Place details API returned status: {data.get('status')}")
                return None

        except Exception as e:
            logger.error(f"Error getting place details: {e}")
            return None

    def analyze_local_categories(self,
                                location: Tuple[float, float],
                                radius: int = 5000,
                                categories: Optional[List[str]] = None) -> Dict:
        """
        Analyze what types of businesses exist in an area

        Args:
            location: (lat, lon)
            radius: Search radius in meters
            categories: List of categories to search (None = use defaults)

        Returns:
            Analysis of local business landscape
        """
        if categories is None:
            categories = [
                'restaurant', 'cafe', 'bar', 'gym', 'store',
                'school', 'hospital', 'park', 'shopping_mall',
                'bank', 'pharmacy', 'gas_station', 'real_estate_agency'
            ]

        results = {
            'timestamp': datetime.now().isoformat(),
            'location': location,
            'radius': radius,
            'categories_analyzed': categories,
            'business_counts': {},
            'top_businesses': {},
            'missing_categories': []
        }

        for category in categories:
            logger.info(f"Analyzing category: {category}")

            places = self.nearby_search(
                location=location,
                radius=radius,
                place_type=category
            )

            results['business_counts'][category] = len(places)

            if len(places) > 0:
                # Get top-rated businesses
                sorted_places = sorted(places, key=lambda x: x.get('rating', 0), reverse=True)
                results['top_businesses'][category] = sorted_places[:5]  # Top 5
            else:
                results['missing_categories'].append(category)

            time.sleep(1)  # Rate limiting

        # Identify opportunities (categories with few businesses)
        opportunities = {
            k: v for k, v in results['business_counts'].items()
            if 0 < v < 3  # 1-2 businesses = potential opportunity
        }
        results['opportunities'] = opportunities

        return results

    def extract_review_themes(self, place_id: str, max_reviews: int = 5) -> Dict:
        """
        Extract common themes from place reviews
        Note: Reviews require additional API credit

        Args:
            place_id: Google Place ID
            max_reviews: Max reviews to analyze

        Returns:
            Dict with review analysis
        """
        # Get place details with reviews
        details = self.get_place_details(
            place_id,
            fields=['name', 'reviews', 'rating', 'user_ratings_total']
        )

        if not details or 'reviews' not in details:
            return {}

        reviews = details.get('reviews', [])[:max_reviews]

        # Simple keyword extraction from reviews
        all_text = ' '.join([r.get('text', '') for r in reviews])
        words = all_text.lower().split()

        # Count common words (you can enhance with NLP)
        word_freq = {}
        for word in words:
            if len(word) > 3:  # Skip short words
                word_freq[word] = word_freq.get(word, 0) + 1

        top_words = dict(sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:20])

        return {
            'place_name': details.get('name'),
            'rating': details.get('rating'),
            'total_ratings': details.get('user_ratings_total'),
            'reviews_analyzed': len(reviews),
            'common_themes': top_words,
            'sample_reviews': [r.get('text', '')[:200] for r in reviews[:3]]
        }

    def get_local_search_insights(self,
                                 location: Tuple[float, float],
                                 neighborhood: str,
                                 keywords: List[str]) -> Dict:
        """
        Get insights about what people are searching for locally

        Args:
            location: (lat, lon)
            neighborhood: Neighborhood name
            keywords: List of keywords to research

        Returns:
            Dict with local search insights
        """
        results = {
            'timestamp': datetime.now().isoformat(),
            'location': location,
            'neighborhood': neighborhood,
            'keywords_analyzed': keywords,
            'results_by_keyword': {}
        }

        for keyword in keywords:
            logger.info(f"Analyzing local demand for: {keyword}")

            # Search for keyword in area
            query = f"{keyword} near {neighborhood}"
            places = self.text_search(query, location=location)

            results['results_by_keyword'][keyword] = {
                'total_results': len(places),
                'top_result': places[0] if places else None,
                'competition_level': 'high' if len(places) > 10 else 'medium' if len(places) > 5 else 'low',
                'opportunity_score': max(0, 10 - len(places))  # More opportunity with fewer results
            }

            time.sleep(1)

        return results

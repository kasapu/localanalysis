"""Google Trends integration using pytrends (FREE)"""
from pytrends.request import TrendReq
from typing import Dict, List, Optional
import pandas as pd
import time
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class GoogleTrendsSource:
    """
    Free Google Trends data source
    - Geographic trends by region
    - Related queries (top & rising)
    - Interest over time
    - Related topics
    """

    def __init__(self, cache_manager=None, cost_tracker=None, session_id=None):
        self.pytrends = TrendReq(hl='en-US', tz=360)
        self.cache = cache_manager
        self.cost_tracker = cost_tracker
        self.session_id = session_id
        self.source_name = "google_trends"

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

    def get_interest_by_region(self,
                               keyword: str,
                               geo: str = 'US',
                               resolution: str = 'CITY',
                               timeframe: str = 'today 3-m') -> Optional[pd.DataFrame]:
        """
        Get interest by region for a keyword

        Args:
            keyword: Search term
            geo: Country code (e.g., 'US')
            resolution: 'COUNTRY', 'REGION', 'CITY', or 'DMA'
            timeframe: 'today 3-m', 'today 12-m', etc.

        Returns:
            DataFrame with locations and interest scores
        """
        cache_key = {
            'method': 'interest_by_region',
            'keyword': keyword,
            'geo': geo,
            'resolution': resolution,
            'timeframe': timeframe
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for interest_by_region: {keyword}")
                return pd.DataFrame(cached)

        try:
            logger.info(f"Fetching interest by region for: {keyword} ({geo}, {resolution})")

            self.pytrends.build_payload([keyword], geo=geo, timeframe=timeframe)
            time.sleep(2)  # Rate limiting

            df = self.pytrends.interest_by_region(resolution=resolution, inc_low_vol=True, inc_geo_code=False)

            self._track_call('interest_by_region')

            # Cache results
            if self.cache and not df.empty:
                self.cache.set(self.source_name, cache_key, df.to_dict())

            return df

        except Exception as e:
            logger.error(f"Error fetching interest by region for '{keyword}': {e}")
            return None

    def get_related_queries(self,
                           keyword: str,
                           geo: str = 'US',
                           timeframe: str = 'today 3-m') -> Optional[Dict]:
        """
        Get related queries (top & rising)

        Returns:
            Dict with 'top' and 'rising' DataFrames
        """
        cache_key = {
            'method': 'related_queries',
            'keyword': keyword,
            'geo': geo,
            'timeframe': timeframe
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for related_queries: {keyword}")
                # Convert back to DataFrames
                result = {}
                for key, val in cached.items():
                    result[key] = {
                        'top': pd.DataFrame(val['top']) if val['top'] else pd.DataFrame(),
                        'rising': pd.DataFrame(val['rising']) if val['rising'] else pd.DataFrame()
                    }
                return result

        try:
            logger.info(f"Fetching related queries for: {keyword} ({geo})")

            self.pytrends.build_payload([keyword], geo=geo, timeframe=timeframe)
            time.sleep(2)  # Rate limiting

            related = self.pytrends.related_queries()

            self._track_call('related_queries')

            # Cache results
            if self.cache and related:
                # Convert DataFrames to dicts for caching
                cache_data = {}
                for kw, data in related.items():
                    cache_data[kw] = {
                        'top': data['top'].to_dict() if data['top'] is not None and not data['top'].empty else None,
                        'rising': data['rising'].to_dict() if data['rising'] is not None and not data['rising'].empty else None
                    }
                self.cache.set(self.source_name, cache_key, cache_data)

            return related

        except Exception as e:
            logger.error(f"Error fetching related queries for '{keyword}': {e}")
            return None

    def get_related_topics(self,
                          keyword: str,
                          geo: str = 'US',
                          timeframe: str = 'today 3-m') -> Optional[Dict]:
        """
        Get related topics (top & rising)

        Returns:
            Dict with 'top' and 'rising' DataFrames
        """
        cache_key = {
            'method': 'related_topics',
            'keyword': keyword,
            'geo': geo,
            'timeframe': timeframe
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for related_topics: {keyword}")
                result = {}
                for key, val in cached.items():
                    result[key] = {
                        'top': pd.DataFrame(val['top']) if val['top'] else pd.DataFrame(),
                        'rising': pd.DataFrame(val['rising']) if val['rising'] else pd.DataFrame()
                    }
                return result

        try:
            logger.info(f"Fetching related topics for: {keyword} ({geo})")

            self.pytrends.build_payload([keyword], geo=geo, timeframe=timeframe)
            time.sleep(2)  # Rate limiting

            topics = self.pytrends.related_topics()

            self._track_call('related_topics')

            # Cache results
            if self.cache and topics:
                cache_data = {}
                for kw, data in topics.items():
                    cache_data[kw] = {
                        'top': data['top'].to_dict() if data['top'] is not None and not data['top'].empty else None,
                        'rising': data['rising'].to_dict() if data['rising'] is not None and not data['rising'].empty else None
                    }
                self.cache.set(self.source_name, cache_key, cache_data)

            return topics

        except Exception as e:
            logger.error(f"Error fetching related topics for '{keyword}': {e}")
            return None

    def get_trending_searches(self, geo: str = 'united_states') -> Optional[pd.DataFrame]:
        """
        Get trending searches for a country

        Args:
            geo: Country name (e.g., 'united_states')

        Returns:
            DataFrame with trending searches
        """
        cache_key = {
            'method': 'trending_searches',
            'geo': geo,
            'date': datetime.now().strftime('%Y-%m-%d')  # Cache per day
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for trending_searches: {geo}")
                return pd.DataFrame(cached)

        try:
            logger.info(f"Fetching trending searches for: {geo}")

            df = self.pytrends.trending_searches(pn=geo)
            time.sleep(2)

            self._track_call('trending_searches')

            # Cache results
            if self.cache and not df.empty:
                self.cache.set(self.source_name, cache_key, df.to_dict())

            return df

        except Exception as e:
            logger.error(f"Error fetching trending searches for '{geo}': {e}")
            return None

    def analyze_local_trends(self,
                            seed_keywords: List[str],
                            city: str,
                            state: str,
                            timeframe: str = 'today 3-m') -> Dict:
        """
        Comprehensive local trends analysis

        Args:
            seed_keywords: List of keywords to analyze
            city: City name (e.g., 'Columbus')
            state: State code (e.g., 'OH')
            timeframe: Time period

        Returns:
            Dict with all trends data
        """
        geo_code = f'US-{state}'  # e.g., 'US-OH' for Ohio

        results = {
            'location': f"{city}, {state}",
            'timeframe': timeframe,
            'timestamp': datetime.now().isoformat(),
            'keywords_analyzed': seed_keywords,
            'regional_interest': {},
            'related_queries': {},
            'related_topics': {},
            'rising_trends': []
        }

        for keyword in seed_keywords:
            logger.info(f"Analyzing trends for: {keyword}")

            # Get regional interest
            interest = self.get_interest_by_region(
                keyword,
                geo=geo_code,
                resolution='CITY',
                timeframe=timeframe
            )

            if interest is not None and not interest.empty:
                # Filter for target city
                city_interest = interest[interest.index.str.contains(city, case=False, na=False)]
                if not city_interest.empty:
                    results['regional_interest'][keyword] = city_interest.to_dict()

            # Get related queries
            related_q = self.get_related_queries(keyword, geo=geo_code, timeframe=timeframe)
            if related_q and keyword in related_q:
                results['related_queries'][keyword] = {
                    'top': related_q[keyword]['top'].to_dict() if related_q[keyword]['top'] is not None else {},
                    'rising': related_q[keyword]['rising'].to_dict() if related_q[keyword]['rising'] is not None else {}
                }

                # Extract rising trends
                if related_q[keyword]['rising'] is not None and not related_q[keyword]['rising'].empty:
                    for _, row in related_q[keyword]['rising'].iterrows():
                        results['rising_trends'].append({
                            'seed_keyword': keyword,
                            'query': row.get('query', ''),
                            'value': row.get('value', 0)
                        })

            # Get related topics
            related_t = self.get_related_topics(keyword, geo=geo_code, timeframe=timeframe)
            if related_t and keyword in related_t:
                results['related_topics'][keyword] = {
                    'top': related_t[keyword]['top'].to_dict() if related_t[keyword]['top'] is not None else {},
                    'rising': related_t[keyword]['rising'].to_dict() if related_t[keyword]['rising'] is not None else {}
                }

            time.sleep(3)  # Rate limiting between keywords

        return results

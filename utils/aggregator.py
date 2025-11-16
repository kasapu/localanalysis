"""Data aggregator - combines data from multiple sources"""
from typing import Dict, List, Any
import logging
from collections import Counter
import re

logger = logging.getLogger(__name__)


class DataAggregator:
    """Aggregates data from multiple sources into unified insights"""

    def __init__(self):
        self.data = {
            'google_trends': {},
            'reddit': {},
            'autocomplete': {},
            'google_maps': {}
        }

    def add_google_trends_data(self, data: Dict):
        """Add Google Trends data"""
        self.data['google_trends'] = data
        logger.debug("Added Google Trends data")

    def add_reddit_data(self, data: Dict):
        """Add Reddit data"""
        self.data['reddit'] = data
        logger.debug("Added Reddit data")

    def add_autocomplete_data(self, data: Dict):
        """Add autocomplete data"""
        self.data['autocomplete'] = data
        logger.debug("Added autocomplete data")

    def add_google_maps_data(self, data: Dict):
        """Add Google Maps data"""
        self.data['google_maps'] = data
        logger.debug("Added Google Maps data")

    def aggregate_keywords(self, min_mentions: int = 2) -> List[Dict]:
        """
        Aggregate keywords from all sources

        Returns:
            List of keyword dicts with source attribution and frequency
        """
        keywords = {}

        # From Google Trends - related queries
        if 'related_queries' in self.data['google_trends']:
            for seed, queries in self.data['google_trends']['related_queries'].items():
                if queries and 'top' in queries:
                    for query in queries['top']:
                        if isinstance(query, dict) and 'query' in query:
                            kw = query['query'].lower()
                            if kw not in keywords:
                                keywords[kw] = {
                                    'keyword': kw,
                                    'sources': [],
                                    'frequency': 0,
                                    'rising_score': 0,
                                    'confidence': 0
                                }
                            keywords[kw]['sources'].append('google_trends_top')
                            keywords[kw]['frequency'] += 1
                            keywords[kw]['confidence'] += 0.3

                if queries and 'rising' in queries:
                    for query in queries['rising']:
                        if isinstance(query, dict) and 'query' in query:
                            kw = query['query'].lower()
                            if kw not in keywords:
                                keywords[kw] = {
                                    'keyword': kw,
                                    'sources': [],
                                    'frequency': 0,
                                    'rising_score': 0,
                                    'confidence': 0
                                }
                            keywords[kw]['sources'].append('google_trends_rising')
                            keywords[kw]['frequency'] += 2  # Rising queries weighted more
                            keywords[kw]['rising_score'] = query.get('value', 0)
                            keywords[kw]['confidence'] += 0.4

        # From autocomplete
        if 'by_keyword' in self.data['autocomplete']:
            for seed, variations in self.data['autocomplete']['by_keyword'].items():
                for var in variations:
                    kw = var['keyword'].lower()
                    if kw not in keywords:
                        keywords[kw] = {
                            'keyword': kw,
                            'sources': [],
                            'frequency': 0,
                            'rising_score': 0,
                            'confidence': 0
                        }
                    keywords[kw]['sources'].append(f"autocomplete_{var['type']}")
                    keywords[kw]['frequency'] += 1
                    keywords[kw]['confidence'] += 0.2

        # From Reddit - common keywords
        if 'common_keywords' in self.data['reddit']:
            for kw, freq in self.data['reddit']['common_keywords'].items():
                if kw not in keywords:
                    keywords[kw] = {
                        'keyword': kw,
                        'sources': [],
                        'frequency': 0,
                        'rising_score': 0,
                        'confidence': 0
                    }
                keywords[kw]['sources'].append('reddit')
                keywords[kw]['frequency'] += freq
                keywords[kw]['confidence'] += 0.25

        # Filter by minimum mentions and sort
        filtered = [
            kw_data for kw_data in keywords.values()
            if kw_data['frequency'] >= min_mentions
        ]

        # Normalize confidence scores
        for kw_data in filtered:
            kw_data['confidence'] = min(1.0, kw_data['confidence'])
            kw_data['sources'] = list(set(kw_data['sources']))  # Deduplicate

        # Sort by frequency and confidence
        filtered.sort(key=lambda x: (x['frequency'], x['confidence']), reverse=True)

        logger.info(f"Aggregated {len(filtered)} keywords from all sources")
        return filtered

    def aggregate_questions(self) -> List[Dict]:
        """
        Aggregate questions from all sources

        Returns:
            List of question dicts with source attribution
        """
        questions = []

        # From Reddit
        if 'all_questions' in self.data['reddit']:
            for q in self.data['reddit']['all_questions']:
                questions.append({
                    'question': q,
                    'source': 'reddit',
                    'confidence': 'medium'
                })

        # From autocomplete (question type)
        if 'by_keyword' in self.data['autocomplete']:
            for seed, variations in self.data['autocomplete']['by_keyword'].items():
                for var in variations:
                    if var['type'] in ['question', 'question_location']:
                        questions.append({
                            'question': var['keyword'],
                            'source': 'autocomplete',
                            'confidence': 'high'
                        })

        # Deduplicate
        seen = set()
        unique_questions = []
        for q in questions:
            q_lower = q['question'].lower().strip()
            if q_lower not in seen and len(q_lower) > 10:  # Filter very short questions
                seen.add(q_lower)
                unique_questions.append(q)

        logger.info(f"Aggregated {len(unique_questions)} unique questions")
        return unique_questions

    def identify_trends(self) -> List[Dict]:
        """
        Identify rising trends from all sources

        Returns:
            List of trend dicts
        """
        trends = []

        # From Google Trends - rising trends
        if 'rising_trends' in self.data['google_trends']:
            for trend in self.data['google_trends']['rising_trends']:
                trends.append({
                    'trend': trend['query'],
                    'source': 'google_trends',
                    'value': trend.get('value', 0),
                    'confidence': 'high',
                    'seed_keyword': trend.get('seed_keyword', '')
                })

        # Sort by value
        trends.sort(key=lambda x: x['value'], reverse=True)

        logger.info(f"Identified {len(trends)} rising trends")
        return trends

    def identify_pain_points(self) -> List[Dict]:
        """
        Identify local pain points and unmet needs

        Returns:
            List of pain point dicts
        """
        pain_points = []

        # From Reddit posts
        if 'posts_by_subreddit' in self.data['reddit']:
            for subreddit, data in self.data['reddit']['posts_by_subreddit'].items():
                posts = data.get('posts', [])

                # Look for problem indicators
                problem_keywords = [
                    'problem', 'issue', 'broken', 'need help', 'looking for',
                    'cant find', "can't find", 'where can i', 'anyone know',
                    'frustrated', 'difficult'
                ]

                for post in posts:
                    text = (post['title'] + ' ' + post['selftext']).lower()

                    for keyword in problem_keywords:
                        if keyword in text:
                            pain_points.append({
                                'text': post['title'],
                                'source': f"r/{subreddit}",
                                'score': post['score'],
                                'indicator': keyword,
                                'confidence': 'medium'
                            })
                            break  # Only count once per post

        # Sort by score (popularity)
        pain_points.sort(key=lambda x: x['score'], reverse=True)

        # Deduplicate similar pain points
        unique_pain_points = []
        seen_texts = set()
        for pp in pain_points:
            text_lower = pp['text'].lower()[:50]  # First 50 chars
            if text_lower not in seen_texts:
                seen_texts.add(text_lower)
                unique_pain_points.append(pp)

        logger.info(f"Identified {len(unique_pain_points)} pain points")
        return unique_pain_points[:50]  # Top 50

    def identify_opportunities(self) -> List[Dict]:
        """
        Identify content and business opportunities

        Returns:
            List of opportunity dicts
        """
        opportunities = []

        # From Google Maps - missing or low-competition categories
        if 'opportunities' in self.data['google_maps']:
            for category, count in self.data['google_maps']['opportunities'].items():
                opportunities.append({
                    'type': 'business',
                    'category': category,
                    'competition': 'low',
                    'existing_businesses': count,
                    'opportunity_score': 10 - count,
                    'source': 'google_maps',
                    'confidence': 'high'
                })

        # From keywords with high search but low competition
        keywords = self.aggregate_keywords()
        for kw_data in keywords[:20]:  # Top 20 keywords
            if 'google_trends_rising' in kw_data['sources']:
                opportunities.append({
                    'type': 'content',
                    'keyword': kw_data['keyword'],
                    'trend': 'rising',
                    'frequency': kw_data['frequency'],
                    'opportunity_score': kw_data['rising_score'] / 100 if kw_data['rising_score'] > 0 else 5,
                    'source': 'google_trends',
                    'confidence': 'high'
                })

        # From unanswered questions
        questions = self.aggregate_questions()
        for q in questions[:10]:  # Top 10 questions
            opportunities.append({
                'type': 'content',
                'question': q['question'],
                'opportunity_score': 7,
                'source': q['source'],
                'confidence': q['confidence']
            })

        # Sort by opportunity score
        opportunities.sort(key=lambda x: x['opportunity_score'], reverse=True)

        logger.info(f"Identified {len(opportunities)} opportunities")
        return opportunities

    def categorize_intent(self, keyword: str) -> str:
        """
        Categorize search intent

        Returns:
            Intent category: informational, commercial, transactional, local, navigational
        """
        keyword_lower = keyword.lower()

        # Local intent
        if any(word in keyword_lower for word in ['near me', 'near', 'in ', 'columbus', 'glennross', 'zip']):
            return 'local'

        # Transactional intent
        if any(word in keyword_lower for word in ['buy', 'purchase', 'order', 'book', 'reserve', 'hire']):
            return 'transactional'

        # Commercial intent
        if any(word in keyword_lower for word in ['best', 'top', 'review', 'compare', 'vs', 'versus', 'cheap', 'affordable']):
            return 'commercial'

        # Informational intent
        if any(word in keyword_lower for word in ['how to', 'what is', 'why', 'guide', 'tutorial', 'learn']):
            return 'informational'

        # Navigational intent
        if any(word in keyword_lower for word in ['website', 'login', 'contact', 'hours', 'address']):
            return 'navigational'

        return 'informational'  # Default

    def generate_summary(self) -> Dict:
        """
        Generate comprehensive summary of aggregated data

        Returns:
            Summary dict with all insights
        """
        summary = {
            'data_sources_used': [],
            'total_keywords': 0,
            'total_questions': 0,
            'total_trends': 0,
            'total_pain_points': 0,
            'total_opportunities': 0,
            'top_keywords': [],
            'top_questions': [],
            'rising_trends': [],
            'pain_points': [],
            'opportunities': [],
            'intent_breakdown': {}
        }

        # Identify which sources have data
        for source, data in self.data.items():
            if data:
                summary['data_sources_used'].append(source)

        # Aggregate insights
        keywords = self.aggregate_keywords()
        questions = self.aggregate_questions()
        trends = self.identify_trends()
        pain_points = self.identify_pain_points()
        opportunities = self.identify_opportunities()

        summary['total_keywords'] = len(keywords)
        summary['total_questions'] = len(questions)
        summary['total_trends'] = len(trends)
        summary['total_pain_points'] = len(pain_points)
        summary['total_opportunities'] = len(opportunities)

        summary['top_keywords'] = keywords[:100]  # Top 100
        summary['top_questions'] = questions[:50]  # Top 50
        summary['rising_trends'] = trends[:20]  # Top 20
        summary['pain_points'] = pain_points[:30]  # Top 30
        summary['opportunities'] = opportunities[:30]  # Top 30

        # Intent breakdown
        intent_counts = Counter()
        for kw_data in keywords[:100]:
            intent = self.categorize_intent(kw_data['keyword'])
            intent_counts[intent] += 1

        summary['intent_breakdown'] = dict(intent_counts)

        logger.info(f"Generated summary with {summary['total_keywords']} keywords, "
                   f"{summary['total_questions']} questions, {summary['total_opportunities']} opportunities")

        return summary

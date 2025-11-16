"""Advanced analysis utilities for extracting deeper insights"""
from typing import Dict, List
import re
from collections import Counter
import logging

logger = logging.getLogger(__name__)


class InsightAnalyzer:
    """Provides advanced analysis of aggregated data"""

    def __init__(self):
        self.stop_words = {
            'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and', 'or', 'but',
            'in', 'with', 'to', 'for', 'of', 'as', 'by', 'that', 'this',
            'it', 'from', 'are', 'was', 'were', 'been', 'be', 'have', 'has',
            'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'
        }

    def extract_topics(self, keywords: List[Dict], top_n: int = 10) -> List[Dict]:
        """
        Extract main topics from keywords using simple word frequency

        Args:
            keywords: List of keyword dicts
            top_n: Number of top topics to return

        Returns:
            List of topic dicts
        """
        word_freq = Counter()

        for kw_data in keywords:
            words = kw_data['keyword'].lower().split()
            for word in words:
                # Clean word
                word = re.sub(r'[^a-z0-9]', '', word)
                if len(word) > 3 and word not in self.stop_words:
                    word_freq[word] += kw_data.get('frequency', 1)

        topics = []
        for word, freq in word_freq.most_common(top_n):
            # Find related keywords
            related = [
                kw_data['keyword']
                for kw_data in keywords
                if word in kw_data['keyword'].lower()
            ][:5]

            topics.append({
                'topic': word,
                'frequency': freq,
                'related_keywords': related,
                'keyword_count': len(related)
            })

        logger.info(f"Extracted {len(topics)} main topics")
        return topics

    def identify_question_patterns(self, questions: List[Dict]) -> Dict:
        """
        Analyze question patterns (what, how, where, etc.)

        Args:
            questions: List of question dicts

        Returns:
            Dict with question pattern analysis
        """
        patterns = {
            'what': [],
            'how': [],
            'where': [],
            'why': [],
            'when': [],
            'who': [],
            'which': [],
            'other': []
        }

        for q_data in questions:
            q = q_data['question'].lower()

            categorized = False
            for pattern in patterns.keys():
                if q.startswith(pattern) or f" {pattern} " in q:
                    patterns[pattern].append(q_data)
                    categorized = True
                    break

            if not categorized:
                patterns['other'].append(q_data)

        # Calculate percentages
        total = len(questions)
        pattern_stats = {}
        for pattern, qs in patterns.items():
            if qs:
                pattern_stats[pattern] = {
                    'count': len(qs),
                    'percentage': round(len(qs) / total * 100, 1),
                    'examples': [q['question'] for q in qs[:3]]
                }

        logger.info(f"Analyzed {total} questions into {len(pattern_stats)} patterns")
        return pattern_stats

    def identify_seasonal_trends(self, trends: List[Dict]) -> Dict:
        """
        Identify if any trends appear seasonal

        Args:
            trends: List of trend dicts

        Returns:
            Dict with seasonal analysis
        """
        seasonal_keywords = {
            'spring': ['spring', 'easter', 'garden', 'plant', 'flowers'],
            'summer': ['summer', 'pool', 'beach', 'vacation', 'bbq', 'grill'],
            'fall': ['fall', 'autumn', 'halloween', 'thanksgiving', 'pumpkin'],
            'winter': ['winter', 'christmas', 'holiday', 'snow', 'ski', 'ice']
        }

        seasonal_trends = {season: [] for season in seasonal_keywords.keys()}
        seasonal_trends['year_round'] = []

        for trend in trends:
            trend_text = trend.get('trend', '').lower()

            categorized = False
            for season, keywords in seasonal_keywords.items():
                if any(kw in trend_text for kw in keywords):
                    seasonal_trends[season].append(trend)
                    categorized = True
                    break

            if not categorized:
                seasonal_trends['year_round'].append(trend)

        result = {}
        for season, trends_list in seasonal_trends.items():
            if trends_list:
                result[season] = {
                    'count': len(trends_list),
                    'trends': trends_list[:5]  # Top 5
                }

        return result

    def generate_content_ideas(self, summary: Dict, count: int = 20) -> List[Dict]:
        """
        Generate content marketing ideas based on insights

        Args:
            summary: Aggregated summary data
            count: Number of ideas to generate

        Returns:
            List of content idea dicts
        """
        ideas = []

        # From top questions
        for q_data in summary.get('top_questions', [])[:10]:
            ideas.append({
                'type': 'blog_post',
                'title': q_data['question'],
                'reason': 'Answer common question',
                'source': q_data['source'],
                'confidence': q_data['confidence'],
                'priority': 'high' if q_data['confidence'] == 'high' else 'medium'
            })

        # From rising trends
        for trend in summary.get('rising_trends', [])[:5]:
            ideas.append({
                'type': 'blog_post',
                'title': f"Everything You Need to Know About {trend['trend'].title()}",
                'reason': 'Capitalize on rising trend',
                'source': 'google_trends',
                'confidence': 'high',
                'priority': 'high'
            })

        # From pain points
        for pp in summary.get('pain_points', [])[:5]:
            ideas.append({
                'type': 'solution_guide',
                'title': f"How to Solve: {pp['text']}",
                'reason': 'Address local pain point',
                'source': pp['source'],
                'confidence': pp['confidence'],
                'priority': 'high'
            })

        # From top keywords
        for kw in summary.get('top_keywords', [])[:10]:
            ideas.append({
                'type': 'seo_content',
                'title': f"Local Guide: {kw['keyword'].title()}",
                'reason': 'Target high-volume keyword',
                'source': ', '.join(kw['sources']),
                'confidence': f"{kw['confidence']:.1f}",
                'priority': 'high' if kw['confidence'] > 0.7 else 'medium'
            })

        # Sort by priority
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        ideas.sort(key=lambda x: priority_order.get(x['priority'], 3))

        logger.info(f"Generated {len(ideas)} content ideas")
        return ideas[:count]

    def calculate_opportunity_score(self, keyword_data: Dict, maps_data: Dict = None) -> float:
        """
        Calculate opportunity score for a keyword (0-10 scale)

        Factors:
        - Keyword frequency
        - Rising trend
        - Low competition (from maps data)
        - High confidence

        Args:
            keyword_data: Keyword dict
            maps_data: Optional Google Maps data

        Returns:
            Opportunity score (0-10)
        """
        score = 5.0  # Base score

        # Frequency boost (up to +2)
        freq = keyword_data.get('frequency', 0)
        score += min(2.0, freq / 10)

        # Rising trend boost (up to +2)
        rising = keyword_data.get('rising_score', 0)
        if rising > 0:
            score += min(2.0, rising / 100)

        # Confidence boost (up to +1)
        confidence = keyword_data.get('confidence', 0)
        score += confidence

        # Low competition boost (up to +1)
        if maps_data:
            kw = keyword_data['keyword']
            for category, data in maps_data.get('results_by_keyword', {}).items():
                if category.lower() in kw.lower():
                    if data.get('competition_level') == 'low':
                        score += 1.0
                    elif data.get('competition_level') == 'medium':
                        score += 0.5

        return min(10.0, score)

    def generate_recommendations(self, summary: Dict) -> List[str]:
        """
        Generate actionable recommendations based on analysis

        Args:
            summary: Aggregated summary

        Returns:
            List of recommendation strings
        """
        recommendations = []

        # Based on data sources
        sources = summary.get('data_sources_used', [])
        if len(sources) < 3:
            recommendations.append(
                f"TIP: Only {len(sources)} data sources active. Enable more sources for richer insights."
            )

        # Based on keywords
        keywords = summary.get('top_keywords', [])
        if keywords:
            top_kw = keywords[0]
            recommendations.append(
                f"FOCUS: '{top_kw['keyword']}' appears most frequently. Create content targeting this keyword."
            )

        # Based on questions
        questions = summary.get('top_questions', [])
        if len(questions) > 10:
            recommendations.append(
                f"CONTENT: {len(questions)} questions identified. Create FAQ or blog posts answering top questions."
            )

        # Based on trends
        trends = summary.get('rising_trends', [])
        if trends:
            recommendations.append(
                f"TRENDING: {len(trends)} rising trends detected. Act quickly to create timely content."
            )

        # Based on pain points
        pain_points = summary.get('pain_points', [])
        if pain_points:
            recommendations.append(
                f"OPPORTUNITY: {len(pain_points)} local pain points identified. "
                f"Position your service/content as the solution."
            )

        # Based on intent
        intent = summary.get('intent_breakdown', {})
        if 'local' in intent and intent['local'] > 0:
            recommendations.append(
                f"LOCAL SEO: {intent['local']} keywords have local intent. "
                f"Optimize Google My Business and local listings."
            )

        # Based on opportunities
        opportunities = summary.get('opportunities', [])
        business_opps = [o for o in opportunities if o.get('type') == 'business']
        if business_opps:
            recommendations.append(
                f"BUSINESS: {len(business_opps)} low-competition business categories identified. "
                f"Consider these niches for new ventures."
            )

        # General recommendations
        recommendations.extend([
            "NEXT STEPS: Export data to CSV/Excel for deeper analysis in your preferred tools.",
            "VALIDATION: Cross-reference insights with your own customer data for validation.",
            "MONITORING: Run this analysis monthly to track changing trends and search patterns."
        ])

        logger.info(f"Generated {len(recommendations)} recommendations")
        return recommendations

    def identify_content_gaps(self, keywords: List[Dict], questions: List[Dict]) -> List[Dict]:
        """
        Identify content gaps - topics being searched but not adequately covered

        Args:
            keywords: List of keyword dicts
            questions: List of question dicts

        Returns:
            List of content gap dicts
        """
        gaps = []

        # Questions without clear keyword matches
        for q_data in questions:
            q = q_data['question'].lower()

            # Check if any top keyword addresses this question
            covered = False
            for kw_data in keywords[:50]:
                if any(word in kw_data['keyword'].lower() for word in q.split() if len(word) > 4):
                    covered = True
                    break

            if not covered:
                gaps.append({
                    'type': 'unanswered_question',
                    'content': q_data['question'],
                    'source': q_data['source'],
                    'priority': 'high'
                })

        # Keywords with high frequency but no associated questions
        for kw_data in keywords[:30]:
            has_question = False
            for q_data in questions:
                if kw_data['keyword'].lower() in q_data['question'].lower():
                    has_question = True
                    break

            if not has_question and kw_data['frequency'] > 5:
                gaps.append({
                    'type': 'missing_faq',
                    'content': f"Create FAQ for '{kw_data['keyword']}'",
                    'keyword': kw_data['keyword'],
                    'priority': 'medium'
                })

        logger.info(f"Identified {len(gaps)} content gaps")
        return gaps[:20]  # Top 20

"""Reddit scraper for local community insights (FREE)"""
import praw
from typing import Dict, List, Optional
import re
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class RedditSource:
    """
    Free Reddit data source for local community insights
    - Search local subreddits
    - Extract questions and discussions
    - Identify pain points and needs
    """

    def __init__(self,
                 client_id: Optional[str] = None,
                 client_secret: Optional[str] = None,
                 user_agent: Optional[str] = None,
                 cache_manager=None,
                 cost_tracker=None,
                 session_id=None):
        """
        Initialize Reddit API client

        For FREE usage, you need to create a Reddit app:
        1. Go to https://www.reddit.com/prefs/apps
        2. Click "Create App" or "Create Another App"
        3. Select "script"
        4. Get client_id and client_secret
        """
        self.cache = cache_manager
        self.cost_tracker = cost_tracker
        self.session_id = session_id
        self.source_name = "reddit"

        # If no credentials, use read-only mode
        if client_id and client_secret:
            self.reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent or "LocalSearchAgent/1.0"
            )
        else:
            # Read-only mode (limited functionality but still works)
            self.reddit = praw.Reddit(
                client_id="",
                client_secret="",
                user_agent="LocalSearchAgent/1.0"
            )
            logger.warning("Reddit running in limited mode. Set credentials for full access.")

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

    def _extract_questions(self, text: str) -> List[str]:
        """Extract question-like patterns from text"""
        questions = []

        # Split into sentences
        sentences = re.split(r'[.!?]+', text)

        for sent in sentences:
            sent = sent.strip()
            # Look for question patterns
            if any([
                sent.lower().startswith(q) for q in ['what', 'where', 'when', 'why', 'how', 'who', 'which', 'can', 'does', 'is', 'are']
            ]) or sent.endswith('?'):
                questions.append(sent)

        return questions

    def search_subreddit(self,
                        subreddit_name: str,
                        query: str,
                        limit: int = 100,
                        time_filter: str = 'month') -> List[Dict]:
        """
        Search a subreddit for posts matching query

        Args:
            subreddit_name: Subreddit to search (e.g., 'Columbus')
            query: Search query
            limit: Max number of posts
            time_filter: 'hour', 'day', 'week', 'month', 'year', 'all'

        Returns:
            List of post dictionaries
        """
        cache_key = {
            'method': 'search_subreddit',
            'subreddit': subreddit_name,
            'query': query,
            'limit': limit,
            'time_filter': time_filter
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for subreddit search: {query}")
                return cached

        try:
            logger.info(f"Searching r/{subreddit_name} for: {query}")

            subreddit = self.reddit.subreddit(subreddit_name)
            posts = []

            for submission in subreddit.search(query, limit=limit, time_filter=time_filter):
                post_data = {
                    'id': submission.id,
                    'title': submission.title,
                    'selftext': submission.selftext,
                    'score': submission.score,
                    'url': submission.url,
                    'num_comments': submission.num_comments,
                    'created_utc': submission.created_utc,
                    'author': str(submission.author),
                    'subreddit': subreddit_name,
                    'questions': []
                }

                # Extract questions from title and text
                post_data['questions'].extend(self._extract_questions(post_data['title']))
                post_data['questions'].extend(self._extract_questions(post_data['selftext']))

                posts.append(post_data)

            self._track_call('search')

            # Cache results
            if self.cache:
                self.cache.set(self.source_name, cache_key, posts)

            logger.info(f"Found {len(posts)} posts in r/{subreddit_name}")
            return posts

        except Exception as e:
            logger.error(f"Error searching r/{subreddit_name} for '{query}': {e}")
            return []

    def get_hot_posts(self,
                      subreddit_name: str,
                      limit: int = 50) -> List[Dict]:
        """Get hot posts from subreddit"""
        cache_key = {
            'method': 'hot_posts',
            'subreddit': subreddit_name,
            'limit': limit,
            'date': datetime.now().strftime('%Y-%m-%d-%H')  # Cache per hour
        }

        # Check cache
        if self.cache:
            cached = self.cache.get(self.source_name, cache_key)
            if cached is not None:
                logger.debug(f"Cache hit for hot posts: r/{subreddit_name}")
                return cached

        try:
            logger.info(f"Fetching hot posts from r/{subreddit_name}")

            subreddit = self.reddit.subreddit(subreddit_name)
            posts = []

            for submission in subreddit.hot(limit=limit):
                post_data = {
                    'id': submission.id,
                    'title': submission.title,
                    'selftext': submission.selftext,
                    'score': submission.score,
                    'url': submission.url,
                    'num_comments': submission.num_comments,
                    'created_utc': submission.created_utc,
                    'author': str(submission.author),
                    'subreddit': subreddit_name,
                    'questions': []
                }

                post_data['questions'].extend(self._extract_questions(post_data['title']))
                post_data['questions'].extend(self._extract_questions(post_data['selftext']))

                posts.append(post_data)

            self._track_call('hot_posts')

            # Cache results
            if self.cache:
                self.cache.set(self.source_name, cache_key, posts)

            logger.info(f"Found {len(posts)} hot posts in r/{subreddit_name}")
            return posts

        except Exception as e:
            logger.error(f"Error fetching hot posts from r/{subreddit_name}: {e}")
            return []

    def analyze_local_subreddits(self,
                                 subreddits: List[str],
                                 location_keywords: List[str],
                                 limit_per_sub: int = 100) -> Dict:
        """
        Analyze multiple local subreddits for insights

        Args:
            subreddits: List of subreddit names (e.g., ['Columbus', 'ColumbusOH'])
            location_keywords: Keywords related to location (e.g., ['Glennross', 'Columbus', '43214'])
            limit_per_sub: Max posts per subreddit

        Returns:
            Aggregated analysis results
        """
        results = {
            'timestamp': datetime.now().isoformat(),
            'subreddits_analyzed': subreddits,
            'location_keywords': location_keywords,
            'total_posts': 0,
            'total_questions': 0,
            'posts_by_subreddit': {},
            'all_questions': [],
            'top_topics': [],
            'common_keywords': {}
        }

        for subreddit in subreddits:
            logger.info(f"Analyzing r/{subreddit}...")

            # Get hot posts
            hot_posts = self.get_hot_posts(subreddit, limit=limit_per_sub // 2)

            # Search for location-specific posts
            location_posts = []
            for keyword in location_keywords:
                posts = self.search_subreddit(subreddit, keyword, limit=limit_per_sub // len(location_keywords))
                location_posts.extend(posts)

            # Combine and deduplicate
            all_posts = {p['id']: p for p in hot_posts + location_posts}.values()
            all_posts = list(all_posts)

            results['posts_by_subreddit'][subreddit] = {
                'post_count': len(all_posts),
                'posts': all_posts,
                'questions': []
            }

            # Extract all questions
            for post in all_posts:
                if post['questions']:
                    results['posts_by_subreddit'][subreddit]['questions'].extend(post['questions'])
                    results['all_questions'].extend(post['questions'])

            results['total_posts'] += len(all_posts)
            results['total_questions'] += len(results['posts_by_subreddit'][subreddit]['questions'])

        # Analyze common keywords across all posts
        all_text = ' '.join([
            p['title'] + ' ' + p['selftext']
            for posts in results['posts_by_subreddit'].values()
            for p in posts['posts']
        ])

        # Simple keyword frequency (you can enhance with NLP)
        words = re.findall(r'\b\w{4,}\b', all_text.lower())
        word_freq = {}
        for word in words:
            word_freq[word] = word_freq.get(word, 0) + 1

        # Get top keywords (excluding common stop words)
        stop_words = {'that', 'this', 'with', 'from', 'have', 'been', 'they', 'were', 'there', 'their', 'what', 'when', 'where', 'which', 'about', 'would', 'could', 'should'}
        results['common_keywords'] = {
            k: v for k, v in sorted(word_freq.items(), key=lambda x: x[1], reverse=True)[:50]
            if k not in stop_words
        }

        logger.info(f"Reddit analysis complete: {results['total_posts']} posts, {results['total_questions']} questions")

        return results

    def extract_pain_points(self, posts: List[Dict]) -> List[str]:
        """Extract potential pain points from posts"""
        pain_indicators = [
            'problem', 'issue', 'broken', 'need help', 'frustrated', 'annoying',
            'difficult', 'hard to', 'struggle', 'cant find', "can't find",
            'looking for', 'where can i', 'how do i', 'anyone know'
        ]

        pain_points = []

        for post in posts:
            text = (post['title'] + ' ' + post['selftext']).lower()

            for indicator in pain_indicators:
                if indicator in text:
                    # Extract sentence containing the indicator
                    sentences = re.split(r'[.!?]+', post['title'] + '. ' + post['selftext'])
                    for sent in sentences:
                        if indicator in sent.lower():
                            pain_points.append({
                                'text': sent.strip(),
                                'source': f"r/{post['subreddit']}",
                                'score': post['score'],
                                'post_id': post['id']
                            })
                            break

        # Sort by score (upvotes)
        pain_points.sort(key=lambda x: x['score'], reverse=True)

        return pain_points

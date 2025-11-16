#!/usr/bin/env python3
"""
Local Search Intelligence Agent
Main orchestrator for hyperlocal market research

FREE TIER - No API costs required
"""

import logging
import sys
from datetime import datetime
from typing import Dict, List, Optional
import uuid

# Import utilities
from utils.config_loader import get_config
from utils.cache_manager import CacheManager
from utils.geocoder import FreeGeocoder
from utils.cost_tracker import CostTracker
from utils.aggregator import DataAggregator
from utils.analyzer import InsightAnalyzer

# Import data sources
from sources.free.google_trends import GoogleTrendsSource
from sources.free.reddit_scraper import RedditSource
from sources.free.autocomplete import GoogleAutocompleteSource
from sources.free.google_maps_places import GoogleMapsPlacesSource

# Import report generator
from reports.generator import ReportGenerator


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/agent.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class LocalSearchIntelligenceAgent:
    """
    Main orchestrator for local search intelligence gathering

    Coordinates multiple free data sources to gather hyperlocal search insights
    """

    def __init__(self, config_path: str = "config.yaml"):
        """Initialize the agent"""
        logger.info("="*60)
        logger.info("LOCAL SEARCH INTELLIGENCE AGENT - Starting")
        logger.info("="*60)

        # Load configuration
        self.config = get_config(config_path)
        self.config.create_directories()

        # Initialize utilities
        self.session_id = str(uuid.uuid4())
        self.cache = CacheManager(
            db_path=self.config.get('cache.database'),
            ttl_hours=self.config.get('cache.ttl_hours', 24)
        ) if self.config.get('cache.enabled') else None

        self.cost_tracker = CostTracker()
        self.geocoder = FreeGeocoder()
        self.aggregator = DataAggregator()
        self.analyzer = InsightAnalyzer()
        self.report_gen = ReportGenerator(
            output_dir=self.config.get('output.report_dir'),
            export_dir=self.config.get('output.export_dir')
        )

        # Initialize data sources (only enabled ones)
        self.sources = {}
        self._init_sources()

        logger.info(f"Session ID: {self.session_id}")
        logger.info(f"Tier: {self.config.get_tier()}")
        logger.info(f"Enabled sources: {', '.join(self.sources.keys())}")

    def _init_sources(self):
        """Initialize enabled data sources"""
        # Google Trends (FREE)
        if self.config.is_source_enabled('google_trends'):
            self.sources['google_trends'] = GoogleTrendsSource(
                cache_manager=self.cache,
                cost_tracker=self.cost_tracker,
                session_id=self.session_id
            )
            logger.info("✓ Google Trends initialized (FREE)")

        # Reddit (FREE)
        if self.config.is_source_enabled('reddit'):
            # Get Reddit credentials from config if available
            reddit_id = self.config.get('sources.reddit.client_id', '')
            reddit_secret = self.config.get('sources.reddit.client_secret', '')

            self.sources['reddit'] = RedditSource(
                client_id=reddit_id if reddit_id else None,
                client_secret=reddit_secret if reddit_secret else None,
                cache_manager=self.cache,
                cost_tracker=self.cost_tracker,
                session_id=self.session_id
            )
            logger.info("✓ Reddit initialized (FREE)")

        # Google Autocomplete (FREE)
        if self.config.is_source_enabled('google_autocomplete'):
            self.sources['autocomplete'] = GoogleAutocompleteSource(
                cache_manager=self.cache,
                cost_tracker=self.cost_tracker,
                session_id=self.session_id
            )
            logger.info("✓ Google Autocomplete initialized (FREE)")

        # Google Maps Places (FREE tier available)
        if self.config.is_source_enabled('google_maps_places'):
            maps_key = self.config.get('sources.google_maps_places.api_key', '')
            if maps_key:
                self.sources['google_maps'] = GoogleMapsPlacesSource(
                    api_key=maps_key,
                    cache_manager=self.cache,
                    cost_tracker=self.cost_tracker,
                    session_id=self.session_id
                )
                logger.info("✓ Google Maps Places initialized (FREE tier)")
            else:
                logger.warning("⚠ Google Maps API key not configured - skipping")

    def analyze_location(self,
                        neighborhood: Optional[str] = None,
                        city: Optional[str] = None,
                        state: Optional[str] = None,
                        zip_code: Optional[str] = None,
                        seed_keywords: Optional[List[str]] = None) -> Dict:
        """
        Analyze a specific location for search intelligence

        Args:
            neighborhood: Neighborhood name (e.g., 'Glennross')
            city: City name (e.g., 'Columbus')
            state: State (e.g., 'Ohio' or 'OH')
            zip_code: ZIP code (e.g., '43214')
            seed_keywords: List of seed keywords to research

        Returns:
            Dict with complete analysis results
        """
        # Use config defaults if not provided
        if not any([neighborhood, city, state, zip_code]):
            location = self.config.get_location()
            neighborhood = location.get('neighborhood')
            city = location.get('city')
            state = location.get('state')
            zip_code = location.get('zip_code')

        if not seed_keywords:
            # Default seed keywords for local business research
            seed_keywords = [
                'restaurant', 'pizza', 'coffee', 'gym', 'dentist',
                'plumber', 'electrician', 'real estate', 'school', 'park'
            ]

        logger.info(f"\nAnalyzing location: {neighborhood}, {city}, {state} {zip_code}")
        logger.info(f"Seed keywords: {', '.join(seed_keywords)}")

        # Start cost tracking
        self.cost_tracker.start_session(
            session_id=self.session_id,
            location={'neighborhood': neighborhood, 'city': city, 'state': state, 'zip': zip_code},
            tier=self.config.get_tier()
        )

        # Geocode location
        logger.info("\n[1/5] Geocoding location...")
        location_data = self.geocoder.geocode_location(
            neighborhood=neighborhood,
            city=city,
            state=state,
            zip_code=zip_code
        )

        if location_data:
            logger.info(f"✓ Location: {location_data['display_name']}")
            coords = (location_data['lat'], location_data['lon'])
        else:
            logger.warning("⚠ Could not geocode location - some features may be limited")
            coords = None

        # Gather data from all sources
        location_str = f"{city}, {state}"

        # Google Trends
        if 'google_trends' in self.sources:
            logger.info("\n[2/5] Gathering Google Trends data...")
            trends_data = self.sources['google_trends'].analyze_local_trends(
                seed_keywords=seed_keywords,
                city=city,
                state=state[:2] if len(state) > 2 else state,  # Convert to 2-letter code
                timeframe='today 3-m'
            )
            self.aggregator.add_google_trends_data(trends_data)
            logger.info(f"✓ Google Trends complete")

        # Reddit
        if 'reddit' in self.sources:
            logger.info("\n[3/5] Analyzing Reddit discussions...")
            subreddits = self.config.get('sources.reddit.subreddits', ['Columbus'])
            location_keywords = [neighborhood, city, zip_code] if neighborhood else [city, zip_code]
            location_keywords = [k for k in location_keywords if k]  # Remove None values

            reddit_data = self.sources['reddit'].analyze_local_subreddits(
                subreddits=subreddits,
                location_keywords=location_keywords,
                limit_per_sub=self.config.get('sources.reddit.max_posts', 100)
            )
            self.aggregator.add_reddit_data(reddit_data)
            logger.info(f"✓ Reddit analysis complete - {reddit_data['total_posts']} posts analyzed")

        # Autocomplete
        if 'autocomplete' in self.sources:
            logger.info("\n[4/5] Generating keyword variations...")
            max_variations = self.config.get('sources.google_autocomplete.max_variations', 1000)
            autocomplete_data = self.sources['autocomplete'].bulk_generate(
                seed_keywords=seed_keywords[:5],  # Limit to 5 seeds to avoid too many requests
                location=location_str,
                variations_per_keyword=max_variations // 5
            )
            self.aggregator.add_autocomplete_data(autocomplete_data)
            logger.info(f"✓ Generated {autocomplete_data['total_variations']} keyword variations")

        # Google Maps
        if 'google_maps' in self.sources and coords:
            logger.info("\n[5/5] Analyzing local business landscape...")
            maps_data = self.sources['google_maps'].analyze_local_categories(
                location=coords,
                radius=5000  # 5km radius
            )
            self.aggregator.add_google_maps_data(maps_data)
            logger.info(f"✓ Google Maps analysis complete")

        # Generate insights
        logger.info("\n[*] Generating insights...")
        summary = self.aggregator.generate_summary()
        content_ideas = self.analyzer.generate_content_ideas(summary, count=20)
        recommendations = self.analyzer.generate_recommendations(summary)

        # End cost tracking
        total_cost = self.cost_tracker.end_session(self.session_id)

        logger.info("\n" + "="*60)
        logger.info("ANALYSIS COMPLETE")
        logger.info("="*60)
        logger.info(f"Keywords found: {summary['total_keywords']}")
        logger.info(f"Questions identified: {summary['total_questions']}")
        logger.info(f"Rising trends: {summary['total_trends']}")
        logger.info(f"Opportunities: {summary['total_opportunities']}")
        logger.info(f"Total cost: ${total_cost:.2f} (FREE TIER)")
        logger.info("="*60)

        return {
            'summary': summary,
            'content_ideas': content_ideas,
            'recommendations': recommendations,
            'location_data': location_data,
            'session_id': self.session_id,
            'total_cost': total_cost
        }

    def generate_reports(self, analysis_results: Dict):
        """
        Generate reports from analysis results

        Args:
            analysis_results: Results from analyze_location()
        """
        logger.info("\nGenerating reports...")

        summary = analysis_results['summary']
        content_ideas = analysis_results['content_ideas']
        recommendations = analysis_results['recommendations']

        # HTML Report
        html_path = self.report_gen.generate_html_report(summary, content_ideas, recommendations)
        logger.info(f"✓ HTML report: {html_path}")

        # CSV Export
        csv_path = self.report_gen.export_to_csv(summary)
        logger.info(f"✓ CSV export: {csv_path}")

        # JSON Export
        json_path = self.report_gen.export_to_json(summary, content_ideas, recommendations)
        logger.info(f"✓ JSON export: {json_path}")

        # Print summary
        self.cost_tracker.print_summary(self.session_id)

        return {
            'html': html_path,
            'csv': csv_path,
            'json': json_path
        }


def main():
    """Main entry point"""
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║                                                            ║
    ║      LOCAL SEARCH INTELLIGENCE AGENT v1.0                  ║
    ║      Hyperlocal Market Research (FREE Tier)                ║
    ║                                                            ║
    ╚════════════════════════════════════════════════════════════╝
    """)

    try:
        # Initialize agent
        agent = LocalSearchIntelligenceAgent()

        # Run analysis with default location from config
        # Or specify custom location:
        # results = agent.analyze_location(
        #     neighborhood="Glennross",
        #     city="Columbus",
        #     state="Ohio",
        #     zip_code="43214",
        #     seed_keywords=['restaurant', 'coffee', 'gym']
        # )

        results = agent.analyze_location()

        # Generate reports
        reports = agent.generate_reports(results)

        print("\n✅ SUCCESS! Reports generated:")
        print(f"   📄 HTML Report: {reports['html']}")
        print(f"   📊 CSV Export: {reports['csv']}")
        print(f"   📋 JSON Export: {reports['json']}")
        print("\n💡 Open the HTML report in your browser to view results!")

    except KeyboardInterrupt:
        logger.info("\n\nAnalysis interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

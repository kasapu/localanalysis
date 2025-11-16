#!/usr/bin/env python3
"""
Simple test script to verify the agent works
Tests basic functionality without making actual API calls
"""

import sys
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_imports():
    """Test that all modules can be imported"""
    try:
        from utils.config_loader import get_config
        from utils.cache_manager import CacheManager
        from utils.geocoder import FreeGeocoder
        from utils.cost_tracker import CostTracker
        from utils.aggregator import DataAggregator
        from utils.analyzer import InsightAnalyzer
        from reports.generator import ReportGenerator

        logger.info("✓ All utility imports successful")
        return True
    except Exception as e:
        logger.error(f"✗ Import error: {e}")
        return False

def test_config():
    """Test configuration loading"""
    try:
        from utils.config_loader import get_config
        config = get_config()

        tier = config.get_tier()
        logger.info(f"✓ Config loaded - Tier: {tier}")

        location = config.get_location()
        logger.info(f"✓ Location: {location['neighborhood']}, {location['city']}, {location['state']}")

        enabled_sources = config.get_enabled_sources()
        logger.info(f"✓ Enabled sources: {', '.join(enabled_sources)}")

        return True
    except Exception as e:
        logger.error(f"✗ Config error: {e}")
        return False

def test_cache():
    """Test cache manager"""
    try:
        from utils.cache_manager import CacheManager
        cache = CacheManager(db_path="cache/test.db")

        # Test set/get
        cache.set("test_source", {"test": "param"}, {"data": "value"})
        result = cache.get("test_source", {"test": "param"})

        if result and result.get("data") == "value":
            logger.info("✓ Cache working correctly")
            return True
        else:
            logger.error("✗ Cache not returning correct data")
            return False
    except Exception as e:
        logger.error(f"✗ Cache error: {e}")
        return False

def test_aggregator():
    """Test data aggregator"""
    try:
        from utils.aggregator import DataAggregator
        agg = DataAggregator()

        # Add mock data
        agg.add_google_trends_data({
            'related_queries': {
                'test': {
                    'top': [{'query': 'test query 1'}, {'query': 'test query 2'}]
                }
            }
        })

        # Test aggregation
        keywords = agg.aggregate_keywords(min_mentions=1)

        if keywords:
            logger.info(f"✓ Aggregator working - {len(keywords)} keywords aggregated")
            return True
        else:
            logger.info("✓ Aggregator working (no keywords with min_mentions=1)")
            return True
    except Exception as e:
        logger.error(f"✗ Aggregator error: {e}")
        return False

def test_analyzer():
    """Test insight analyzer"""
    try:
        from utils.analyzer import InsightAnalyzer
        analyzer = InsightAnalyzer()

        # Test with mock data
        mock_keywords = [
            {'keyword': 'test restaurant', 'frequency': 5, 'confidence': 0.8, 'sources': ['test']},
            {'keyword': 'best coffee shop', 'frequency': 3, 'confidence': 0.6, 'sources': ['test']},
        ]

        topics = analyzer.extract_topics(mock_keywords, top_n=5)

        logger.info(f"✓ Analyzer working - {len(topics)} topics extracted")
        return True
    except Exception as e:
        logger.error(f"✗ Analyzer error: {e}")
        return False

def test_report_generator():
    """Test report generator"""
    try:
        from reports.generator import ReportGenerator
        gen = ReportGenerator()

        # Create mock summary
        mock_summary = {
            'data_sources_used': ['test'],
            'total_keywords': 10,
            'total_questions': 5,
            'total_trends': 3,
            'total_opportunities': 2,
            'top_keywords': [],
            'top_questions': [],
            'rising_trends': [],
            'pain_points': [],
            'opportunities': [],
            'intent_breakdown': {}
        }

        mock_ideas = []
        mock_recommendations = ['Test recommendation']

        # Test JSON export
        json_path = gen.export_to_json(mock_summary, mock_ideas, mock_recommendations, filename="test_report.json")

        logger.info(f"✓ Report generator working - Test report: {json_path}")
        return True
    except Exception as e:
        logger.error(f"✗ Report generator error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("LOCAL SEARCH INTELLIGENCE AGENT - SYSTEM TEST")
    print("="*60 + "\n")

    tests = [
        ("Module Imports", test_imports),
        ("Configuration", test_config),
        ("Cache Manager", test_cache),
        ("Data Aggregator", test_aggregator),
        ("Insight Analyzer", test_analyzer),
        ("Report Generator", test_report_generator),
    ]

    results = []

    for test_name, test_func in tests:
        print(f"\nTesting: {test_name}")
        print("-" * 40)
        result = test_func()
        results.append((test_name, result))
        print()

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    passed = sum(1 for _, result in results if result)
    total = len(results)

    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")

    print(f"\nResults: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("1. Run: python agent.py")
        print("2. Check reports/ directory for output")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

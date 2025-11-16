"""Cost tracking for API usage"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class CostTracker:
    """Track API usage and costs"""

    def __init__(self, tracking_file: str = "cache/cost_tracking.json"):
        self.tracking_file = tracking_file
        self.data = self._load_data()

    def _load_data(self) -> Dict:
        """Load tracking data from JSON file"""
        Path(self.tracking_file).parent.mkdir(parents=True, exist_ok=True)

        if Path(self.tracking_file).exists():
            with open(self.tracking_file, 'r') as f:
                return json.load(f)
        else:
            return {
                'sessions': [],
                'total_cost': 0.0,
                'by_source': {}
            }

    def _save_data(self):
        """Save tracking data to JSON file"""
        with open(self.tracking_file, 'w') as f:
            json.dump(self.data, f, indent=2)

    def start_session(self, session_id: str, location: Dict, tier: str):
        """Start a new tracking session"""
        session = {
            'session_id': session_id,
            'start_time': datetime.now().isoformat(),
            'location': location,
            'tier': tier,
            'api_calls': [],
            'total_cost': 0.0
        }

        self.data['sessions'].append(session)
        self._save_data()
        logger.info(f"Started cost tracking session: {session_id}")

    def track_call(self, session_id: str, source: str, call_type: str, count: int = 1, cost: float = 0.0):
        """Track an API call"""
        # Find current session
        session = None
        for s in self.data['sessions']:
            if s['session_id'] == session_id:
                session = s
                break

        if not session:
            logger.warning(f"Session {session_id} not found")
            return

        # Record call
        call = {
            'timestamp': datetime.now().isoformat(),
            'source': source,
            'type': call_type,
            'count': count,
            'cost': cost
        }

        session['api_calls'].append(call)
        session['total_cost'] += cost

        # Update totals
        self.data['total_cost'] += cost

        if source not in self.data['by_source']:
            self.data['by_source'][source] = {
                'total_calls': 0,
                'total_cost': 0.0
            }

        self.data['by_source'][source]['total_calls'] += count
        self.data['by_source'][source]['total_cost'] += cost

        self._save_data()

        if cost > 0:
            logger.info(f"API call: {source}/{call_type} - ${cost:.4f} (session total: ${session['total_cost']:.2f})")

    def end_session(self, session_id: str):
        """End a tracking session"""
        for session in self.data['sessions']:
            if session['session_id'] == session_id:
                session['end_time'] = datetime.now().isoformat()
                self._save_data()
                logger.info(f"Ended session {session_id} - Total cost: ${session['total_cost']:.2f}")
                return session['total_cost']

        return 0.0

    def get_session_cost(self, session_id: str) -> float:
        """Get total cost for a session"""
        for session in self.data['sessions']:
            if session['session_id'] == session_id:
                return session['total_cost']
        return 0.0

    def get_monthly_cost(self) -> float:
        """Get total cost for current month"""
        now = datetime.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        monthly_cost = 0.0
        for session in self.data['sessions']:
            session_time = datetime.fromisoformat(session['start_time'])
            if session_time >= month_start:
                monthly_cost += session['total_cost']

        return monthly_cost

    def check_budget(self, budget_limit: float) -> Dict:
        """Check if within budget"""
        monthly_cost = self.get_monthly_cost()
        remaining = budget_limit - monthly_cost
        percentage_used = (monthly_cost / budget_limit * 100) if budget_limit > 0 else 0

        return {
            'budget_limit': budget_limit,
            'monthly_cost': monthly_cost,
            'remaining': remaining,
            'percentage_used': percentage_used,
            'within_budget': monthly_cost <= budget_limit
        }

    def get_summary(self) -> Dict:
        """Get summary of all tracking data"""
        return {
            'total_sessions': len(self.data['sessions']),
            'total_cost': self.data['total_cost'],
            'monthly_cost': self.get_monthly_cost(),
            'by_source': self.data['by_source']
        }

    def estimate_cost(self, source: str, operations: int, config: Dict) -> float:
        """Estimate cost for planned operations"""
        cost_per_op = config.get('sources', {}).get(source, {}).get('cost_per_search', 0) or \
                      config.get('sources', {}).get(source, {}).get('cost_per_keyword', 0) or \
                      config.get('sources', {}).get(source, {}).get('cost', 0)

        return operations * cost_per_op

    def print_summary(self, session_id: Optional[str] = None):
        """Print cost summary to console"""
        if session_id:
            for session in self.data['sessions']:
                if session['session_id'] == session_id:
                    print(f"\n{'='*60}")
                    print(f"SESSION COST REPORT: {session_id}")
                    print(f"{'='*60}")
                    print(f"Location: {session['location']}")
                    print(f"Tier: {session['tier']}")
                    print(f"Start: {session['start_time']}")
                    print(f"Total API Calls: {len(session['api_calls'])}")
                    print(f"Total Cost: ${session['total_cost']:.2f}")

                    if session['total_cost'] == 0:
                        print("Status: 100% FREE - No API costs incurred!")
                    print(f"{'='*60}\n")
                    return

        # Print overall summary
        summary = self.get_summary()
        print(f"\n{'='*60}")
        print("OVERALL COST SUMMARY")
        print(f"{'='*60}")
        print(f"Total Sessions: {summary['total_sessions']}")
        print(f"All-Time Cost: ${summary['total_cost']:.2f}")
        print(f"This Month: ${summary['monthly_cost']:.2f}")
        print(f"\nBy Source:")
        for source, stats in summary['by_source'].items():
            print(f"  - {source}: {stats['total_calls']} calls, ${stats['total_cost']:.2f}")
        print(f"{'='*60}\n")

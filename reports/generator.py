"""Report generator - creates HTML, CSV, and JSON reports"""
import json
import csv
from datetime import datetime
from pathlib import Path
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates reports in multiple formats"""

    def __init__(self, output_dir: str = "reports", export_dir: str = "exports"):
        self.output_dir = Path(output_dir)
        self.export_dir = Path(export_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.export_dir.mkdir(parents=True, exist_ok=True)

    def generate_html_report(self, summary: Dict, content_ideas: List[Dict],
                            recommendations: List[str], filename: str = None) -> str:
        """
        Generate HTML report

        Args:
            summary: Aggregated summary data
            content_ideas: List of content ideas
            recommendations: List of recommendations
            filename: Optional filename (auto-generated if None)

        Returns:
            Path to generated file
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"local_search_intelligence_{timestamp}.html"

        filepath = self.output_dir / filename

        html_content = self._generate_html_content(summary, content_ideas, recommendations)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        logger.info(f"Generated HTML report: {filepath}")
        return str(filepath)

    def _generate_html_content(self, summary: Dict, content_ideas: List[Dict],
                               recommendations: List[str]) -> str:
        """Generate HTML content"""

        # Build sections
        keywords_html = self._build_keywords_table(summary.get('top_keywords', [])[:50])
        questions_html = self._build_questions_list(summary.get('top_questions', [])[:30])
        trends_html = self._build_trends_table(summary.get('rising_trends', [])[:20])
        pain_points_html = self._build_pain_points_list(summary.get('pain_points', [])[:20])
        opportunities_html = self._build_opportunities_table(summary.get('opportunities', [])[:20])
        content_ideas_html = self._build_content_ideas_table(content_ideas[:20])
        intent_html = self._build_intent_chart(summary.get('intent_breakdown', {}))

        html = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Local Search Intelligence Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            background: #f5f5f5;
            padding: 20px;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        h2 {{
            color: #34495e;
            margin-top: 30px;
            margin-bottom: 15px;
            border-left: 4px solid #3498db;
            padding-left: 15px;
        }}
        .meta {{
            background: #ecf0f1;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 30px;
        }}
        .meta-item {{
            display: inline-block;
            margin-right: 30px;
            color: #7f8c8d;
        }}
        .meta-value {{
            font-weight: bold;
            color: #2c3e50;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th {{
            background: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 600;
        }}
        td {{
            padding: 10px 12px;
            border-bottom: 1px solid #ecf0f1;
        }}
        tr:hover {{
            background: #f8f9fa;
        }}
        .badge {{
            display: inline-block;
            padding: 4px 10px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: 600;
            margin: 2px;
        }}
        .badge-high {{
            background: #e74c3c;
            color: white;
        }}
        .badge-medium {{
            background: #f39c12;
            color: white;
        }}
        .badge-low {{
            background: #95a5a6;
            color: white;
        }}
        .badge-source {{
            background: #3498db;
            color: white;
        }}
        .recommendation {{
            background: #e8f5e9;
            border-left: 4px solid #4caf50;
            padding: 12px 15px;
            margin: 10px 0;
            border-radius: 3px;
        }}
        .recommendation strong {{
            color: #2e7d32;
        }}
        ul {{
            list-style: none;
            padding: 0;
        }}
        li {{
            padding: 8px 0;
            border-bottom: 1px solid #ecf0f1;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 20px 0;
        }}
        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        .stat-number {{
            font-size: 36px;
            font-weight: bold;
            display: block;
        }}
        .stat-label {{
            font-size: 14px;
            opacity: 0.9;
            margin-top: 5px;
        }}
        .chart {{
            margin: 20px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 5px;
        }}
        .bar {{
            background: #3498db;
            color: white;
            padding: 8px;
            margin: 5px 0;
            border-radius: 3px;
            transition: all 0.3s;
        }}
        .bar:hover {{
            background: #2980b9;
        }}
        .footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #ecf0f1;
            text-align: center;
            color: #7f8c8d;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔍 Local Search Intelligence Report</h1>

        <div class="meta">
            <div class="meta-item">
                <span>Generated:</span>
                <span class="meta-value">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
            </div>
            <div class="meta-item">
                <span>Data Sources:</span>
                <span class="meta-value">{', '.join(summary.get('data_sources_used', []))}</span>
            </div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <span class="stat-number">{summary.get('total_keywords', 0)}</span>
                <span class="stat-label">Keywords Found</span>
            </div>
            <div class="stat-card">
                <span class="stat-number">{summary.get('total_questions', 0)}</span>
                <span class="stat-label">Questions Identified</span>
            </div>
            <div class="stat-card">
                <span class="stat-number">{summary.get('total_trends', 0)}</span>
                <span class="stat-label">Rising Trends</span>
            </div>
            <div class="stat-card">
                <span class="stat-number">{summary.get('total_opportunities', 0)}</span>
                <span class="stat-label">Opportunities</span>
            </div>
        </div>

        <h2>📊 Search Intent Breakdown</h2>
        {intent_html}

        <h2>🔑 Top Keywords</h2>
        {keywords_html}

        <h2>❓ Top Questions People Are Asking</h2>
        {questions_html}

        <h2>📈 Rising Trends</h2>
        {trends_html}

        <h2>💡 Pain Points & Unmet Needs</h2>
        {pain_points_html}

        <h2>🎯 Opportunities</h2>
        {opportunities_html}

        <h2>✍️ Content Ideas</h2>
        {content_ideas_html}

        <h2>💭 Recommendations</h2>
        <div>
            {''.join([f'<div class="recommendation">{rec}</div>' for rec in recommendations])}
        </div>

        <div class="footer">
            <p>Generated by Local Search Intelligence Agent (FREE Tier)</p>
            <p>For best results, run monthly to track trends</p>
        </div>
    </div>
</body>
</html>
"""
        return html

    def _build_keywords_table(self, keywords: List[Dict]) -> str:
        """Build HTML table for keywords"""
        if not keywords:
            return "<p>No keywords found.</p>"

        rows = []
        for kw in keywords:
            sources = ', '.join([f'<span class="badge badge-source">{s}</span>' for s in kw.get('sources', [])[:3]])
            rows.append(f"""
                <tr>
                    <td>{kw['keyword']}</td>
                    <td>{kw.get('frequency', 0)}</td>
                    <td>{kw.get('confidence', 0):.2f}</td>
                    <td>{sources}</td>
                </tr>
            """)

        return f"""
            <table>
                <thead>
                    <tr>
                        <th>Keyword</th>
                        <th>Frequency</th>
                        <th>Confidence</th>
                        <th>Sources</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
        """

    def _build_questions_list(self, questions: List[Dict]) -> str:
        """Build HTML list for questions"""
        if not questions:
            return "<p>No questions found.</p>"

        items = []
        for q in questions:
            conf_class = f"badge-{q.get('confidence', 'medium')}"
            items.append(f"""
                <li>
                    <strong>{q['question']}</strong>
                    <span class="badge {conf_class}">{q.get('confidence', 'medium')}</span>
                    <span class="badge badge-source">{q.get('source', 'unknown')}</span>
                </li>
            """)

        return f"<ul>{''.join(items)}</ul>"

    def _build_trends_table(self, trends: List[Dict]) -> str:
        """Build HTML table for trends"""
        if not trends:
            return "<p>No rising trends found.</p>"

        rows = []
        for trend in trends:
            rows.append(f"""
                <tr>
                    <td>{trend.get('trend', '')}</td>
                    <td>{trend.get('value', 0)}</td>
                    <td><span class="badge badge-source">{trend.get('source', '')}</span></td>
                </tr>
            """)

        return f"""
            <table>
                <thead>
                    <tr>
                        <th>Trend</th>
                        <th>Growth Value</th>
                        <th>Source</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
        """

    def _build_pain_points_list(self, pain_points: List[Dict]) -> str:
        """Build HTML list for pain points"""
        if not pain_points:
            return "<p>No pain points identified.</p>"

        items = []
        for pp in pain_points:
            items.append(f"""
                <li>
                    <strong>{pp.get('text', '')}</strong><br>
                    <small>Source: {pp.get('source', '')} | Score: {pp.get('score', 0)}</small>
                </li>
            """)

        return f"<ul>{''.join(items)}</ul>"

    def _build_opportunities_table(self, opportunities: List[Dict]) -> str:
        """Build HTML table for opportunities"""
        if not opportunities:
            return "<p>No opportunities identified.</p>"

        rows = []
        for opp in opportunities:
            opp_type = opp.get('type', 'unknown')
            score = opp.get('opportunity_score', 0)
            conf = opp.get('confidence', 'medium')

            if opp_type == 'business':
                detail = f"{opp.get('category', '')} ({opp.get('existing_businesses', 0)} existing)"
            elif opp_type == 'content':
                detail = opp.get('keyword', '') or opp.get('question', '')
            else:
                detail = str(opp)

            rows.append(f"""
                <tr>
                    <td>{opp_type.title()}</td>
                    <td>{detail}</td>
                    <td>{score:.1f}/10</td>
                    <td><span class="badge badge-{conf}">{conf}</span></td>
                </tr>
            """)

        return f"""
            <table>
                <thead>
                    <tr>
                        <th>Type</th>
                        <th>Opportunity</th>
                        <th>Score</th>
                        <th>Confidence</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
        """

    def _build_content_ideas_table(self, ideas: List[Dict]) -> str:
        """Build HTML table for content ideas"""
        if not ideas:
            return "<p>No content ideas generated.</p>"

        rows = []
        for idea in ideas:
            priority_class = f"badge-{idea.get('priority', 'medium')}"
            rows.append(f"""
                <tr>
                    <td>{idea.get('type', '').replace('_', ' ').title()}</td>
                    <td><strong>{idea.get('title', '')}</strong></td>
                    <td>{idea.get('reason', '')}</td>
                    <td><span class="badge {priority_class}">{idea.get('priority', 'medium')}</span></td>
                </tr>
            """)

        return f"""
            <table>
                <thead>
                    <tr>
                        <th>Type</th>
                        <th>Title</th>
                        <th>Reason</th>
                        <th>Priority</th>
                    </tr>
                </thead>
                <tbody>
                    {''.join(rows)}
                </tbody>
            </table>
        """

    def _build_intent_chart(self, intent_breakdown: Dict) -> str:
        """Build HTML chart for intent breakdown"""
        if not intent_breakdown:
            return "<p>No intent data available.</p>"

        total = sum(intent_breakdown.values())
        bars = []

        for intent, count in sorted(intent_breakdown.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / total * 100) if total > 0 else 0
            width = percentage
            bars.append(f"""
                <div class="bar" style="width: {width}%">
                    {intent.title()}: {count} ({percentage:.1f}%)
                </div>
            """)

        return f'<div class="chart">{"".join(bars)}</div>'

    def export_to_csv(self, summary: Dict, filename: str = None) -> str:
        """
        Export keywords to CSV

        Args:
            summary: Summary data
            filename: Optional filename

        Returns:
            Path to CSV file
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"keywords_{timestamp}.csv"

        filepath = self.export_dir / filename

        keywords = summary.get('top_keywords', [])

        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['keyword', 'frequency', 'confidence', 'sources', 'rising_score'])
            writer.writeheader()

            for kw in keywords:
                writer.writerow({
                    'keyword': kw['keyword'],
                    'frequency': kw.get('frequency', 0),
                    'confidence': kw.get('confidence', 0),
                    'sources': ', '.join(kw.get('sources', [])),
                    'rising_score': kw.get('rising_score', 0)
                })

        logger.info(f"Exported keywords to CSV: {filepath}")
        return str(filepath)

    def export_to_json(self, summary: Dict, content_ideas: List[Dict],
                      recommendations: List[str], filename: str = None) -> str:
        """
        Export full data to JSON

        Args:
            summary: Summary data
            content_ideas: Content ideas
            recommendations: Recommendations
            filename: Optional filename

        Returns:
            Path to JSON file
        """
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"full_report_{timestamp}.json"

        filepath = self.export_dir / filename

        data = {
            'metadata': {
                'generated_at': datetime.now().isoformat(),
                'data_sources': summary.get('data_sources_used', [])
            },
            'summary': summary,
            'content_ideas': content_ideas,
            'recommendations': recommendations
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        logger.info(f"Exported full report to JSON: {filepath}")
        return str(filepath)

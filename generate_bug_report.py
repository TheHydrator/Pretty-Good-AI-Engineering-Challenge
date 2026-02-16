"""
Bug Report Aggregator
Analyzes all transcripts and generates comprehensive bug report
"""

import json
import os
from collections import defaultdict
from datetime import datetime

class BugReportGenerator:
    """Aggregate and analyze bugs from multiple test calls"""
    
    def __init__(self, transcripts_dir='transcripts'):
        self.transcripts_dir = transcripts_dir
        self.all_bugs = []
        self.transcripts = []
        
    def load_transcripts(self):
        """Load all transcript files"""
        if not os.path.exists(self.transcripts_dir):
            print(f"No transcripts directory found at {self.transcripts_dir}")
            return
        
        for filename in os.listdir(self.transcripts_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.transcripts_dir, filename)
                with open(filepath, 'r') as f:
                    transcript = json.load(f)
                    self.transcripts.append(transcript)
                    self.all_bugs.extend(transcript.get('bugs_found', []))
        
        print(f"Loaded {len(self.transcripts)} transcripts")
        print(f"Found {len(self.all_bugs)} total bugs")
    
    def generate_report(self):
        """Generate comprehensive bug report"""
        
        report = {
            'summary': self._generate_summary(),
            'bugs_by_severity': self._group_by_severity(),
            'bugs_by_category': self._group_by_category(),
            'detailed_bugs': self._format_detailed_bugs(),
            'recommendations': self._generate_recommendations(),
            'test_coverage': self._analyze_coverage()
        }
        
        return report
    
    def _generate_summary(self):
        """Generate executive summary"""
        total_calls = len(self.transcripts)
        total_bugs = len(self.all_bugs)
        
        severity_counts = defaultdict(int)
        for bug in self.all_bugs:
            severity_counts[bug.get('severity', 'unknown')] += 1
        
        return {
            'total_calls': total_calls,
            'total_bugs': total_bugs,
            'average_bugs_per_call': round(total_bugs / total_calls, 2) if total_calls > 0 else 0,
            'critical_bugs': severity_counts['critical'],
            'high_bugs': severity_counts['high'],
            'medium_bugs': severity_counts['medium'],
            'low_bugs': severity_counts['low']
        }
    
    def _group_by_severity(self):
        """Group bugs by severity level"""
        grouped = defaultdict(list)
        
        for bug in self.all_bugs:
            severity = bug.get('severity', 'unknown')
            grouped[severity].append({
                'category': bug.get('category'),
                'description': bug.get('description'),
                'evidence': bug.get('evidence', '')[:100] + '...'  # Truncate
            })
        
        return dict(grouped)
    
    def _group_by_category(self):
        """Group bugs by category"""
        grouped = defaultdict(list)
        
        for bug in self.all_bugs:
            category = bug.get('category', 'unknown')
            grouped[category].append({
                'severity': bug.get('severity'),
                'description': bug.get('description')
            })
        
        # Get counts
        category_counts = {k: len(v) for k, v in grouped.items()}
        
        return {
            'counts': category_counts,
            'details': dict(grouped)
        }
    
    def _format_detailed_bugs(self):
        """Format bugs with full details"""
        detailed = []
        
        for i, bug in enumerate(self.all_bugs, 1):
            detailed.append({
                'bug_id': f"BUG-{i:03d}",
                'severity': bug.get('severity'),
                'category': bug.get('category'),
                'description': bug.get('description'),
                'evidence': bug.get('evidence'),
                'turn_number': bug.get('turn_number')
            })
        
        return detailed
    
    def _generate_recommendations(self):
        """Generate recommendations based on bug patterns"""
        recommendations = []
        
        category_counts = defaultdict(int)
        for bug in self.all_bugs:
            category_counts[bug.get('category')] += 1
        
        # Top 3 problem areas
        top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        for category, count in top_categories:
            if category == 'comprehension failures':
                recommendations.append({
                    'priority': 'high',
                    'area': 'Natural Language Understanding',
                    'issue': f'{count} comprehension failures detected',
                    'recommendation': 'Improve intent recognition and entity extraction. Consider adding more training examples for common patient phrasings.'
                })
            elif category == 'awkward phrasing':
                recommendations.append({
                    'priority': 'medium',
                    'area': 'Response Generation',
                    'issue': f'{count} awkward phrasing issues',
                    'recommendation': 'Review and refine response templates. Add more natural conversation patterns to training data.'
                })
            elif category == 'missing confirmations':
                recommendations.append({
                    'priority': 'high',
                    'area': 'Conversation Flow',
                    'issue': f'{count} missing confirmation issues',
                    'recommendation': 'Implement mandatory confirmation steps for critical details (appointments, medications, personal info).'
                })
            elif category == 'incorrect responses':
                recommendations.append({
                    'priority': 'critical',
                    'area': 'Accuracy',
                    'issue': f'{count} incorrect responses',
                    'recommendation': 'Review knowledge base and response generation logic. Implement fact-checking layer for critical information.'
                })
        
        return recommendations
    
    def _analyze_coverage(self):
        """Analyze test coverage"""
        scenarios_tested = defaultdict(int)
        
        for transcript in self.transcripts:
            scenario_type = transcript.get('scenario', {}).get('scenario_type', 'unknown')
            scenarios_tested[scenario_type] += 1
        
        return {
            'scenarios_tested': dict(scenarios_tested),
            'unique_scenarios': len(scenarios_tested),
            'total_interactions': sum(
                len(t.get('conversation', [])) for t in self.transcripts
            )
        }
    
    def save_report(self, output_file='docs/BUG_REPORT.md'):
        """Save report as markdown"""
        report = self.generate_report()
        
        md_content = self._format_as_markdown(report)
        
        os.makedirs(os.path.dirname(output_file), exist_ok=True)
        with open(output_file, 'w') as f:
            f.write(md_content)
        
        print(f"\nBug report saved to: {output_file}")
        
        # Also save JSON version
        json_file = output_file.replace('.md', '.json')
        with open(json_file, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"JSON report saved to: {json_file}")
    
    def _format_as_markdown(self, report):
        """Format report as markdown"""
        
        md = f"""# Bug Report - Pretty Good AI Voice Agent Testing

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Executive Summary

- **Total Test Calls:** {report['summary']['total_calls']}
- **Total Bugs Found:** {report['summary']['total_bugs']}
- **Average Bugs per Call:** {report['summary']['average_bugs_per_call']}

### Bugs by Severity

- **Critical:** {report['summary']['critical_bugs']}
- **High:** {report['summary']['high_bugs']}
- **Medium:** {report['summary']['medium_bugs']}
- **Low:** {report['summary']['low_bugs']}

## Test Coverage

{self._format_coverage_markdown(report['test_coverage'])}

## Top Issues by Category

{self._format_category_markdown(report['bugs_by_category'])}

## Detailed Bug List

{self._format_bugs_markdown(report['detailed_bugs'])}

## Recommendations

{self._format_recommendations_markdown(report['recommendations'])}

## Appendix: Bug Analysis by Severity

{self._format_severity_markdown(report['bugs_by_severity'])}

---

*This report was generated automatically from {report['summary']['total_calls']} test calls.*
"""
        return md
    
    def _format_coverage_markdown(self, coverage):
        """Format coverage section"""
        md = f"- **Unique Scenarios Tested:** {coverage['unique_scenarios']}\n"
        md += f"- **Total Conversation Turns:** {coverage['total_interactions']}\n\n"
        md += "### Scenarios Distribution\n\n"
        
        for scenario, count in coverage['scenarios_tested'].items():
            md += f"- {scenario}: {count} call(s)\n"
        
        return md
    
    def _format_category_markdown(self, category_data):
        """Format category section"""
        md = ""
        
        counts = category_data['counts']
        sorted_categories = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        
        for category, count in sorted_categories:
            md += f"### {category.title()} ({count} issues)\n\n"
            
            details = category_data['details'].get(category, [])[:3]  # Top 3
            for detail in details:
                md += f"- **[{detail['severity'].upper()}]** {detail['description']}\n"
            
            if len(category_data['details'].get(category, [])) > 3:
                md += f"- *(+ {len(category_data['details'][category]) - 3} more)*\n"
            
            md += "\n"
        
        return md
    
    def _format_bugs_markdown(self, bugs):
        """Format detailed bugs"""
        md = ""
        
        # Group by severity
        by_severity = defaultdict(list)
        for bug in bugs:
            by_severity[bug['severity']].append(bug)
        
        for severity in ['critical', 'high', 'medium', 'low']:
            if severity not in by_severity:
                continue
            
            severity_bugs = by_severity[severity]
            md += f"### {severity.upper()} Priority\n\n"
            
            for bug in severity_bugs:
                md += f"**{bug['bug_id']}** - {bug['category'].title()}\n\n"
                md += f"- **Description:** {bug['description']}\n"
                md += f"- **Evidence:** \"{bug.get('evidence', 'N/A')}\"\n"
                md += f"- **Turn:** {bug.get('turn_number', 'N/A')}\n\n"
        
        return md
    
    def _format_recommendations_markdown(self, recommendations):
        """Format recommendations"""
        md = ""
        
        for i, rec in enumerate(recommendations, 1):
            priority_emoji = {
                'critical': 'critical',
                'high': 'high',
                'medium': 'medium',
                'low': 'low'
            }.get(rec['priority'], '⚪')
            
            md += f"### {priority_emoji} Recommendation {i}: {rec['area']}\n\n"
            md += f"**Issue:** {rec['issue']}\n\n"
            md += f"**Recommendation:** {rec['recommendation']}\n\n"
        
        return md
    
    def _format_severity_markdown(self, severity_data):
        """Format severity appendix"""
        md = ""
        
        for severity in ['critical', 'high', 'medium', 'low']:
            if severity not in severity_data:
                continue
            
            bugs = severity_data[severity]
            md += f"### {severity.upper()} ({len(bugs)} issues)\n\n"
            
            for bug in bugs[:5]:  # Top 5 per severity
                md += f"- **{bug['category'].title()}**: {bug['description']}\n"
            
            if len(bugs) > 5:
                md += f"- *(+ {len(bugs) - 5} more)*\n"
            
            md += "\n"
        
        return md


if __name__ == "__main__":
    generator = BugReportGenerator()
    generator.load_transcripts()
    generator.save_report()
    
    print("\n" + "="*60)
    print("Bug Report Generation Complete!")
    print("="*60)

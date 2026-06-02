#!/usr/bin/env python3
"""
HTML Newsletter Builder

Renders the newsletter template with actual data using Jinja2.
Outputs responsive HTML email ready to send.
"""

import os
from pathlib import Path
from datetime import datetime, timedelta
from jinja2 import Environment, FileSystemLoader, select_autoescape
import json

class NewsletterBuilder:
    """Build HTML newsletter from template and data"""
    
    def __init__(self, template_dir='tools/templates'):
        """Initialize Jinja2 environment"""
        self.env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=select_autoescape(['html', 'xml'])
        )
        self.template = self.env.get_template('newsletter.html')
    
    def build(self, data):
        """
        Render newsletter HTML from template and data
        
        Args:
            data (dict): Newsletter data with:
                - newsletter_title (str)
                - subscriber_name (str)
                - issue_number (int)
                - issue_date (datetime)
                - articles (list of dict)
                - trending_topics (list of str)
                - infographic_url (str, optional)
                - tracking_url (str, optional)
                - unsubscribe_url (str)
                - preferences_url (str)
        
        Returns:
            str: Rendered HTML
        """
        # Ensure all required fields
        default_data = {
            'newsletter_title': 'Tech Trends in Accounting',
            'subscriber_name': 'Subscriber',
            'issue_number': 1,
            'issue_date': datetime.now(),
            'articles': [],
            'trending_topics': ['Cloud Accounting', 'AI in Finance', 'Compliance Tech'],
            'article_count': len(data.get('articles', [])),
            'trending_count': len(data.get('trending_topics', [])),
            'total_articles_analyzed': 100,
            'year': datetime.now().year,
            'tracking_url': '',
            'unsubscribe_url': '#',
            'preferences_url': '#',
            'archive_url': '#',
            'signup_url': '#',
            'contact_url': '#',
            'twitter_url': '',
            'linkedin_url': '',
            'website_url': '',
        }
        
        # Merge with provided data
        context = {**default_data, **data}

        # Normalize date fields for template rendering
        if isinstance(context.get('issue_date'), str):
            try:
                context['issue_date'] = datetime.fromisoformat(context['issue_date'])
            except ValueError:
                context['issue_date'] = datetime.now()

        if context.get('articles'):
            for article in context['articles']:
                if isinstance(article.get('published_date'), str):
                    try:
                        article['published_date'] = datetime.fromisoformat(article['published_date'])
                    except ValueError:
                        article['published_date'] = datetime.now()

        return self.template.render(context)
    
    def build_from_json(self, json_file):
        """Build from JSON file"""
        with open(json_file, 'r') as f:
            data = json.load(f)
        
        # Convert date strings to datetime objects
        if isinstance(data.get('issue_date'), str):
            data['issue_date'] = datetime.fromisoformat(data['issue_date'])
        
        if data.get('articles'):
            for article in data['articles']:
                if isinstance(article.get('published_date'), str):
                    article['published_date'] = datetime.fromisoformat(article['published_date'])
        
        return self.build(data)

def example_newsletter_data():
    """Create example data for testing"""
    return {
        'newsletter_title': 'Tech Trends in Accounting',
        'subscriber_name': 'John Doe',
        'issue_number': 42,
        'issue_date': datetime.now(),
        'articles': [
            {
                'title': 'AI-Powered Audit Tools Set to Transform Financial Reviews',
                'category': 'AI in Finance',
                'source': 'TechCrunch',
                'published_date': datetime.now() - timedelta(days=1),
                'summary': 'Leading accounting firms are adopting machine learning to automate audit processes. New tools can now analyze 100,000+ transactions in minutes, reducing human error and costs.',
                'url': 'https://techcrunch.com/example1',
            },
            {
                'title': 'Cloud Accounting Adoption Reaches 72% Among Mid-Size Firms',
                'category': 'Cloud Accounting',
                'source': 'Accounting Today',
                'published_date': datetime.now() - timedelta(days=2),
                'summary': 'A new survey shows cloud-based accounting solutions have become the norm rather than the exception. Security and real-time collaboration are the top drivers.',
                'url': 'https://accountingtoday.com/example2',
            },
            {
                'title': 'Blockchain Integration Gains Momentum in Compliance Tech',
                'category': 'Compliance',
                'source': 'FinanceFeeds',
                'published_date': datetime.now() - timedelta(days=2),
                'summary': 'Emerging blockchain solutions are simplifying compliance reporting. Firms report 40% reduction in audit preparation time with distributed ledger technology.',
                'url': 'https://financefeeds.com/example3',
            },
            {
                'title': 'New GAAP Updates: What Accountants Need to Know',
                'category': 'Compliance',
                'source': 'Journal of Accountancy',
                'published_date': datetime.now() - timedelta(days=3),
                'summary': 'The FASB releases quarterly updates affecting revenue recognition and lease accounting. Here\'s what the latest changes mean for your practice.',
                'url': 'https://journalofaccountancy.com/example4',
            },
            {
                'title': 'Robotic Process Automation Cuts Tax Filing Time by 60%',
                'category': 'Automation',
                'source': 'Accounting Hub',
                'published_date': datetime.now() - timedelta(days=3),
                'summary': 'Accounting firms implementing RPA report dramatic improvements in efficiency. Tax filing season could look very different this year.',
                'url': 'https://accountinghub.com/example5',
            },
        ],
        'trending_topics': [
            'AI-Powered Audit Automation',
            'Cloud Migration Strategy',
            'Blockchain Compliance Solutions'
        ],
        'trending_count': 3,
        'article_count': 5,
        'total_articles_analyzed': 247,
        'infographic_url': 'https://via.placeholder.com/500x300?text=30-Day+Trends',
        'unsubscribe_url': 'https://example.com/unsubscribe?email=john@example.com',
        'preferences_url': 'https://example.com/preferences?email=john@example.com',
        'archive_url': 'https://example.com/archive',
        'signup_url': 'https://example.com/subscribe',
        'contact_url': 'https://example.com/contact',
        'twitter_url': 'https://twitter.com/accountingtech',
        'linkedin_url': 'https://linkedin.com/company/accounting-tech',
        'website_url': 'https://example.com',
        'year': 2026,
    }

if __name__ == "__main__":
    # Example usage
    builder = NewsletterBuilder()
    
    # Generate example data
    data = example_newsletter_data()
    
    # Build HTML
    html = builder.build(data)
    
    # Save to file
    output_file = '.tmp/newsletter.html'
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w') as f:
        f.write(html)
    
    print(f"✅ Newsletter generated: {output_file}")
    print(f"📧 {len(data['articles'])} articles included")
    print(f"👤 Recipient: {data['subscriber_name']}")
    print(f"📅 Issue: #{data['issue_number']}")

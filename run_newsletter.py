#!/usr/bin/env python3
"""
Main newsletter runner - orchestrates the lightweight demo workflow.
Run via: python3 run_newsletter.py
"""

import json
import logging
import os
import sys
import webbrowser
from datetime import datetime, timedelta
from pathlib import Path

# Add tools to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'tools'))

from scraper_accounting_tech import AccountingTechScraper
from html_builder import NewsletterBuilder
from email_sender import send_newsletter

# Setup logging
log_dir = '.tmp'
os.makedirs(log_dir, exist_ok=True)

log_file = os.path.join(log_dir, f'newsletter_{datetime.now().strftime("%Y%m%d")}.log')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def parse_datetime(value):
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            return value.replace(tzinfo=None)
        return value
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value)
            if parsed.tzinfo is not None:
                return parsed.replace(tzinfo=None)
            return parsed
        except ValueError:
            pass
    return datetime.now()


def curate_articles(articles, max_articles=6, max_age_hours=72):
    cutoff = datetime.now() - timedelta(hours=max_age_hours)
    curated = []

    for article in articles:
        published_date = parse_datetime(article.get('published_date'))
        if published_date >= cutoff:
            curated.append({**article, 'published_date': published_date})

    if not curated and articles:
        logger.warning('No articles matched the recent cut-off. Using most recent articles instead.')
        for article in articles[:max_articles]:
            curated.append({**article, 'published_date': parse_datetime(article.get('published_date'))})

    curated.sort(key=lambda x: x['published_date'], reverse=True)
    return curated[:max_articles]


def extract_trending_topics(articles, max_topics=5):
    counts = {}
    for article in articles:
        category = article.get('category') or 'Accounting Tech'
        counts[category] = counts.get(category, 0) + 1

    sorted_categories = sorted(counts.items(), key=lambda item: item[1], reverse=True)
    topics = [category for category, _ in sorted_categories][:max_topics]

    if not topics:
        topics = ['Cloud Accounting', 'AI in Finance', 'Compliance Tech']

    return topics


def run_workflow():
    """Execute the newsletter workflow."""
    start_time = datetime.now()
    results = {
        'timestamp': start_time.isoformat(),
        'steps': {},
        'success': False,
    }

    try:
        logger.info('=' * 70)
        logger.info('🚀 Starting Daily Newsletter Automation')
        logger.info(f'📅 Run Date: {start_time.strftime("%Y-%m-%d %H:%M:%S")}')
        logger.info('=' * 70)

        # Step 1: Collect articles
        try:
            logger.info('\n[STEP 1/6] 🔍 Collecting articles from sources...')
            scraper = AccountingTechScraper()
            articles = scraper.scrape_all()
            results['steps']['collection'] = {'articles_collected': len(articles)}
        except Exception as exc:
            logger.error(f'  ❌ Collection failed: {exc}')
            results['steps']['collection'] = {'error': str(exc)}
            raise

        # Step 2: Curate and rank
        try:
            logger.info('\n[STEP 2/6] 📊 Curating and ranking articles...')
            curated = curate_articles(articles)
            results['steps']['processing'] = {'curated_count': len(curated)}
            logger.info(f'  ✅ Curated {len(curated)} articles')
        except Exception as exc:
            logger.error(f'  ❌ Processing failed: {exc}')
            results['steps']['processing'] = {'error': str(exc)}
            raise

        # Step 3: Generate trends
        try:
            logger.info('\n[STEP 3/6] 📈 Generating trend topics...')
            trending_topics = extract_trending_topics(curated)
            results['steps']['trends'] = {'trending_topics': trending_topics}
            logger.info(f'  ✅ Trending topics: {trending_topics}')
        except Exception as exc:
            logger.error(f'  ❌ Trend analysis failed: {exc}')
            results['steps']['trends'] = {'error': str(exc)}
            raise

        # Step 4: Build HTML
        try:
            logger.info('\n[STEP 4/6] 🎨 Building HTML newsletter...')
            builder = NewsletterBuilder()
            issue_number = int(datetime.now().strftime('%Y%m%d'))
            newsletter_data = {
                'newsletter_title': 'VJ',
                'subscriber_name': 'Subscriber',
                'issue_number': issue_number,
                'issue_date': datetime.now(),
                'articles': curated,
                'trending_topics': trending_topics,
                'article_count': len(curated),
                'trending_count': len(trending_topics),
                'total_articles_analyzed': len(articles),
                'infographic_url': '',
                'tracking_url': '',
                'unsubscribe_url': '#',
                'preferences_url': '#',
                'archive_url': '#',
                'signup_url': '#',
                'contact_url': '#',
                'twitter_url': '',
                'linkedin_url': '',
                'website_url': '',
                'year': datetime.now().year,
            }
            html_content = builder.build(newsletter_data)
            output_file = os.path.join(log_dir, 'newsletter.html')
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            logger.info(f'  ✅ Built newsletter HTML: {output_file}')
            results['steps']['html_build'] = {'output_file': output_file}
        except Exception as exc:
            logger.error(f'  ❌ HTML build failed: {exc}')
            results['steps']['html_build'] = {'error': str(exc)}
            raise

        # Step 5: Send Email or Preview Locally
        send_results = {'sent': 0, 'failed': 0}
        preview_path = Path(os.path.join(log_dir, 'newsletter.html')).resolve()
        try:
            logger.info('\n[STEP 5/6] 📧 Sending to subscribers...')
            send_results = send_newsletter(
                html_content,
                subject=f'Tech Trends in Accounting — {datetime.now().strftime("%b %d, %Y")}',
                sender_name='Tech Trends in Accounting',
            )
            results['steps']['sending'] = send_results
            logger.info(f'  ✅ Sent {send_results["sent"]} emails')
            if send_results['failed']:
                logger.warning(f'  ⚠️ {send_results["failed"]} emails failed to send')
        except RuntimeError as exc:
            logger.warning(f'  ⚠️ Sending skipped: {exc}')
            results['steps']['sending'] = {'skipped': str(exc)}
            logger.info(f'  🌐 Opening preview in browser: {preview_path}')
            webbrowser.open(f'file://{preview_path}')
            results['steps']['preview'] = {'opened': str(preview_path)}
        except Exception as exc:
            logger.error(f'  ❌ Sending failed: {exc}')
            results['steps']['sending'] = {'error': str(exc)}
            raise

        # Step 6: Log Analytics
        try:
            logger.info('\n[STEP 6/6] 📊 Logging analytics...')
            results['steps']['analytics'] = {
                'curated_count': len(curated),
                'sent_count': send_results.get('sent', 0),
                'failed_count': send_results.get('failed', 0),
            }
            logger.info('  ✅ Analytics logged')
        except Exception as exc:
            logger.error(f'  ❌ Analytics failed: {exc}')
            results['steps']['analytics'] = {'error': str(exc)}
            raise

        results['success'] = True
        with open(os.path.join(log_dir, f'results_{datetime.now().strftime("%Y%m%d")}.json'), 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)

        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        logger.info('\n' + '=' * 70)
        logger.info('✅ Newsletter workflow completed successfully')
        logger.info(f'⏱️  Duration: {duration:.1f} seconds')
        logger.info(f'📁 Logs: {log_file}')
        logger.info('=' * 70)

    except Exception as exc:
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()

        logger.error('\n' + '=' * 70)
        logger.error(f'❌ Workflow failed after {duration:.1f} seconds')
        logger.error(f'Error: {exc}')
        logger.error('=' * 70)

        with open(os.path.join(log_dir, 'last_run_status.txt'), 'w', encoding='utf-8') as f:
            f.write('FAILED')

        sys.exit(1)

    with open(os.path.join(log_dir, 'last_run_status.txt'), 'w', encoding='utf-8') as f:
        f.write('SUCCESS')


if __name__ == '__main__':
    run_workflow()

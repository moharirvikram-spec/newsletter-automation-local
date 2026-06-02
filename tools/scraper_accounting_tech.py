#!/usr/bin/env python3
"""
Accounting Tech Article Scraper

Collects articles from multiple sources:
- Web scraping (TechCrunch, Accounting Today)
- RSS feeds (accounting tech blogs)
- APIs (HackerNews)

Features:
- Deduplication by URL
- Relevance filtering (accounting + tech keywords)
- Rate limiting and error handling
- Structured JSON output
"""

import os
import sys
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import hashlib
import time

import requests
from bs4 import BeautifulSoup
import feedparser

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Accounting tech keywords for filtering
ACCOUNTING_KEYWORDS = [
    'accounting', 'finance', 'bookkeeping', 'auditing', 'tax', 'compliance',
    'erp', 'sage', 'quickbooks', 'xero', 'freshbooks', 'wave',
    'gaap', 'ifrs', 'revenue recognition', 'financial reporting',
]

TECH_KEYWORDS = [
    'ai', 'machine learning', 'automation', 'cloud', 'saas', 'api',
    'blockchain', 'rpa', 'robotic process', 'integration', 'mobile',
    'security', 'data', 'analytics', 'software', 'app',
]

# User agents for respectful scraping
USER_AGENTS = [
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
]


class AccountingTechScraper:
    """Main scraper orchestrator"""
    
    def __init__(self, cache_file='.tmp/articles_cache.json', max_age_days=1):
        self.cache_file = cache_file
        self.max_age_days = max_age_days
        self.articles = []
        self.seen_urls = set()
        self.load_cache()
    
    @staticmethod
    def _parse_datetime(dt_string):
        """Parse datetime safely, handling both naive and aware"""
        try:
            dt = datetime.fromisoformat(dt_string)
            # Make naive if aware
            if dt.tzinfo is not None:
                dt = dt.replace(tzinfo=None)
            return dt
        except:
            return datetime.now()
    
    def load_cache(self):
        """Load previously scraped articles from cache"""
        if os.path.exists(self.cache_file):
            try:
                with open(self.cache_file, 'r') as f:
                    cache = json.load(f)
                    cutoff = datetime.now() - timedelta(days=self.max_age_days)
                    for article in cache:
                        try:
                            pub_date = self._parse_datetime(article['published_date'])
                            if pub_date > cutoff:
                                self.articles.append(article)
                                self.seen_urls.add(article['url'])
                        except (ValueError, KeyError):
                            pass
                    if len(self.articles) > 0:
                        logger.info(f"Loaded {len(self.articles)} articles from cache")
            except (json.JSONDecodeError, IOError) as e:
                logger.warning(f"Could not load cache: {e}")
    
    def save_cache(self):
        """Save articles to cache"""
        os.makedirs(os.path.dirname(self.cache_file), exist_ok=True)
        with open(self.cache_file, 'w') as f:
            json.dump(self.articles, f, indent=2)
        logger.info(f"Saved {len(self.articles)} articles to cache")
    
    def scrape_all(self):
        """Run all scrapers"""
        logger.info("🔍 Starting article collection...")
        
        try:
            logger.info("\n[1/3] Scraping TechCrunch for fintech articles...")
            self._scrape_techcrunch()
        except Exception as e:
            logger.error(f"TechCrunch scraper failed: {e}")
        
        try:
            logger.info("\n[2/3] Parsing RSS feeds...")
            self._scrape_rss_feeds()
        except Exception as e:
            logger.error(f"RSS feed parser failed: {e}")
        
        try:
            logger.info("\n[3/3] Fetching HackerNews top stories...")
            self._scrape_hackernews()
        except Exception as e:
            logger.error(f"HackerNews scraper failed: {e}")
        
        # Deduplicate
        self._deduplicate()
        
        # Save
        self.save_cache()
        
        logger.info(f"\n✅ Collection complete: {len(self.articles)} unique articles")
        return self.articles
    
    def _scrape_techcrunch(self):
        """Scrape TechCrunch fintech section"""
        url = "https://techcrunch.com/category/fintech/"
        headers = {'User-Agent': USER_AGENTS[0]}
        
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            articles = soup.find_all('a', class_='post-block__title-link')
            
            count = 0
            for article_elem in articles:
                if count >= 5:
                    break
                
                title = article_elem.get_text(strip=True)
                link = article_elem.get('href', '')
                
                if not link or link in self.seen_urls:
                    continue
                
                snippet = "Breaking news in fintech and accounting tech"
                
                article = self._create_article(
                    title=title,
                    url=link,
                    source="TechCrunch",
                    category="FinTech News",
                    summary=snippet,
                    published_date=datetime.now()
                )
                
                if article:
                    self.articles.append(article)
                    self.seen_urls.add(link)
                    logger.info(f"  ✓ {title[:60]}...")
                    count += 1
            
            time.sleep(1)  # Rate limiting
        
        except requests.RequestException as e:
            logger.error(f"TechCrunch request failed: {e}")
    
    def _scrape_rss_feeds(self):
        """Parse RSS feeds from accounting tech blogs"""
        feeds = [
            ("https://feeds.bloomberg.com/markets/news.rss", "Finance"),
            ("https://www.journalofaccountancy.com/news.xml", "Accounting"),
        ]
        
        for feed_url, category in feeds:
            try:
                logger.info(f"  Parsing {category} RSS feed...")
                feed = feedparser.parse(feed_url)
                
                count = 0
                for entry in feed.entries:
                    if count >= 5:
                        break
                    
                    url = entry.get('link', '')
                    
                    if not url or url in self.seen_urls:
                        continue
                    
                    title = entry.get('title', 'Untitled')
                    summary = entry.get('summary', '')[:200]
                    published = entry.get('published', '')
                    
                    try:
                        from email.utils import parsedate_to_datetime
                        pub_date = parsedate_to_datetime(published)
                    except:
                        pub_date = datetime.now()
                    
                    article = self._create_article(
                        title=title,
                        url=url,
                        source="RSS Feed",
                        category=category,
                        summary=summary,
                        published_date=pub_date
                    )
                    
                    if article:
                        self.articles.append(article)
                        self.seen_urls.add(url)
                        logger.info(f"  ✓ {title[:60]}...")
                        count += 1
                
                time.sleep(1)  # Rate limiting
            
            except Exception as e:
                logger.error(f"RSS parsing failed for {feed_url}: {e}")
    
    def _scrape_hackernews(self):
        """Fetch top HackerNews stories related to accounting/finance"""
        url = "https://hacker-news.firebaseio.com/v0/topstories.json"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            story_ids = response.json()[:20]  # Top 20 stories
            
            found = 0
            for story_id in story_ids:
                if found >= 5:
                    break
                
                try:
                    story_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
                    story_response = requests.get(story_url, timeout=5)
                    story_response.raise_for_status()
                    story = story_response.json()
                    
                    title = story.get('title', '')
                    link = story.get('url', '')
                    timestamp = story.get('time', 0)
                    
                    # Filter for accounting/finance relevance
                    if not self._is_relevant(title):
                        continue
                    
                    if not link or link in self.seen_urls:
                        continue
                    
                    pub_date = datetime.fromtimestamp(timestamp)
                    
                    article = self._create_article(
                        title=title,
                        url=link,
                        source="HackerNews",
                        category="Tech Trends",
                        summary="Trending in tech and startups",
                        published_date=pub_date
                    )
                    
                    if article:
                        self.articles.append(article)
                        self.seen_urls.add(link)
                        logger.info(f"  ✓ {title[:60]}...")
                        found += 1
                    
                    time.sleep(0.2)  # Rate limiting
                
                except Exception as e:
                    logger.debug(f"Could not fetch HN story {story_id}: {e}")
                    continue
        
        except requests.RequestException as e:
            logger.error(f"HackerNews API request failed: {e}")
    
    def _is_relevant(self, text):
        """Check if text is relevant to accounting/finance tech"""
        text_lower = text.lower()
        
        # Must have tech keywords
        has_tech = any(kw in text_lower for kw in TECH_KEYWORDS)
        
        # Bonus if has accounting keywords too
        has_accounting = any(kw in text_lower for kw in ACCOUNTING_KEYWORDS)
        
        return (has_tech and has_accounting) or (has_tech and any(
            word in text_lower for word in ['financial', 'business', 'enterprise']
        ))
    
    def _create_article(self, title, url, source, category, summary, published_date):
        """Create article dictionary with validation"""
        
        # Validate
        if not title or not url or len(title) < 5:
            return None
        
        # Check if already seen
        if url in self.seen_urls:
            return None
        
        return {
            'title': title[:200],
            'url': url,
            'source': source,
            'category': category,
            'summary': summary[:300],
            'published_date': published_date.isoformat(),
            'scraped_date': datetime.now().isoformat(),
        }
    
    def _deduplicate(self):
        """Remove duplicate articles"""
        logger.info("\n🔄 Deduplicating articles...")
        
        unique_articles = {}
        
        for article in self.articles:
            # Use URL as primary key
            url_hash = hashlib.md5(article['url'].encode()).hexdigest()
            
            if url_hash not in unique_articles:
                unique_articles[url_hash] = article
        
        removed = len(self.articles) - len(unique_articles)
        if removed > 0:
            logger.info(f"  Removed {removed} duplicate articles")
        
        self.articles = list(unique_articles.values())
        
        # Sort by published date (newest first)
        self.articles.sort(
            key=lambda x: self._parse_datetime(x['published_date']),
            reverse=True
        )
    
    def filter_by_recency(self, hours=24):
        """Filter articles from last N hours"""
        cutoff = datetime.now() - timedelta(hours=hours)
        
        recent = []
        for a in self.articles:
            try:
                dt = self._parse_datetime(a['published_date'])
                if dt > cutoff:
                    recent.append(a)
            except:
                pass
        
        logger.info(f"Filtered to {len(recent)} articles from last {hours} hours")
        return recent
    
    def to_json(self, file_path='.tmp/raw_articles.json'):
        """Save to JSON file"""
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            json.dump(self.articles, f, indent=2)
        logger.info(f"Saved {len(self.articles)} articles to {file_path}")


def main():
    """Run scraper"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Scrape accounting tech articles')
    parser.add_argument('--hours', type=int, default=24, help='Articles from last N hours')
    parser.add_argument('--output', default='.tmp/raw_articles.json', help='Output JSON file')
    
    args = parser.parse_args()
    
    # Run scraper
    scraper = AccountingTechScraper()
    scraper.scrape_all()
    
    # Filter by recency
    recent_articles = scraper.filter_by_recency(hours=args.hours)
    
    # Save
    scraper.to_json(args.output)
    
    # Print summary
    print(f"\n" + "="*60)
    print(f"✅ Scraping complete!")
    print(f"   Total articles: {len(scraper.articles)}")
    print(f"   From last {args.hours}h: {len(recent_articles)}")
    print(f"   Output: {args.output}")
    print(f"="*60)


if __name__ == "__main__":
    main()

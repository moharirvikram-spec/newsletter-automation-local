# Article Scraper Documentation

## Overview

The `scraper_accounting_tech.py` tool collects articles from multiple sources and outputs structured JSON for processing by the content processor.

**Features:**
- ✅ Multiple data sources (TechCrunch, RSS feeds, HackerNews)
- ✅ Relevance filtering (accounting + tech keywords)
- ✅ Deduplication by URL
- ✅ Caching (avoids re-scraping)
- ✅ Rate limiting (respectful scraping)
- ✅ Structured JSON output
- ✅ Error handling and logging

## Usage

### Command Line

```bash
# Run scraper and save articles from last 24 hours
python3 tools/scraper_accounting_tech.py

# Articles from last 48 hours
python3 tools/scraper_accounting_tech.py --hours 48

# Custom output file
python3 tools/scraper_accounting_tech.py --output data/articles.json
```

### As Python Module

```python
from tools.scraper_accounting_tech import AccountingTechScraper

# Create scraper
scraper = AccountingTechScraper()

# Collect articles
articles = scraper.scrape_all()

# Filter recent articles
recent = scraper.filter_by_recency(hours=24)

# Get as JSON
scraper.to_json('output.json')
```

## Data Sources

### 1. TechCrunch Fintech
- URL: `techcrunch.com/category/fintech/`
- Top 5 articles per run
- Scope: Fintech and emerging tech
- Rate limit: 1 second between requests

### 2. RSS Feeds
- Bloomberg Markets: `feeds.bloomberg.com/markets/news.rss`
- Journal of Accountancy: `journalofaccountancy.com/news.xml`
- Up to 5 articles per feed
- Scope: Finance and accounting news

### 3. HackerNews API
- Endpoint: `hacker-news.firebaseio.com/v0/`
- Top 20 stories scanned
- Filtered for relevance
- Rate limit: 0.2 seconds between requests

## Output Format

### JSON Structure

```json
[
  {
    "title": "AI-Powered Audit Tools Set to Transform Financial Reviews",
    "url": "https://techcrunch.com/...",
    "source": "TechCrunch",
    "category": "FinTech News",
    "summary": "Leading accounting firms are adopting machine learning...",
    "published_date": "2026-06-02T10:30:00",
    "scraped_date": "2026-06-02T14:22:15"
  },
  ...
]
```

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `title` | String | Article headline (max 200 chars) |
| `url` | String | Full article URL |
| `source` | String | Publication (TechCrunch, RSS Feed, etc.) |
| `category` | String | Article category |
| `summary` | String | Brief summary (max 300 chars) |
| `published_date` | ISO String | Publication timestamp |
| `scraped_date` | ISO String | When article was collected |

## Filtering Logic

### Relevance Keywords

**Accounting Keywords:**
- accounting, finance, bookkeeping, auditing, tax, compliance
- erp, sage, quickbooks, xero, freshbooks
- gaap, ifrs, revenue recognition, financial reporting

**Tech Keywords:**
- ai, machine learning, automation, cloud, saas, api
- blockchain, rpa, integration, mobile, security, data, analytics

**Logic:** Must have tech keywords + (accounting keywords OR business/enterprise words)

### Example Matches
✅ "AI-Powered Audit Tools"  
✅ "Cloud Accounting Solutions"  
✅ "Blockchain for Compliance"  
❌ "General Finance News"  
❌ "Pure Tech Without Business Context"  

## Caching System

### Cache File
- Location: `.tmp/articles_cache.json`
- Format: JSON array of articles
- Max age: 1 day (configurable)

### Cache Behavior
- **Load:** Previous articles loaded on startup
- **Deduplicate:** URLs checked against cache
- **Refresh:** Articles older than max_age removed
- **Save:** New articles appended to cache

**Benefits:**
- Avoid re-scraping same sites
- Accumulate articles over multiple runs
- Preserve history for trend analysis

## Error Handling

### Graceful Degradation
- Single source failure doesn't stop scraper
- Failed requests logged but process continues
- Missing summaries filled with placeholder text

### Timeout Handling
- TechCrunch: 10 second timeout
- RSS feeds: 10 second timeout
- HackerNews stories: 5 second timeout

### Retry Strategy
- Failed sources skipped (don't retry immediately)
- Next run will try again
- Logged for manual investigation

## Performance

### Typical Run Time
- **3-5 sources:** ~15-20 seconds
- **No network issues:** ~10 seconds
- **With slow feeds:** ~20-30 seconds

### Article Count
- **Per run:** 5-15 articles (varies by source availability)
- **Daily cumulative:** 25-50 unique articles
- **Monthly:** 500-1000+ articles (in cache)

## Customization

### Add New RSS Feed

Edit the `_scrape_rss_feeds()` method:

```python
feeds = [
    ("https://feeds.bloomberg.com/markets/news.rss", "Finance"),
    ("https://www.journalofaccountancy.com/news.xml", "Accounting"),
    ("YOUR_NEW_FEED_URL", "Category"),  # Add here
]
```

### Change Keyword Filters

Edit at top of file:

```python
ACCOUNTING_KEYWORDS = [
    'accounting', 'finance', 'tax',  # Add/remove keywords
]

TECH_KEYWORDS = [
    'ai', 'automation', 'cloud',  # Add/remove keywords
]
```

### Adjust Article Limits

In each scraper method, change `[:5]` to desired count:

```python
for article_elem in articles[:10]:  # Get top 10 instead of 5
```

### Change Cache Duration

When initializing scraper:

```python
scraper = AccountingTechScraper(max_age_days=7)  # Keep 7 days instead of 1
```

## Troubleshooting

**Q: Getting too many irrelevant articles?**
- A: Adjust keyword filters in `ACCOUNTING_KEYWORDS` and `TECH_KEYWORDS`
- A: Add additional filtering in `_is_relevant()` method

**Q: Getting too few articles?**
- A: Increase article limits (change `[:5]` to `[:10]`)
- A: Add more RSS feeds or data sources
- A: Lower relevance threshold

**Q: Scraper taking too long?**
- A: Reduce timeouts (lower values in `timeout=`)
- A: Reduce article count limits
- A: Remove slower sources

**Q: "Connection refused" errors?**
- A: Check internet connection
- A: Try running again (temporary network issue)
- A: Some sources may be blocking scraper - consider proxy

**Q: Articles not caching?**
- A: Check `.tmp/` directory exists
- A: Verify write permissions
- A: Check `.tmp/articles_cache.json` file created

## Integration with Workflow

The scraper is **Step 1** of the newsletter automation:

```
1. ✅ Scraper (collect articles)
   └─ Output: .tmp/raw_articles.json
   
2. → Content Processor (filter, rank, categorize)
   └─ Input: raw_articles.json
   └─ Output: curated_articles.json
   
3. → HTML Builder (create newsletter)
   └─ Input: curated_articles.json
   
4. → Email Sender (send to subscribers)
```

## Next Step

Once scraper is working, we'll build:
- **`content_processor.py`** - Filter, rank, and categorize articles
- This will refine the raw articles into curated content for the newsletter

## Testing

Run the scraper and check output:

```bash
python3 tools/scraper_accounting_tech.py --hours 24

# Check results
cat .tmp/raw_articles.json | head -20
```

You should see JSON with 5-15 articles in .tmp/raw_articles.json

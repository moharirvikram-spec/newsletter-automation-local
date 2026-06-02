# Tech Stack Guide: Newsletter Automation System

## Overview
A complete Python-based automation system with minimal external dependencies, designed for <100 subscribers, daily execution.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    Daily Scheduled Trigger (7:00 AM)             │
└──────────────────────────┬──────────────────────────────────────┘
                           │
        ┌──────────────────┴──────────────────┐
        ▼                                     ▼
    ┌────────────────┐            ┌──────────────────┐
    │ DATA SOURCES   │            │ DATA COLLECTION  │
    ├────────────────┤            ├──────────────────┤
    │ • Tech Blogs   │────────────▶│ • Web Scraper    │
    │ • RSS Feeds    │            │ • RSS Parser     │
    │ • APIs         │            │ • API Client     │
    │ • News Sites   │            │ • Deduplicator   │
    └────────────────┘            └────────┬─────────┘
                                           │
                                   ┌───────▼────────┐
                                   │ raw_articles   │
                                   │ (.tmp/JSON)    │
                                   └───────┬────────┘
                                           │
        ┌──────────────────────────────────┼──────────────────────────────────┐
        │                                  │                                  │
        ▼                                  ▼                                  ▼
    ┌─────────────────┐         ┌──────────────────┐         ┌──────────────────┐
    │ PROCESSING      │         │ TREND ANALYSIS   │         │ DATABASE         │
    ├─────────────────┤         ├──────────────────┤         ├──────────────────┤
    │ • Filter        │         │ • 30-day history │         │ • Store articles │
    │ • Rank          │         │ • Category trend │         │ • Track sends    │
    │ • Categorize    │         │ • Word cloud     │         │ • Analytics      │
    │ • Select top 12 │         │ • Generate PNG   │         │ • Subscribers    │
    └────────┬────────┘         └────────┬─────────┘         └──────────────────┘
             │                           │
             └──────────────┬────────────┘
                            ▼
                ┌────────────────────────┐
                │ curated_articles.json  │
                │ trends.png             │
                └────────────┬───────────┘
                             │
                ┌────────────▼────────────┐
                │ HTML GENERATION        │
                ├───────────────────────┤
                │ • Jinja2 Templates    │
                │ • Responsive Design   │
                │ • Inline CSS/Images   │
                │ • Tracking pixels     │
                └────────────┬──────────┘
                             │
                ┌────────────▼────────────┐
                │ newsletter.html        │
                └────────────┬──────────┘
                             │
                ┌────────────▼────────────┐
                │ EMAIL SENDING (SMTP)   │
                ├───────────────────────┤
                │ • Connect to provider │
                │ • Iterate subscribers │
                │ • Personalize each    │
                │ • Handle failures     │
                │ • Log delivery        │
                └────────────┬──────────┘
                             │
                             ▼
                        📧 Inbox
                             │
                ┌────────────▼──────────────┐
                │ ANALYTICS & MONITORING   │
                ├──────────────────────────┤
                │ • Track opens/clicks     │
                │ • Log engagement        │
                │ • Alert on failures      │
                └──────────────────────────┘
```

## Core Tech Stack

### 1. Web Scraping
**Primary Choice**: BeautifulSoup4 + Requests
- Simple, lightweight, perfect for <100 daily articles
- Installation: `pip install beautifulsoup4 requests`
- Use case: Parse accounting tech blogs, news sites
- Backup: Selenium for JavaScript-heavy sites

**Alternative**: Scrapy
- More powerful but overkill for this use case
- Only if you exceed 10,000+ articles/day

### 2. Data Processing
**Required**: Pandas
- Installation: `pip install pandas`
- Use: Deduplication, ranking, filtering articles
- Handles CSV/JSON seamlessly

**Optional**: NumPy
- Installation: `pip install numpy`
- Use: Statistical analysis for trend detection

### 3. Scheduling & Orchestration
**Best Choice**: APScheduler
- Installation: `pip install APScheduler`
- Run daily at 7:00 AM
- Simpler than Celery for single-server setups

**Alternative**: Simple cron (Linux/Mac)
- Free, built-in
- Use: `0 7 * * * python /path/to/run_newsletter.py`

### 4. HTML Generation
**Template Engine**: Jinja2
- Installation: `pip install Jinja2`
- Use: Dynamic newsletter templates
- Integrates perfectly with responsive email HTML

**Email Rendering**: Premailer (optional)
- Installation: `pip install premailer`
- Use: Inlines CSS for better email client support

### 5. Email Delivery
**Built-in**: Python smtplib (no installation needed)
- Supports: Gmail, Outlook, SendGrid, any SMTP server
- Configuration: Store credentials in `.env`

**Example Providers**:
- Gmail: Free for up to 500/day (limit is lower for bots)
- SendGrid: Free tier 100/day, then paid
- AWS SES: $0.10 per 1000 emails
- Custom server: If you have one

### 6. Infographics & Visualization
**Primary**: Matplotlib + Pillow
- Installation: `pip install matplotlib Pillow`
- Use: Generate trend charts (line charts, bar graphs)
- Output: PNG files for embedding in email

**Alternative**: Plotly
- Installation: `pip install plotly kaleido`
- Better-looking charts, larger file size

### 7. Database
**Simple Option**: SQLite (built-in)
- Installation: None (comes with Python)
- Use: Store articles, send logs, subscriber data
- Perfect for <100 subscribers
- File-based: `newsletter.db`

**Scalable Option**: PostgreSQL
- Installation: `brew install postgresql` (Mac) or Docker
- Use: When you grow beyond 10,000 subscribers
- More reliable, better for analytics

### 8. Deployment & Hosting

**Option A: Local Machine / Home Server**
- Cost: $0 (you host it)
- Setup: Run on Mac/Linux via cron or APScheduler
- Pros: Full control, simple
- Cons: Depends on machine staying on

**Option B: Cloud VPS** (RECOMMENDED)
- Providers: DigitalOcean ($6/mo), Linode ($5/mo), AWS EC2
- Setup: Linux server + Python + cron
- Pros: Always on, professional
- Cons: Small monthly cost

**Option C: Serverless**
- Providers: AWS Lambda, Google Cloud Functions, Azure Functions
- Setup: Docker container or code package
- Pros: Pay per execution, always available
- Cons: Slower cold starts, more complex setup

**Option D: Container**
- Tool: Docker
- Setup: Containerize Python app + scheduled runner
- Deploy to: Docker Hub, AWS ECR, or any container registry
- Pros: Portable, reproducible
- Cons: Slight learning curve

## Complete Python Dependencies

Create `tools/requirements.txt`:

```
# Web Scraping
beautifulsoup4==4.12.2
requests==2.31.0
requests-cache==1.1.0

# Data Processing
pandas==2.1.3
numpy==1.26.2

# HTML Generation & Email
Jinja2==3.1.2
premailer==3.10.0

# Scheduling
APScheduler==3.10.4

# Visualization
matplotlib==3.8.2
Pillow==10.1.0
plotly==5.17.0
kaleido==0.2.1

# Database
sqlalchemy==2.0.23

# Utilities
python-dotenv==1.0.0
python-dateutil==2.8.2

# RSS Parsing (optional)
feedparser==6.0.10

# Duplicate Detection (optional)
python-Levenshtein==0.22.1

# Logging & Monitoring (optional)
sentry-sdk==1.39.1
```

Install with:
```bash
pip install -r tools/requirements.txt
```

## What You're Missing (Implementation Checklist)

### ✅ You Have
- Clear workflow definition
- Tech stack identified
- File structure

### ❌ You Still Need

1. **Email Template Design**
   - Need: HTML template with CSS
   - Action: Create `tools/templates/newsletter.html`
   - Time: 1-2 hours for professional design

2. **Data Source Selection**
   - Need: Specific URLs/APIs/RSS feeds for accounting tech
   - Action: Create `tools/data_sources.json` with list
   - Time: 2-3 hours to research and test

3. **Initial Scraper Implementation**
   - Need: Working scrapers for 3-4 main sources
   - Action: Create `tools/scraper_accounting_tech.py`
   - Time: 4-6 hours including testing

4. **Database Schema**
   - Need: Tables for articles, subscribers, send logs
   - Action: Create migration script
   - Time: 1-2 hours

5. **Email List/Subscriber Management**
   - Need: Where to store subscribers (CSV, database, or manual list)
   - Action: CSV file or database table
   - Time: 30 min

6. **SMTP Configuration**
   - Need: Email provider account + credentials
   - Action: Set up Gmail app password or SendGrid account
   - Time: 30 min

7. **Testing & Validation**
   - Need: Test email address to verify deliverability
   - Action: Send test newsletter to yourself
   - Time: 1-2 hours

8. **Monitoring & Alerts**
   - Need: Way to know if daily send fails
   - Action: Logging + email alert on errors (optional)
   - Time: 1-2 hours

9. **Analytics Dashboard** (optional but recommended)
   - Need: Way to view open rates, clicks, trends
   - Action: Simple HTML dashboard or Metabase
   - Time: 3-4 hours

10. **Compliance & Legal**
    - Need: Unsubscribe mechanism, privacy policy
    - Action: Add unsubscribe link to template
    - Time: 30 min

## Recommended Implementation Order

1. **Week 1**: Set up scrapers + collect initial data
2. **Week 2**: Design HTML template + test SMTP
3. **Week 3**: Build database + content processor
4. **Week 4**: Create infographics + scheduling
5. **Week 5**: Deploy to VPS + monitoring setup

## Cost Breakdown

| Component | Monthly Cost | Notes |
|-----------|-------------|-------|
| Email sending | $0-10 | Gmail free up to 500/day; SendGrid $9.95+ |
| Hosting (VPS) | $5-20 | DigitalOcean $6/mo or free if self-hosted |
| Database | $0-15 | SQLite free; PostgreSQL $15/mo on Heroku |
| Monitoring | $0-29 | Sentry free tier, DataDog starts at $29 |
| **TOTAL** | **$5-75** | **Minimal setup vs. commercial solutions ($100+/mo)** |

## Success Criteria

✅ Newsletter sends daily without manual work  
✅ < 5% delivery failure rate  
✅ Infographic updates automatically  
✅ Open rate > 15-20% within first month  
✅ < 3 minutes per daily run  
✅ < 100 lines of manual code to maintain  

Ready to build? Should we start with:
1. **Data source discovery** - Find accounting tech sources to scrape?
2. **Scraper building** - Create the first scraper tool?
3. **Email template** - Design the newsletter HTML?
4. **Database setup** - Set up initial schema?

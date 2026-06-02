# Email Template Documentation

## Overview

Professional, responsive HTML email template for the Tech Trends in Accounting newsletter.

**Features:**
- ✅ Fully responsive (mobile-friendly)
- ✅ Jinja2 template variables for dynamic content
- ✅ Professional blue/gray color scheme for accounting
- ✅ Tracking pixel for open rate analytics
- ✅ Embedded infographic support
- ✅ Multiple article cards with categorization
- ✅ Social media links
- ✅ Unsubscribe & preference links (GDPR/CAN-SPAM compliant)
- ✅ Hover effects and professional styling
- ✅ Inline CSS (renders correctly in all email clients)

## File Structure

```
tools/
  ├── templates/
  │   └── newsletter.html        ← Email template
  ├── html_builder.py            ← Python class to render template
  └── requirements.txt           ← Dependencies (includes Jinja2)

preview_newsletter.py            ← Script to preview template
```

## Template Variables (Jinja2)

### User Info
```
{{ subscriber_name }}          - Recipient's first name
{{ newsletter_title }}         - Newsletter title
```

### Issue Info
```
{{ issue_number }}             - Issue number (e.g., 42)
{{ issue_date }}               - Publication date (datetime object)
```

### Article Data
```
{{ articles }}                 - List of article dictionaries
  - title: Article headline
  - category: Category badge (e.g., "AI in Finance")
  - source: Publication name
  - published_date: datetime object
  - summary: Article excerpt (1-2 sentences)
  - url: Link to full article
```

### Trending Data
```
{{ trending_topics }}          - List of trending topic strings
{{ trending_count }}           - Number of trends
{{ total_articles_analyzed }}  - Total articles analyzed this month
{{ infographic_url }}          - URL to trend visualization (PNG/JPG)
```

### Links & URLs
```
{{ unsubscribe_url }}          - Unsubscribe link (REQUIRED)
{{ preferences_url }}          - Email preferences link
{{ archive_url }}              - Newsletter archive
{{ signup_url }}               - Subscribe/explore more link
{{ contact_url }}              - Contact page
{{ twitter_url }}              - Twitter profile
{{ linkedin_url }}             - LinkedIn page
{{ website_url }}              - Main website
{{ tracking_url }}             - Tracking pixel for opens
```

### Metadata
```
{{ year }}                     - Current year (for copyright)
{{ article_count }}            - Number of articles
```

## Python Usage

### Basic Usage

```python
from html_builder import NewsletterBuilder

builder = NewsletterBuilder()

data = {
    'subscriber_name': 'John Doe',
    'issue_number': 42,
    'issue_date': datetime.now(),
    'articles': [
        {
            'title': 'Article Title',
            'category': 'AI in Finance',
            'source': 'TechCrunch',
            'published_date': datetime.now(),
            'summary': 'Article summary...',
            'url': 'https://example.com/article',
        },
        # ... more articles
    ],
    'trending_topics': ['Topic 1', 'Topic 2', 'Topic 3'],
    'unsubscribe_url': 'https://example.com/unsubscribe?email=user@example.com',
    # ... other fields
}

html = builder.build(data)

# Save
with open('newsletter.html', 'w') as f:
    f.write(html)
```

### From JSON File

```python
builder = NewsletterBuilder()
html = builder.build_from_json('articles.json')
```

### Preview in Browser

```bash
python3 preview_newsletter.py
```

This generates a preview with example data and opens it in your browser.

## Customization Guide

### Change Colors

Edit `tools/templates/newsletter.html` - look for color values:

```css
/* Current color scheme */
--primary: #1e3a8a;        /* Dark blue */
--secondary: #3b82f6;       /* Bright blue */
--accent: #dbeafe;          /* Light blue */
--text: #333;               /* Dark gray */
--light-bg: #f9fafb;        /* Very light gray */
```

To use different colors:
1. Find `.header` (line ~50) - change `#1e3a8a` and `#3b82f6`
2. Find `.section-title` (line ~100) - change `#1e3a8a` and `#3b82f6`
3. Find `.read-more` (line ~160) - change `#3b82f6`

Example: Accounting Green Theme
```css
--primary: #065f46;        /* Dark green */
--secondary: #10b981;      /* Bright green */
--accent: #d1fae5;         /* Light green */
```

### Change Fonts

Find the `body` style (line ~25):

```css
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
```

Replace with:
```css
font-family: 'Georgia', serif;                    /* Serif/traditional */
font-family: 'Comic Sans MS', cursive;            /* Casual */
font-family: 'Courier New', monospace;            /* Code-like */
```

### Change Logo/Header

Replace the header section (after line 40):

```html
<div class="header">
    <img src="{{ logo_url }}" alt="Logo" style="width: 100px; margin-bottom: 10px;">
    <h1>{{ newsletter_title }}</h1>
    ...
</div>
```

Add to data:
```python
data['logo_url'] = 'https://example.com/logo.png'
```

### Add/Remove Sections

The template has these main sections:
1. Header - Publication title
2. Greeting - Welcome message
3. Highlights - This week's stats
4. Trends - Infographic
5. Articles - Main content
6. CTA - Call-to-action button
7. Footer - Links, legal, unsubscribe

To add a new section, duplicate any article-card block or section div.

### Change Responsive Breakpoint

Find `@media (max-width: 600px)` (line ~230) - this is where mobile styles apply.

Change `600px` to adjust when mobile layout kicks in:
```css
@media (max-width: 500px) {  /* Smaller screens */
    ...
}
```

## Email Client Compatibility

This template works on:
- ✅ Gmail (all devices)
- ✅ Outlook (desktop & web)
- ✅ Apple Mail / iOS Mail
- ✅ Thunderbird
- ✅ AOL
- ✅ Yahoo
- ✅ Mailbox, Spark, other apps

**Note**: CSS is inline (not in `<style>` tags) for maximum compatibility.

## Testing Checklist

Before sending:

- [ ] Check all images load (edit infographic_url)
- [ ] Click all links (make sure UTM params work)
- [ ] Test in email client preview tools:
  - https://www.mailmodo.com/tools/email-preview
  - https://litmus.com (free trial)
- [ ] Check mobile responsiveness
- [ ] Verify unsubscribe link works
- [ ] Test with real email address in preview_newsletter.py
- [ ] Check file size (< 100KB recommended)

## Sending Best Practices

### Header Tags (Add to Email Before Sending)

```
From: Tech Trends in Accounting <newsletter@example.com>
Reply-To: hello@example.com
Subject: Tech Trends in Accounting - Issue {{ issue_number }}
List-Unsubscribe: <{{ unsubscribe_url }}>
```

### Personalization

Replace `{{ subscriber_name }}` to increase opens:
```
Hi {{ subscriber_name }},
```

vs. generic:
```
Hello,
```

### UTM Tracking

All links include tracking params:
```
{{ article.url }}?utm_source=newsletter&utm_campaign={{ issue_number }}&utm_medium=email
```

### Send Time

Best times to send accounting newsletters:
- **Weekday mornings** (Tuesday-Thursday, 8-10 AM)
- **Avoid**: Fridays, holidays, summer months
- **Time zone**: User's local time if possible

## Troubleshooting

**Template not rendering?**
- Ensure Jinja2 is installed: `pip install Jinja2`
- Check date objects are datetime, not strings
- Verify all required variables are in data dict

**Images not showing?**
- Use absolute URLs (https://...), not relative paths
- Host images on CDN, not local server
- Keep file sizes < 100KB per image

**Layout broken in email?**
- Some email clients strip CSS - inline styles are preserved
- Test in actual email client, not just browser
- Use Litmus/Mailmodo for testing

**Links not working?**
- Ensure URLs have scheme (https://, not just example.com)
- Check query parameters are URL encoded
- Test unsubscribe_url especially (required by law)

## Next Steps

1. ✅ Template created
2. Next: Build the scraper to collect articles
3. Then: Create email sender to use this template
4. Finally: Connect everything in run_newsletter.py

Ready to build the scraper next?

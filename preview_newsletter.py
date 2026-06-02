#!/usr/bin/env python3
"""
Test script to preview the newsletter in a browser
Generates sample HTML and opens it in your default browser
"""

import os
import sys
import webbrowser
from pathlib import Path

# Add tools to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'tools'))

from html_builder import NewsletterBuilder, example_newsletter_data

def main():
    print("🎨 Newsletter Preview Generator")
    print("=" * 50)
    
    # Create builder
    builder = NewsletterBuilder()
    
    # Generate example data
    data = example_newsletter_data()
    
    # Build HTML
    html = builder.build(data)
    
    # Save to file
    output_file = '.tmp/newsletter_preview.html'
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w') as f:
        f.write(html)
    
    print(f"\n✅ Newsletter preview created!")
    print(f"📁 File: {output_file}")
    print(f"📧 Recipient: {data['subscriber_name']}")
    print(f"📄 Articles: {len(data['articles'])}")
    print(f"🔗 Opening in browser...")
    
    # Open in browser
    file_path = Path(output_file).resolve()
    webbrowser.open(f'file://{file_path}')
    
    print(f"\n💡 Tip: Right-click → Inspect to see HTML/CSS")
    print(f"💡 Tip: Edit tools/templates/newsletter.html to customize design")

if __name__ == "__main__":
    main()

# Tools

This directory contains Python scripts that handle deterministic execution tasks.

Each tool is designed to:
- Do one thing well
- Be testable and reproducible
- Use credentials from `.env`
- Provide clear error messages
- Be fast and reliable

## Tool Template

When creating new tools, follow this structure:

```python
#!/usr/bin/env python3
"""
Tool description and purpose.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def main():
    """Main execution logic."""
    pass

if __name__ == "__main__":
    main()
```

## Common Tools to Create

- `scrape_single_site.py` - Web scraping
- `google_sheets_sync.py` - Google Sheets operations
- `data_transform.py` - Data processing and transformation
- `api_client.py` - API interactions

#!/bin/bash
# Quick setup script for newsletter automation

set -e

echo "🚀 Newsletter Automation - Quick Setup"
echo "========================================"
echo ""

# Check Python version
python3_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python3_version"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
else
    echo "✓ Virtual environment already exists"
fi

# Activate venv
echo "📦 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install --upgrade pip > /dev/null 2>&1
pip install -r tools/requirements.txt

# Create .env if doesn't exist
if [ ! -f ".env" ]; then
    echo "📝 Creating .env template..."
    cat > .env << 'EOF'
# Email Configuration (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_EMAIL=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# Database
DATABASE_URL=sqlite:///.tmp/newsletter.db

# Optional APIs
TWITTER_API_KEY=
HACKERNEWS_API_KEY=
EOF
    echo "⚠️  Edit .env and add your email credentials"
fi

# Create necessary directories
mkdir -p .tmp
mkdir -p data

# Make scripts executable
chmod +x run_newsletter.py
chmod +x tools/setup.sh

echo ""
echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "  1. Edit .env and add your email credentials"
echo "  2. Create subscriber list: data/subscribers.csv"
echo "  3. Test locally: python3 run_newsletter.py"
echo "  4. Or deploy to GitHub Actions (see Lightweight_Deployment.md)"
echo ""
echo "🧪 To test, run:"
echo "  source venv/bin/activate"
echo "  python3 run_newsletter.py"
echo ""

#!/bin/bash

# Cancer Prediction System - Setup Script

echo "================================"
echo "Cancer Prediction System Setup"
echo "================================"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python -m venv venv

# Activate virtual environment
echo "✅ Virtual environment created"
echo ""

# Install dependencies
echo "📥 Installing dependencies..."
source venv/bin/activate
pip install -r requirements.txt

# Create models directory
echo "📂 Creating models directory..."
mkdir -p models_store

# Download NLTK data
echo "⬇️ Downloading NLTK data..."
python -c "import nltk; nltk.download('stopwords'); nltk.download('wordnet')"

# Run migrations
echo "🗄️ Running database migrations..."
python manage.py migrate

# Create superuser
echo ""
echo "👤 Creating superuser (admin account)..."
echo "You will be prompted to enter username, email, and password"
python manage.py createsuperuser

# Collect static files
echo ""
echo "📊 Collecting static files..."
python manage.py collectstatic --noinput

echo ""
echo "================================"
echo "✅ Setup Complete!"
echo "================================"
echo ""
echo "To start the development server, run:"
echo "  source venv/bin/activate"
echo "  python manage.py runserver"
echo ""
echo "Then open your browser to:"
echo "  http://localhost:8000"
echo ""
echo "Admin panel:"
echo "  http://localhost:8000/admin"
echo ""

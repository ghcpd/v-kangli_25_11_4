#!/bin/bash

echo "================================================"
echo "Task Loop - Setup Script"
echo "================================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

echo "✅ Python found: $(python3 --version)"
echo ""

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -f "venv/Scripts/activate" ]; then
    source venv/Scripts/activate
else
    echo "❌ Failed to create virtual environment"
    exit 1
fi

echo "✅ Virtual environment created and activated"
echo ""

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "================================================"
echo "✅ Setup completed successfully!"
echo "================================================"
echo ""
echo "To start the application:"
echo "  1. Activate virtual environment:"
echo "     - Linux/Mac: source venv/bin/activate"
echo "     - Windows: venv\\Scripts\\activate"
echo "  2. Run: python app.py"
echo ""
echo "Or use Docker:"
echo "  1. Build: docker build -t task-loop ."
echo "  2. Run: docker run -p 5000:5000 -v \$(pwd)/data:/app/data task-loop"
echo ""

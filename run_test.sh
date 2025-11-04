#!/bin/bash

echo "================================================"
echo "Task Loop - Test Runner"
echo "================================================"
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Virtual environment not activated. Attempting to activate..."
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
    elif [ -f "venv/Scripts/activate" ]; then
        source venv/Scripts/activate
    else
        echo "❌ Virtual environment not found. Run setup.sh first."
        exit 1
    fi
fi

echo "✅ Virtual environment: $VIRTUAL_ENV"
echo ""

# Run tests
echo "🧪 Running test suite..."
echo ""

python -m pytest tests/test_app.py -v --tb=short --color=yes

TEST_EXIT_CODE=$?

echo ""
echo "================================================"

if [ $TEST_EXIT_CODE -eq 0 ]; then
    echo "✅ All tests passed!"
else
    echo "❌ Some tests failed. Check output above."
fi

echo "================================================"
echo ""

# Generate test report
echo "📊 Generating test report..."
python -m pytest tests/test_app.py -v --tb=short --html=test_report.html --self-contained-html 2>/dev/null || echo "Note: Install pytest-html for HTML reports: pip install pytest-html"

if [ -f "test_report.html" ]; then
    echo "✅ Test report generated: test_report.html"
else
    echo "ℹ️  HTML report not generated (pytest-html not installed)"
fi

echo ""

exit $TEST_EXIT_CODE

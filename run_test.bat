@echo off
echo ================================================
echo Task Loop - Windows Test Runner
echo ================================================
echo.

REM Check if virtual environment is activated
if not defined VIRTUAL_ENV (
    echo Warning: Virtual environment not activated. Attempting to activate...
    if exist venv\Scripts\activate.bat (
        call venv\Scripts\activate.bat
    ) else (
        echo X Virtual environment not found. Run setup.bat first.
        pause
        exit /b 1
    )
)

echo √ Virtual environment: %VIRTUAL_ENV%
echo.

REM Run tests
echo Running test suite...
echo.

python -m pytest tests\test_app.py -v --tb=short --color=yes

set TEST_EXIT_CODE=%errorlevel%

echo.
echo ================================================

if %TEST_EXIT_CODE% equ 0 (
    echo √ All tests passed!
) else (
    echo X Some tests failed. Check output above.
)

echo ================================================
echo.

REM Generate test report
echo Generating test report...
python -m pytest tests\test_app.py -v --tb=short --html=test_report.html --self-contained-html 2>nul
if exist test_report.html (
    echo √ Test report generated: test_report.html
) else (
    echo Note: Install pytest-html for HTML reports: pip install pytest-html
)

echo.
pause
exit /b %TEST_EXIT_CODE%

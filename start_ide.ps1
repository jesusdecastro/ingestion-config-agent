# Start ODCS IDE
# This script properly launches the Streamlit app

Write-Host "Starting ODCS IDE..." -ForegroundColor Green
Write-Host "The IDE will open in your browser at http://localhost:8501" -ForegroundColor Cyan
Write-Host ""

# Run Streamlit
streamlit run run_ide.py

"""
Entry point for ODCS IDE application.

Run with: streamlit run run_ide.py
"""

import sys
from pathlib import Path

# Add src to Python path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Import and run the IDE through Streamlit
from odcs_agent.interface.streamlit_app_ide import main

if __name__ == "__main__":
    main()

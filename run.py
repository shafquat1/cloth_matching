"""
Launcher wrapper for Streamlit that patches os.getcwd() before Streamlit
imports anything, so it works in sandboxed environments where getcwd() fails.
"""
import os
import sys

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__)) if os.path.isabs(__file__) else \
    "/Users/shafy/Documents/Aeologic Projects/cloth_matching"

# Patch getcwd so Streamlit's internal calls don't blow up in a restricted sandbox
_orig_getcwd = os.getcwd
def _safe_getcwd():
    try:
        return _orig_getcwd()
    except OSError:
        return PROJECT_DIR

os.getcwd = _safe_getcwd

# Also patch os.path.abspath which calls getcwd for relative paths
_orig_abspath = os.path.abspath
def _safe_abspath(path):
    if os.path.isabs(path):
        return os.path.normpath(path)
    return os.path.normpath(os.path.join(PROJECT_DIR, path))

os.path.abspath = _safe_abspath

# Ensure the project directory is on sys.path so local imports work
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

# Launch Streamlit programmatically
sys.argv = [
    "streamlit", "run", "main.py",
    "--server.port", "8501",
    "--server.headless", "true",
]

from streamlit.web.cli import main as streamlit_main
streamlit_main(prog_name="streamlit")

"""
api/index.py — Vercel Serverless Entry Point
=============================================
Vercel looks for Python files in the /api folder to run as serverless functions.
Every HTTP request to your site gets handled by this file.

HOW VERCEL PYTHON WORKS:
-------------------------
- Vercel runs each request as a separate serverless function call
- There is NO persistent server — the function starts fresh each time
- It looks for a WSGI-compatible 'app' variable at module level
- Flask is WSGI-compatible, so it works perfectly

FILE STRUCTURE Vercel expects:
  your-project/
  ├── api/
  │   └── index.py        <-- THIS FILE (entry point)
  ├── templates/
  │   └── index.html      <-- Your HTML template
  ├── app.py              <-- Your Flask logic
  ├── requirements.txt    <-- Python packages to install
  └── vercel.json         <-- Routing config

WHY THIS FILE EXISTS (instead of just using app.py directly):
--------------------------------------------------------------
Vercel requires the entry point to be inside the /api folder.
But our Flask app and templates live at the project root.
This file bridges the gap: it finds the root, tells Flask where
to find templates, then hands the app to Vercel.
"""

import sys
import os

# ── STEP 1: Find the project root directory ──────────────────────────────────
# __file__ is the absolute path of THIS file (api/index.py)
# os.path.dirname() gets the folder containing a file
# Calling dirname twice goes UP two levels: api/index.py → api/ → project_root/
#
# Example on Vercel:
#   __file__          = /var/task/api/index.py
#   dirname(__file__) = /var/task/api
#   dirname(dirname)  = /var/task          <-- this is our project root
#
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── STEP 2: Add project root to Python's module search path ──────────────────
# sys.path is the list of directories Python searches when you do "import X".
# By inserting ROOT_DIR at position 0 (highest priority), we make sure
# "import app" finds OUR app.py, not some other package named 'app'.
sys.path.insert(0, ROOT_DIR)

# ── STEP 3: Import and create the Flask app ───────────────────────────────────
# Now that ROOT_DIR is on the path, Python can find app.py.
# We pass ROOT_DIR so Flask knows exactly where the templates/ folder is.
# Without this, Flask would look for templates relative to api/index.py
# and fail with a TemplateNotFound error.
from app import create_app

# ── STEP 4: Expose the app variable ──────────────────────────────────────────
# Vercel's Python runtime looks for a variable named 'app' at module level.
# This is the WSGI application object — the standard interface between
# Python web frameworks and web servers.
app = create_app(root_path=ROOT_DIR)
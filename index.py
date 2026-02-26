"""
api/index.py — Vercel Serverless Entry Point
=============================================
Vercel looks for a Python file in the /api folder to serve as a serverless function.
We import our Flask app from app.py and expose it as 'app'.

The name 'app' is what Vercel's Python runtime looks for automatically.
"""
import sys
import os

# Add the root project directory to Python's module search path
# so we can import 'app' from app.py (which is one folder above /api)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app

# Vercel's Python runtime needs a variable named 'app' at module level
app = create_app()
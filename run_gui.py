#!/usr/bin/env python3
"""
Simple launcher for the AI Travel Route Planner GUI
"""

import sys
import os

# Add current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from route_planner_gui import main
    print("🚗 Starting AI Travel Route Planner GUI...")
    main()
except ImportError as e:
    print(f"❌ Error importing required modules: {e}")
    print("Please make sure all dependencies are installed:")
    print("pip install -r requirements.txt")
except Exception as e:
    print(f"❌ Error starting GUI: {e}")
    print("Please check that all files are present and dependencies are installed.")

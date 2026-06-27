"""
main.py
========
Entry point for Smart AI Assistant.
Run:  python main.py

Author : Smart AI Assistant Project
"""

import sys
import os

# Ensure the project root is on sys.path so `src` imports resolve
sys.path.insert(0, os.path.dirname(__file__))

from src.gui_manager import GUIManager


def main():
    """Launch the Smart AI Assistant application."""
    print("=" * 55)
    print("   🤖  Smart AI Assistant — Starting up…")
    print("=" * 55)
    GUIManager()   # blocks until the window is closed


if __name__ == "__main__":
    main()

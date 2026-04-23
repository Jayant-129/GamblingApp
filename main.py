"""
main.py — Gambling App Entry Point

On startup:
  1. Runs the SchemaInitializer to create the database and all 13 tables.
  2. Launches the interactive CLI menu.
"""

import sys
import os

# Add project root to path so all modules resolve correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from colorama import init as colorama_init
from database.schema_initializer import SchemaInitializer
from ui.menu import InteractiveMenu


def main():
    colorama_init(autoreset=True)

    # ── Step 1: Initialize database schema ──────────────────────────────
    try:
        initializer = SchemaInitializer()
        initializer.initialize()
    except Exception as e:
        print(f"\n[FATAL] Database initialization failed: {e}")
        print("  Please check your MySQL credentials in the .env file.")
        print("  Copy .env.example → .env and update the values.\n")
        sys.exit(1)

    # ── Step 2: Launch interactive menu ─────────────────────────────────
    menu = InteractiveMenu()
    menu.run()


if __name__ == "__main__":
    main()

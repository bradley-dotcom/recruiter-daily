#!/usr/bin/env python3
"""
Recruiter Daily Newsletter
Searches the web, synthesizes with Claude, publishes to GitHub Pages.
"""

import os
import sys
from dotenv import load_dotenv
from generate import gather_research, generate_newsletter
from html_publisher import publish

load_dotenv()

REQUIRED_ENV = ["ANTHROPIC_API_KEY", "TAVILY_API_KEY"]


def check_env():
    missing = [k for k in REQUIRED_ENV if not os.environ.get(k)]
    if missing:
        print(f"❌ Missing env vars: {', '.join(missing)}")
        print("   Copy .env.example to .env and fill in the values.")
        sys.exit(1)


def run():
    check_env()

    research = gather_research()
    newsletter_md = generate_newsletter(research)
    issue_path = publish(newsletter_md)

    print(f"\n🗞️  Today's issue is live → docs/{issue_path}\n")
    return issue_path


if __name__ == "__main__":
    run()

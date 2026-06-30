#!/usr/bin/env python3
"""Create a new blog post with default front matter."""

import argparse
from datetime import date
from pathlib import Path

from scripts.blog_utils import format_front_matter, resolve_paths


def main():
    parser = argparse.ArgumentParser(description="Create a new Hugo blog post.")
    parser.add_argument("title", help="Title of the new blog post")
    parser.add_argument("--tags", nargs="+", default=None, help="Tags for the post (default: blog, aceblog)")
    parser.add_argument("--draft", action="store_true", help="Mark the post as a draft")
    parser.add_argument("--date", default=None, help="Post date in YYYY-MM-DD format (default: today)")
    parser.add_argument("--posts-dir", default=None, help="Path to the posts directory")
    args = parser.parse_args()

    paths = resolve_paths(posts_dir=args.posts_dir)
    posts_dir = paths["posts_dir"]
    posts_dir.mkdir(parents=True, exist_ok=True)

    post_date = args.date or date.today().isoformat()
    front_matter = format_front_matter(args.title, post_date, args.draft, args.tags)

    filename = f"{args.title}.md"
    filepath = posts_dir / filename

    if filepath.exists():
        print(f"Error: {filepath} already exists.")
        return

    filepath.write_text(front_matter)
    print(f"Created: {filepath}")


if __name__ == "__main__":
    main()

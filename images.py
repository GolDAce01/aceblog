#!/usr/bin/env python3
"""Process markdown files to convert Obsidian image links to Hugo-compatible format."""

import argparse

from scripts.blog_utils import (
    find_markdown_files,
    process_markdown_file,
    resolve_paths,
)


def main():
    parser = argparse.ArgumentParser(
        description="Convert Obsidian image links in markdown files to Hugo format."
    )
    parser.add_argument("--posts-dir", help="Path to the markdown posts directory")
    parser.add_argument("--attachments-dir", help="Path to the Obsidian attachments directory")
    parser.add_argument("--static-images-dir", help="Path to the Hugo static/images directory")
    args = parser.parse_args()

    paths = resolve_paths(args.posts_dir, args.attachments_dir, args.static_images_dir)

    md_files = find_markdown_files(paths["posts_dir"])
    if not md_files:
        print(f"No markdown files found in {paths['posts_dir']}")
        return

    for filepath in md_files:
        result = process_markdown_file(
            filepath, paths["attachments_dir"], paths["static_images_dir"]
        )
        if result["images_found"]:
            print(f"Processed {result['file']}:")
            print(f"  Found: {result['images_found']}")
            print(f"  Copied: {result['images_copied']}")
        else:
            print(f"Skipped {result['file']}: no Obsidian image links")

    print("\nDone.")


if __name__ == "__main__":
    main()

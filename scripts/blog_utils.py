import os
import re
import shutil
from pathlib import Path

OBSIDIAN_IMAGE_PATTERN = re.compile(r'\[\[([^]]*\.png)\]\]')

FRONT_MATTER_TEMPLATE = """\
---
title: {title}
date: {date}
draft: {draft}
tags:
{tags}
---
"""


def get_project_root():
    return Path(__file__).resolve().parent.parent


def resolve_paths(posts_dir=None, attachments_dir=None, static_images_dir=None):
    root = get_project_root()
    return {
        "posts_dir": Path(posts_dir) if posts_dir else root / "content" / "posts" / "posts",
        "attachments_dir": Path(attachments_dir) if attachments_dir else root / "attachments",
        "static_images_dir": Path(static_images_dir) if static_images_dir else root / "static" / "images",
    }


def find_markdown_files(directory):
    directory = Path(directory)
    return sorted(directory.glob("*.md"))


def find_obsidian_images(content):
    return OBSIDIAN_IMAGE_PATTERN.findall(content)


def convert_obsidian_link_to_markdown(image_name):
    encoded = image_name.replace(" ", "%20")
    return f"![{image_name}](/images/{encoded})"


def replace_obsidian_links(content):
    images = find_obsidian_images(content)
    for image in images:
        markdown_image = convert_obsidian_link_to_markdown(image)
        content = content.replace(f"[[{image}]]", markdown_image)
    return content, images


def copy_image(image_name, attachments_dir, static_images_dir):
    source = Path(attachments_dir) / image_name
    dest_dir = Path(static_images_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    if source.exists():
        shutil.copy(source, dest_dir)
        return True
    return False


def process_markdown_file(filepath, attachments_dir, static_images_dir):
    filepath = Path(filepath)
    content = filepath.read_text()
    updated_content, images = replace_obsidian_links(content)

    copied = []
    for image in images:
        if copy_image(image, attachments_dir, static_images_dir):
            copied.append(image)

    if updated_content != content:
        filepath.write_text(updated_content)

    return {"file": str(filepath), "images_found": images, "images_copied": copied}


def format_front_matter(title, date, draft=False, tags=None):
    if tags is None:
        tags = ["blog", "aceblog"]
    tags_str = "\n".join(f"  - {tag}" for tag in tags)
    draft_str = "true" if draft else "false"
    return FRONT_MATTER_TEMPLATE.format(
        title=title, date=date, draft=draft_str, tags=tags_str
    )

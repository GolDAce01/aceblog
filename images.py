import os
import re
import shutil
import argparse

def resolve_and_validate_path(base_dir, filename):
    """Resolve the full path and ensure it stays within base_dir."""
    full_path = os.path.realpath(os.path.join(base_dir, filename))
    base_dir_real = os.path.realpath(base_dir)
    if not full_path.startswith(base_dir_real + os.sep) and full_path != base_dir_real:
        raise ValueError(f"Path traversal blocked: {filename!r} escapes {base_dir!r}")
    return full_path

def process_posts(posts_dir, attachments_dir, static_images_dir):
    if not os.path.isdir(posts_dir):
        raise FileNotFoundError(f"Posts directory not found: {posts_dir}")

    for filename in os.listdir(posts_dir):
        if not filename.endswith(".md"):
            continue

        filepath = os.path.join(posts_dir, filename)

        with open(filepath, "r") as file:
            content = file.read()

        images = re.findall(r'\[\[([^]]*\.png)\]\]', content)

        for image in images:
            markdown_image = f"![Image Description](/images/{image.replace(' ', '%20')})"
            content = content.replace(f"[[{image}]]", markdown_image)

            image_source = resolve_and_validate_path(attachments_dir, image)
            if os.path.exists(image_source):
                shutil.copy(image_source, static_images_dir)

        with open(filepath, "w") as file:
            file.write(content)

    print("Markdown files processed and images copied successfully.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process Hugo blog post images.")
    parser.add_argument("--posts-dir", default="content/posts/posts",
                        help="Path to the posts directory (default: content/posts/posts)")
    parser.add_argument("--attachments-dir", required=True,
                        help="Path to the source attachments directory")
    parser.add_argument("--static-images-dir", default="static/images",
                        help="Path to the Hugo static images directory (default: static/images)")
    args = parser.parse_args()

    process_posts(args.posts_dir, args.attachments_dir, args.static_images_dir)

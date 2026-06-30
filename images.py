import logging
import os
import re
import shutil
import sys

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Paths — resolve relative to the repo root so the script works from any machine.
REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
POSTS_DIR = os.path.join(REPO_ROOT, "content", "posts", "posts")
ATTACHMENTS_DIR = os.environ.get(
    "ACEBLOG_ATTACHMENTS_DIR",
    os.path.join(REPO_ROOT, "attachments"),
)
STATIC_IMAGES_DIR = os.path.join(REPO_ROOT, "static", "images")


def validate_directories():
    """Ensure required directories exist before processing."""
    errors = []

    if not os.path.isdir(POSTS_DIR):
        errors.append(f"Posts directory does not exist: {POSTS_DIR}")

    if not os.path.isdir(ATTACHMENTS_DIR):
        logger.warning(
            "Attachments directory does not exist: %s — "
            "image copies will be skipped. Set ACEBLOG_ATTACHMENTS_DIR to override.",
            ATTACHMENTS_DIR,
        )

    if not os.path.isdir(STATIC_IMAGES_DIR):
        errors.append(f"Static images directory does not exist: {STATIC_IMAGES_DIR}")

    if errors:
        for err in errors:
            logger.error(err)
        raise FileNotFoundError(
            "Required directories are missing. See errors above."
        )


def process_markdown_files():
    """Process markdown files: rewrite image links and copy images."""
    validate_directories()

    md_files = [f for f in os.listdir(POSTS_DIR) if f.endswith(".md")]
    if not md_files:
        logger.warning("No markdown files found in %s", POSTS_DIR)
        return

    files_processed = 0
    images_copied = 0
    images_skipped = 0

    for filename in md_files:
        filepath = os.path.join(POSTS_DIR, filename)

        try:
            with open(filepath, "r", encoding="utf-8") as file:
                content = file.read()
        except OSError as exc:
            logger.error("Failed to read %s: %s", filepath, exc)
            continue

        # Find all image links in the format [[some image.png]]
        images = re.findall(r'\[\[([^]]*\.png)\]\]', content)

        for image in images:
            markdown_image = f"![Image Description](/images/{image.replace(' ', '%20')})"
            content = content.replace(f"[[{image}]]", markdown_image)

            image_source = os.path.join(ATTACHMENTS_DIR, image)
            if not os.path.exists(image_source):
                logger.warning(
                    "Image not found, skipping copy: %s", image_source,
                )
                images_skipped += 1
                continue

            try:
                shutil.copy(image_source, STATIC_IMAGES_DIR)
                images_copied += 1
            except OSError as exc:
                logger.error(
                    "Failed to copy %s to %s: %s",
                    image_source, STATIC_IMAGES_DIR, exc,
                )
                images_skipped += 1

        try:
            with open(filepath, "w", encoding="utf-8") as file:
                file.write(content)
        except OSError as exc:
            logger.error("Failed to write %s: %s", filepath, exc)
            continue

        files_processed += 1

    logger.info(
        "Done — %d file(s) processed, %d image(s) copied, %d image(s) skipped.",
        files_processed, images_copied, images_skipped,
    )


if __name__ == "__main__":
    try:
        process_markdown_files()
    except FileNotFoundError as exc:
        logger.error("%s", exc)
        sys.exit(1)
    except Exception as exc:
        logger.error("Unexpected error: %s", exc)
        sys.exit(1)

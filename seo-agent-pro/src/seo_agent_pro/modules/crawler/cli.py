"""Command-line entry point for the website crawler."""

import argparse

from .crawler import CrawlConfig, WebsiteCrawler
from .storage import write_crawl_json


# Build the small command-line interface used by the installed crawler command.
def build_parser() -> argparse.ArgumentParser:
    """Create and return the crawler command-line argument parser."""
    parser = argparse.ArgumentParser(description="Crawl one website and save collected page data as JSON.")
    parser.add_argument("start_url", help="First http:// or https:// URL to crawl.")
    parser.add_argument("--output", default="crawl-results.json", help="JSON output file path.")
    parser.add_argument("--max-pages", type=int, default=100, help="Maximum allowed pages to crawl.")
    parser.add_argument("--timeout", type=float, default=10.0, help="HTTP timeout in seconds.")
    return parser


# Run a crawl from command-line values and print the saved file location.
def main() -> None:
    """Execute the website crawler command."""
    arguments = build_parser().parse_args()
    config = CrawlConfig(max_pages=arguments.max_pages, timeout_seconds=arguments.timeout)
    pages = WebsiteCrawler(config).crawl(arguments.start_url)
    output_file = write_crawl_json(pages, arguments.output)
    print(f"Saved {len(pages)} crawled page record(s) to {output_file}")


if __name__ == "__main__":
    main()
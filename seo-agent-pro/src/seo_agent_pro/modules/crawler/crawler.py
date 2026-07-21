"""Same-domain website crawling and page-information collection."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Iterable
from urllib.parse import urldefrag, urljoin, urlparse, urlunparse

import requests
from bs4 import BeautifulSoup

from .models import ImageData, PageData
from .robots import RobotsPolicy


@dataclass(frozen=True)
class CrawlConfig:
    """Settings that limit and identify a crawl."""

    max_pages: int = 100
    timeout_seconds: float = 10.0
    user_agent: str = "SEO-Agent-Pro-Crawler/0.1"


class WebsiteCrawler:
    """Crawls permitted pages on one hostname and collects raw page facts."""

    # Create one reusable HTTP session for the crawl.
    def __init__(self, config: CrawlConfig | None = None) -> None:
        """Prepare a crawler with safe, beginner-friendly default limits."""
        self.config = config or CrawlConfig()
        if self.config.max_pages < 1:
            raise ValueError("max_pages must be at least 1")
        self._session = requests.Session()
        self._session.headers.update({"User-Agent": self.config.user_agent})

    # Crawl a starting URL and return the raw data collected for each fetched page.
    def crawl(self, start_url: str) -> list[PageData]:
        """Crawl allowed same-domain pages up to the configured page limit."""
        normalized_start_url = self._normalize_url(start_url, start_url)
        if normalized_start_url is None:
            raise ValueError("start_url must be a valid http or https URL")

        start_host = urlparse(normalized_start_url).hostname
        if start_host is None:
            raise ValueError("start_url must include a hostname")

        robots_policy = RobotsPolicy(self._session, self.config.user_agent)
        robots_policy.load(normalized_start_url, self.config.timeout_seconds)
        pending_urls: deque[str] = deque([normalized_start_url])
        visited_urls: set[str] = set()
        collected_pages: list[PageData] = []

        while pending_urls and len(collected_pages) < self.config.max_pages:
            current_url = pending_urls.popleft()
            if current_url in visited_urls:
                continue
            visited_urls.add(current_url)

            if not robots_policy.can_fetch(current_url):
                continue

            page, discovered_internal_links = self._fetch_and_collect(current_url, start_host)
            collected_pages.append(page)

            for link in discovered_internal_links:
                if link not in visited_urls:
                    pending_urls.append(link)

        return collected_pages

    # Fetch one URL and turn its HTML into a PageData record plus crawl candidates.
    def _fetch_and_collect(self, url: str, start_host: str) -> tuple[PageData, list[str]]:
        """Request one page without following it onto another hostname."""
        try:
            response = self._session.get(url, timeout=self.config.timeout_seconds, allow_redirects=True)
            final_host = urlparse(response.url).hostname
            if final_host != start_host:
                return PageData(url=url, status_code=response.status_code, error="Redirected outside the starting domain."), []
            return self._parse_response(response, start_host), self._internal_links_from_response(response, start_host)
        except requests.RequestException as error:
            return PageData(url=url, status_code=None, error=str(error)), []

    # Extract every requested page field from the response HTML.
    def _parse_response(self, response: requests.Response, start_host: str) -> PageData:
        """Build a raw page record from an HTTP response."""
        soup = BeautifulSoup(response.text, "html.parser")
        internal_links, external_links = self._extract_links(soup, response.url, start_host)
        images = self._extract_images(soup, response.url)
        return PageData(
            url=response.url,
            status_code=response.status_code,
            page_title=self._first_text(soup.find("title")),
            meta_description=self._meta_content(soup, "description"),
            h1=self._all_text(soup.find_all("h1")),
            h2=self._all_text(soup.find_all("h2")),
            canonical_url=self._canonical_url(soup, response.url),
            robots_meta_tag=self._meta_content(soup, "robots"),
            images=images,
            internal_links=internal_links,
            external_links=external_links,
        )

    # Reparse links after fetching so the crawl queue only receives internal URLs.
    def _internal_links_from_response(self, response: requests.Response, start_host: str) -> list[str]:
        """Return internal links that are eligible to be placed in the crawl queue."""
        soup = BeautifulSoup(response.text, "html.parser")
        internal_links, _ = self._extract_links(soup, response.url, start_host)
        return internal_links

    # Split anchor links into same-host and other-host lists with duplicate URLs removed.
    def _extract_links(self, soup: BeautifulSoup, page_url: str, start_host: str) -> tuple[list[str], list[str]]:
        """Collect absolute internal and external links found in anchor tags."""
        internal_links: list[str] = []
        external_links: list[str] = []
        seen_internal: set[str] = set()
        seen_external: set[str] = set()

        for anchor in soup.find_all("a", href=True):
            normalized_url = self._normalize_url(anchor["href"], page_url)
            if normalized_url is None:
                continue
            if urlparse(normalized_url).hostname == start_host:
                if normalized_url not in seen_internal:
                    seen_internal.add(normalized_url)
                    internal_links.append(normalized_url)
            elif normalized_url not in seen_external:
                seen_external.add(normalized_url)
                external_links.append(normalized_url)

        return internal_links, external_links

    # Collect image locations and alt text without judging image quality.
    def _extract_images(self, soup: BeautifulSoup, page_url: str) -> list[ImageData]:
        """Return image source URLs and their available alt text."""
        images: list[ImageData] = []
        for image in soup.find_all("img"):
            source = image.get("src")
            if not source:
                continue
            normalized_source = self._normalize_url(source, page_url)
            if normalized_source:
                images.append(ImageData(src=normalized_source, alt_text=image.get("alt", "")))
        return images

    # Convert a relative or absolute link into an absolute HTTP(S) URL without fragments.
    def _normalize_url(self, candidate_url: str, base_url: str) -> str | None:
        """Return a crawlable URL, or None for mailto, javascript, fragments, and invalid links."""
        absolute_url = urldefrag(urljoin(base_url, candidate_url.strip()))[0]
        parsed_url = urlparse(absolute_url)
        if parsed_url.scheme not in {"http", "https"} or not parsed_url.hostname:
            return None
        path = parsed_url.path or "/"
        return urlunparse((parsed_url.scheme, parsed_url.netloc, path, "", parsed_url.query, ""))

    # Read the visible text from one optional BeautifulSoup element.
    def _first_text(self, element: object) -> str | None:
        """Return stripped element text, or None when the element is absent or blank."""
        if element is None:
            return None
        text = element.get_text(" ", strip=True)  # type: ignore[union-attr]
        return text or None

    # Read visible text from a list of BeautifulSoup heading elements.
    def _all_text(self, elements: Iterable[object]) -> list[str]:
        """Return non-empty text values from a collection of HTML elements."""
        values: list[str] = []
        for element in elements:
            text = element.get_text(" ", strip=True)  # type: ignore[union-attr]
            if text:
                values.append(text)
        return values

    # Read the content value of a named meta tag, case-insensitively.
    def _meta_content(self, soup: BeautifulSoup, meta_name: str) -> str | None:
        """Return the first matching meta content value, or None when absent."""
        for meta_tag in soup.find_all("meta"):
            name = meta_tag.get("name", "")
            if isinstance(name, str) and name.lower() == meta_name:
                content = meta_tag.get("content")
                return content.strip() if isinstance(content, str) and content.strip() else None
        return None

    # Read the first canonical link and resolve it against the current page URL.
    def _canonical_url(self, soup: BeautifulSoup, page_url: str) -> str | None:
        """Return the first canonical URL declared by the page, when present."""
        canonical_tag = soup.find("link", rel=lambda value: value and "canonical" in value)
        if canonical_tag is None:
            return None
        href = canonical_tag.get("href")
        return self._normalize_url(href, page_url) if isinstance(href, str) else None
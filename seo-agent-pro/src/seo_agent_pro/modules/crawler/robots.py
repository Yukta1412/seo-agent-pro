"""robots.txt retrieval and permission checks."""

from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

import requests


class RobotsPolicy:
    """Loads robots.txt once and checks whether a URL may be fetched."""

    # Keep the session and user agent together so robots.txt uses the crawler identity.
    def __init__(self, session: requests.Session, user_agent: str) -> None:
        """Create an unloaded robots policy."""
        self._session = session
        self._user_agent = user_agent
        self._parser = RobotFileParser()
        self._loaded = False

    # Retrieve and parse robots.txt from the site that is about to be crawled.
    def load(self, start_url: str, timeout_seconds: float) -> None:
        """Load robots.txt; fail closed if it cannot be retrieved safely."""
        robots_url = urljoin(start_url, "/robots.txt")
        self._parser.set_url(robots_url)
        try:
            response = self._session.get(robots_url, timeout=timeout_seconds)
            if response.status_code == 404:
                # A missing robots.txt means there are no declared restrictions.
                self._parser.parse([])
            elif response.ok:
                self._parser.parse(response.text.splitlines())
            else:
                # An unavailable policy should not be treated as permission to crawl.
                self._parser.disallow_all = True
        except requests.RequestException:
            # Do not crawl when the crawler cannot confirm the site's robot rules.
            self._parser.disallow_all = True
        self._loaded = True

    # Ask the parsed robots policy whether the crawler may request one URL.
    def can_fetch(self, url: str) -> bool:
        """Return True only when robots.txt allows this crawler's user agent."""
        if not self._loaded:
            return False
        return self._parser.can_fetch(self._user_agent, url)
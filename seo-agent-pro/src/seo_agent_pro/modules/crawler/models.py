"""Data models returned by the website crawler."""

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class ImageData:
    """Stores one image URL and its alt text."""

    src: str
    alt_text: str


@dataclass
class PageData:
    """Stores raw information collected from one crawled page."""

    url: str
    status_code: int | None
    page_title: str | None = None
    meta_description: str | None = None
    h1: list[str] = field(default_factory=list)
    h2: list[str] = field(default_factory=list)
    canonical_url: str | None = None
    robots_meta_tag: str | None = None
    images: list[ImageData] = field(default_factory=list)
    internal_links: list[str] = field(default_factory=list)
    external_links: list[str] = field(default_factory=list)
    error: str | None = None

    # Convert the nested dataclass data into ordinary JSON-safe dictionaries.
    def to_dict(self) -> dict[str, Any]:
        """Return this page record in a shape that json can write directly."""
        return asdict(self)
# SEO Agent Pro

SEO Agent Pro is an open-source foundation for an AI-powered SEO auditing application. It is designed to grow into a modular platform for website crawling, technical and on-page audits, Google data analysis, competitor research, AI Search (GEO), EEAT, internal links, schema validation, reports, and WordPress recommendations.

> The website crawler is implemented. Other SEO capabilities remain architecture and documentation only.

## Architecture at a glance

- `src/seo_agent_pro/api/` — future public entry points.
- `src/seo_agent_pro/application/` — coordinates product use cases.
- `src/seo_agent_pro/domain/` — shared SEO concepts and contracts.
- `src/seo_agent_pro/infrastructure/` — external-service adapters.
- `src/seo_agent_pro/modules/` — independently owned SEO capabilities.
- `src/seo_agent_pro/templates/` — report layouts and presentation assets.

Read the [complete architecture guide](docs/architecture/project-architecture.md) for the purpose, contents, and communication path of every folder.

## Key rule

Each folder under `modules/` owns one SEO capability. Modules communicate through the `application/` layer rather than directly with one another. This is simple to understand now and remains manageable as the project grows.

## Getting started

1. Read the [architecture guide](docs/architecture/project-architecture.md).
2. Read the [product roadmap](docs/roadmap.md).
3. Read the [website crawler guide](docs/guides/website-crawler.md) for the implemented crawler.
4. Review the [license recommendation](LICENSE.md) before publishing.

The crawler can be installed and used now; see the website crawler guide.

## License recommendation

The recommended initial license is the [MIT License](LICENSE.md). Replace the recommendation with the official MIT text and correct copyright holder before the first public release.

## Status

Early implementation — website crawling and JSON collection only.
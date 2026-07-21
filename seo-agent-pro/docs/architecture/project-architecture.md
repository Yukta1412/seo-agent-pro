# Modular architecture

SEO Agent Pro uses a simple modular structure: each SEO capability owns its business rules, while a small set of shared layers handles delivery, coordination, and outside services. Modules may use shared services, but modules should not depend directly on one another. They communicate through the `application/` layer using clear input and result objects.

This keeps a new feature easy to find and lets contributors improve one audit area without accidentally changing another.

## Top-level folders

| Folder | Why it exists | What belongs inside | How it communicates |
| --- | --- | --- | --- |
| `src/` | Holds source code separately from project files. | The `seo_agent_pro` application package. | It is exercised by `tests/` and configured by `configs/`. |
| `tests/` | Keeps automated checks separate from the application. | Unit tests, integration tests, and safe sample fixtures. | Calls public module and application interfaces; never contains production logic. |
| `docs/` | Stores contributor and product documentation. | Architecture notes, setup guides, decisions, and user guides. | Explains the structure used by every other folder. |
| `configs/` | Holds shareable, non-secret configuration. | Defaults and example connection settings. | The API/application layers read validated settings; never store credentials here. |
| `data/` | Provides a local workspace for imported and transformed data. | Raw local imports, processed data, and non-sensitive samples. | Connectors write local development data here; reports and modules read only the data they need. |
| `reports/` | Separates generated audit outputs from source code. | Local HTML, PDF, and export files. | The reporting module creates these outputs. |
| `scripts/` | Keeps repeatable developer maintenance tasks out of the product package. | Future release, cleanup, and development helpers. | May call documented application commands; should not contain business rules. |
| `notebooks/` | Gives researchers a safe place for experiments. | Exploratory analysis notebooks and prototypes. | May use sample data and public application interfaces; successful ideas move into a module. |
| `.github/` | Stores GitHub-specific collaboration setup. | Issue templates, pull-request templates, and CI workflows. | Supports contributors and validates the repository through GitHub. |
| `work/` | Is a disposable local scratch area. | Temporary debugging or development files. | It is ignored by Git and should not be used by the application. |

## Application package folders

| Folder | Why it exists | What belongs inside | How it communicates |
| --- | --- | --- | --- |
| `src/seo_agent_pro/api/` | Provides the future public entry points. | HTTP routes, command-line entry points, request validation, and response formatting. | Sends validated requests to `application/`; does not implement SEO rules itself. |
| `src/seo_agent_pro/application/` | Coordinates user-facing tasks as use cases. | Audit orchestration, job flows, permissions checks, and input/result contracts. | Calls one or more `modules/` and approved `infrastructure/` services; returns results to `api/`. |
| `src/seo_agent_pro/domain/` | Holds business concepts shared across features. | Shared audit entities, findings, severity levels, and common interfaces. | Is used by `application/` and `modules/`; it must not depend on web frameworks or vendor SDKs. |
| `src/seo_agent_pro/infrastructure/` | Isolates technical details that talk to the outside world. | Database, file storage, task queue, caching, and third-party service adapters. | Implements interfaces expected by `application/` or `domain/`; modules access outside systems through these adapters. |
| `src/seo_agent_pro/modules/` | Groups independent SEO capabilities by responsibility. | One subfolder for each product feature and its feature-specific rules. | Modules receive work from `application/`, use `domain/` and `shared/`, and return structured results. They do not call sibling modules directly. |
| `src/seo_agent_pro/shared/` | Prevents safe, genuinely common utilities from being copied. | Logging helpers, error types, small formatting helpers, and cross-cutting constants. | May be used by every package; it must stay small and cannot own SEO feature logic. |
| `src/seo_agent_pro/templates/` | Keeps report presentation assets separate from report logic. | HTML layouts, PDF styling assets, and reusable report fragments. | The `reporting` module fills templates with structured audit results. |

## SEO module folders

| Folder | Why it exists | What belongs inside | How it communicates |
| --- | --- | --- | --- |
| `modules/crawler/` | Owns website discovery and crawl results. | Crawl settings, URL discovery rules, page fetch abstractions, and crawl result models. | Receives crawl jobs from `application/`; supplies normalized page data to other use cases through contracts. |
| `modules/technical_audit/` | Owns technical SEO checks. | Rules and findings for status codes, metadata, indexability, performance inputs, and site health. | Consumes normalized crawl data and returns findings to `application/` and `reporting`. |
| `modules/on_page/` | Owns page-level content and optimization checks. | Title, heading, content, and page-quality analysis rules. | Consumes page data from crawl contracts and returns page findings through `application/`. |
| `modules/search_console/` | Owns Google Search Console imports and analysis. | Import contracts, metric normalization, trend analysis, and opportunity findings. | Uses a Search Console adapter in `infrastructure/`; returns standardized findings to `application/`. |
| `modules/ga4/` | Owns Google Analytics 4 imports and analysis. | Analytics metric contracts, segment analysis, and traffic findings. | Uses GA4 adapters in `infrastructure/`; sends results to `application/` and `reporting`. |
| `modules/competitors/` | Owns competitor comparison work. | Competitor inputs, comparison criteria, and gap findings. | Receives approved source data via `application/`; returns comparisons without reaching into other modules. |
| `modules/geo/` | Owns AI Search / generative-engine optimization checks. | AI-search readiness rules, content signals, and recommendations. | Consumes page and entity data through shared contracts; returns findings to `application/`. |
| `modules/eeat/` | Owns Experience, Expertise, Authoritativeness, and Trust analysis. | Evidence signals, assessment rules, and improvement recommendations. | Consumes page and site data through contracts; returns transparent findings to `reporting` via `application/`. |
| `modules/internal_links/` | Owns internal linking analysis. | Link graph models, orphan-page checks, anchor-text signals, and link recommendations. | Consumes crawl link data and returns structured findings to `application/`. |
| `modules/schema/` | Owns structured-data validation. | Schema extraction, validation rules, and markup findings. | Consumes page markup from crawl contracts; returns validation results to `application/`. |
| `modules/reporting/` | Turns approved results into professional reports. | Report models, section assembly, export orchestration, and delivery contracts. | Receives normalized findings from `application/`, fills `templates/`, and writes through `infrastructure/` to `reports/`. |
| `modules/wordpress/` | Owns WordPress-specific recommendations. | Mapping rules, plugin-safe guidance, and WordPress-oriented recommendation models. | Consumes generic audit findings from `application/` and returns WordPress guidance; it does not directly modify websites. |

## Supporting subfolders

| Folder | Why it exists | What belongs inside | How it communicates |
| --- | --- | --- | --- |
| `templates/html/` | Separates browser-ready report layouts. | Base layouts, report sections, and styles for HTML exports. | Filled by `modules/reporting/`. |
| `templates/pdf/` | Separates print-oriented report assets. | PDF layouts, print styles, and static report assets. | Filled by `modules/reporting/`. |
| `tests/unit/` | Tests small rules in isolation. | Focused tests for domain and individual module behavior. | Calls one component at a time, usually without network or storage. |
| `tests/integration/` | Tests important connections between components. | Tests for application flows, adapters, and report generation paths. | Uses safe test doubles or approved test services to exercise multiple layers. |
| `tests/fixtures/` | Keeps reusable safe test inputs together. | Small crawl samples, sanitized exports, and expected report fragments. | Read by unit and integration tests only. |
| `docs/architecture/` | Holds deeper technical decisions. | Architecture decision records, diagrams, and module contracts. | Documents boundaries used by `src/`. |
| `docs/guides/` | Holds beginner-friendly how-to material. | Setup, contribution, and future user guides. | Explains use of the repository and application. |
| `configs/examples/` | Prevents real settings from being copied into version control. | Clearly named configuration examples with placeholders. | Contributors copy them into local, ignored configuration before running the application. |
| `data/raw/` | Preserves original local inputs. | Search Console exports, GA4 exports, or crawl inputs during development. | Read by import adapters; never edited in place. |
| `data/processed/` | Holds local derived data. | Cleaned, normalized, or cached local development data. | Produced by application flows and read by analysis modules when appropriate. |
| `data/samples/` | Supplies safe committed examples. | Tiny anonymized datasets used in documentation and tests. | Used by tests, guides, and local demonstrations. |

## Simple communication flow

`api → application → modules → domain/shared/infrastructure → application → reporting → templates/output`

External services such as Google APIs, storage, and databases live behind `infrastructure/`. This lets the SEO modules focus on their own rules and keeps vendor changes contained.
# Project structure guide

The project has been redesigned around modular SEO capabilities. The authoritative explanation of every folder, its intended contents, and how it communicates with the rest of the project is in the [modular architecture guide](architecture/project-architecture.md).

For a new contributor, start with these boundaries:

- Put future user entry points in `src/seo_agent_pro/api/`.
- Put coordination workflows in `src/seo_agent_pro/application/`.
- Put shared SEO concepts in `src/seo_agent_pro/domain/`.
- Put each SEO feature in its own `src/seo_agent_pro/modules/<feature>/` folder.
- Keep external systems behind `src/seo_agent_pro/infrastructure/`.
- Keep generated files and private data out of Git.
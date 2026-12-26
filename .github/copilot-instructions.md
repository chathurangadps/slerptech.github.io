# SLERPTECH static website

This repository is a static, multi-page GitHub Pages site hosted from the repository root. The existing production deployment uses the main branch. Keep changes on a feature branch and open a pull request for review before publishing.

## Architecture
- `index.html`: homepage and inquiry form; keep the existing API integration intact unless explicitly asked to change it.
- `services/`: indexable service directory and individual service pages.
- `solutions/`: solution landing pages.
- `resources/`: indexable directory and technical guides.
- `styles.css`: shared design system and responsive page styles.
- `navigation.js`: responsive menu, supports both fragment and normal page links.
- `entrance.js`: progressive enhancement for homepage entrance motion.
- `sitemap.xml`: list each canonical public content URL; record meaningful content modification dates accurately.
- `robots.txt`, `404.html`, `CNAME`: crawl policy, error page and custom domain mapping.

## Page requirements
- Each public content URL must have a unique title, description, self-referencing canonical and one H1.
- Use static crawlable HTML links, semantic headings, appropriate structured data and accessible navigation.
- Use root-relative paths on nested pages. Reuse the existing brand and styles; do not introduce a framework or a runtime dependency.
- Keep factual service descriptions grounded in actual offerings. Do not publish unapproved client names, sensitive data, fabricated outcomes or claims.
- Do not introduce analytics trackers or identifiers without approval. Do not send inquiry field values to analytics.

## Local preview
Run `python3 -m http.server 8000` in the repository root. Preview the homepage and nested URLs at mobile and desktop widths. Verify metadata, canonical URLs, sitemap coverage, internal links, JSON-LD and inquiry routing. Never send test inquiries to production unless authorized.

## Deployment
Keep `CNAME` and existing GitHub Pages deployment settings intact. Merge to main only after review and explicit approval. After deployment, verify public URLs, sitemap, Google Search Console indexing, and PageSpeed results.

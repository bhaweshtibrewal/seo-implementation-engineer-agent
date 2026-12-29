# The file stack, by tier

Tiers rank files by what they change. A missing Tier 1 item can hide a site. A Tier 3 item is cheap insurance.

## Tier 1: decides whether the site exists in search

| Item | Where | Must be |
|---|---|---|
| robots.txt | each host's own `/robots.txt` | Site open, private paths closed, one `Sitemap:` line |
| sitemap.xml | `/sitemap.xml` (an index past 50,000 URLs) | Only final 200 https URLs on one host. A real `lastmod` per page. |
| Head tags | the `<head>` of each page | A distinct title, a short summary sentence, self canonical, `html lang`, viewport |
| Entity graph | homepage `<head>` | One JSON-LD `@graph`: WebSite, Organization, founder Person, linked by `@id` |
| Server-rendered facts | every public page | Headings, prices, numbers and body text in the first HTML response |
| One host | every variant | `http`, `www` and bare domain redirect permanently (301) to a single https host |
| A real 404 | unknown URLs | Status 404, not a friendly page that returns 200 |

## Tier 2: high value for little work

| Item | Notes |
|---|---|
| IndexNow key file | `/<key>.txt` containing just the key. Read by Bing plus several other engines. Google does not use it. |
| security.txt | Served under `/.well-known/`. Needs a `Contact` line plus an `Expires` date less than a year away (RFC 9116). It builds trust, not rank. |
| Favicon and square logo | Shown next to results. The logo must work on a white background. |
| Open Graph image | 1200 by 630. Shapes every share card. |
| RSS or Atom feed | Only when you publish posts or a changelog. |

## Tier 3: files for AI tools and developers

| Item | Verdict |
|---|---|
| llms.txt | Read mostly by coding agents and developer tools. Major search engines say they do not use it. Worth a short file on docs and API products. Every line must be true. Never write instructions to models. |
| llms-full.txt | The full docs in a single Markdown file, built by the same pipeline as the pages. Docs-heavy products only. |
| Content signals line | Expresses search, AI input and training preference in robots.txt. It enforces nothing. |
| Machine-readable pricing | Build it from the price data behind the pricing page so the two never disagree. |
| Agent or MCP discovery files | Publish only what a current spec defines and only when the endpoint is real. |

## Skip

Meta keywords, `humans.txt`, `ai.txt`, retired plugin manifests, sitemap ping URLs, many sitemaps for a small site
and indexing APIs meant for other content types.

## Discover readiness and indexing from day one

- Add `max-image-preview:large` to the robots meta tag so large previews are allowed.
- Give every article a clean featured image at least 1,200 px wide with no text on it. Check the current feed
  guidance before relying on these numbers.
- A noindex holding page delays search and AI trust signals. Ship indexable from the first deploy unless the owner
  chooses to hide the site. Record that choice with a review date (key `noindex_until`) and remove the noindex on
  that date or ask again.

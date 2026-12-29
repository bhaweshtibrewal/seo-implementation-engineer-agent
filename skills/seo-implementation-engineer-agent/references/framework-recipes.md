# Framework recipes: where files go and how head tags are set

Step 5 of the workflow is where most sites go wrong. The rule everywhere: one self canonical per page, set from that
page's own path, inside `<head>`, in the first HTML response. Never hardcode one canonical in a shared layout.
Check framework docs for your version before you copy a recipe.

## Next.js (App Router)

| Item | Where |
|---|---|
| robots.txt | `app/robots.ts` returning a robots object, or a static `public/robots.txt` (not both) |
| sitemap.xml | `app/sitemap.ts` returning URLs with real `lastModified` dates, or `public/sitemap.xml` |
| llms.txt, IndexNow key | `public/llms.txt`, `public/<key>.txt` |
| security.txt | `public/.well-known/security.txt` |
| Head tags | `export const metadata` or `generateMetadata()` in each `page.tsx`. Set `metadataBase` once in the root layout. |
| Canonical | `alternates: { canonical: '/this-page' }` in each page's metadata, never in the root layout |
| JSON-LD | a JSON-LD script element (type `application/ld+json`) rendered in the homepage component with the entity graph |

Trap: client components that fetch facts after load. Render prices and numbers on the server.

## Astro

| Item | Where |
|---|---|
| Static files | `public/robots.txt`, `public/llms.txt`, `public/<key>.txt`, `public/.well-known/security.txt` |
| sitemap.xml | the official sitemap integration (needs `site` set in `astro.config`), or `src/pages/sitemap.xml.ts` |
| Head tags | a `<head>` in the base layout that takes `title`, `description` and `canonical` as props from each page |
| Canonical | `new URL(Astro.url.pathname, Astro.site)` passed per page. Check trailing slash settings match the sitemap. |
| JSON-LD | a JSON-LD script element (type `application/ld+json`) on the homepage, filled with `set:html={JSON.stringify(graph)}` |

## SvelteKit

| Item | Where |
|---|---|
| Static files | `static/robots.txt`, `static/llms.txt`, `static/<key>.txt`, `static/.well-known/security.txt` |
| sitemap.xml | `src/routes/sitemap.xml/+server.ts` returning XML with the right content type |
| Head tags | `<svelte:head>` in each `+page.svelte` with title, description and canonical |
| Canonical | built from `$page.url.pathname` and the configured origin |
| Server HTML | keep server rendering on, or set `export const prerender = true` for static pages |

## Plain static site

| Item | Where |
|---|---|
| All files | the web root next to `index.html`; `security.txt` under `.well-known/` |
| Head tags | in each HTML file's `<head>`. Paste the generated `head.html` into the homepage only. |
| Canonical | written by hand per file, or by the build script that makes the pages |

Trap: some static hosts serve `/page` and `/page.html` both with 200. Pick one, redirect the other.

## WordPress

| Item | Where |
|---|---|
| robots.txt | WordPress serves a virtual one. A physical `robots.txt` in the web root replaces it. |
| sitemap.xml | the built-in `wp-sitemap.xml` (WordPress 5.5 and later), or the one an SEO plugin makes. Keep only one. |
| llms.txt, IndexNow key, security.txt | upload to the web root, `security.txt` under `.well-known/` |
| Head tags and canonical | the theme or SEO plugin sets them. Check each template outputs one self canonical. |
| JSON-LD | the SEO plugin's schema settings, or a small site plugin that prints the entity graph on the homepage |

Trap: two plugins both printing canonicals or sitemaps. Audit the raw HTML and keep one source.

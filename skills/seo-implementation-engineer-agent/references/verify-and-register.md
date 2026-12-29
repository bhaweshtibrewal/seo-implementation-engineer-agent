# Verify, register, re-check

## Before it goes live

1. Build the production bundle and serve it locally.
2. Run `audit_site.py http://localhost:<port> --origin https://<real host>`. Sitemap URLs are mapped to the local
   server so sampled pages load.
3. Fix every FAIL. Decide each WARN: fix it or write down why not.
4. View one page with `curl -s <url> | head -60`. Head tags must be in the raw response, not added later by scripts.
5. Paste the homepage HTML into a schema validator and fix any error.

## After deploy

1. Run the audit on the live origin. The goal is 0 FAIL.
2. Read the live `/robots.txt`. It must match what you shipped.
3. Request the homepage through the engine's URL inspection tool.

## Register (a human signs in)

The worker prepares each step and names the exact screen. A person does the sign-in and confirm clicks.

| Engine | Steps |
|---|---|
| Google Search Console | Domain property by DNS TXT record. Submit the sitemap. Inspect about five key pages. |
| Bing Webmaster Tools | Import from Search Console or verify by DNS. Submit the sitemap. |
| IndexNow | Serve the key file, then send changed URLs once at launch and after real updates. Never send unchanged pages on a timer. |

## Monthly

- Search console coverage: indexed pages against sitemap pages. Look at every "excluded" reason.
- Branded and non-branded queries. Watch the brand query first.
- CDN bot logs: are search and AI bots getting 200 or 403?
- Re-run the audit and compare the counts with last month.

## Reading common statuses

| Status | Usual cause | Fix |
|---|---|---|
| Page with redirect | The sitemap lists a URL that redirects | List the final URL |
| Duplicate, Google chose a different canonical | Canonical set in a shared layout, or near-twin pages | One self canonical per page. Merge twins. |
| Crawled, currently not indexed | Thin or duplicate content | Make the page worth indexing or drop it |
| Discovered, not crawled | New site or slow server | Wait, link to it, keep the server fast |

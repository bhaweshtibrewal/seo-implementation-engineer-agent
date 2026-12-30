# Worked example: Company A's launch site

Invented company, invented counts. Company A runs a marketing site at `https://www.example.com` on Astro. Only one
page is indexed after two months.

## 1. Intake

Framework Astro, host a static CDN, private paths `/admin/` and `/drafts/`. Brand facts taken from the About page.
`site.config.json` filled. One question asked: the founder's official profile URL.

## 2. Audit before

`audit_site.py https://www.example.com --md audit.md --json audit.json --pages 10 --summary`

```text
FAIL  home     https://www.example.com/pricing: canonical points at the homepage
FAIL  robots   User-agent * is blocked from /
FAIL  sitemap  sitemap status 404
WARN  pages    https://www.example.com/blog/launch: no meta description
WARN  files    no llms.txt
FAIL 3  WARN 2  PASS 21  NOTE 4
{"FAIL": 3, "NOTE": 4, "PASS": 21, "WARN": 2}
```

## 3. Fix blockers in order

1. robots.txt: a staging file with `Disallow: /` had shipped. Replaced with the generated one.
2. Canonical: the base layout hardcoded the homepage URL. Changed to the per-page recipe in
   `framework-recipes.md`.
3. Sitemap: added the official sitemap integration with `site` set.

## 4. Generate and wire

`build_files.py site.config.json --validate` refused one placeholder logo URL. Fixed, then
`--out seo-files --new-indexnow-key`. Files placed in `public/` per `WHERE-FILES-GO.md`.

## 5. Audit after (live)

```text
FAIL 0  WARN 1  PASS 27  NOTE 4
```

Two more checks run once the sitemap answers. The remaining WARN (one blog post without a description) goes to the content owner with the page URL.

## 6. Hand-back

Before 3 FAIL, after 0 FAIL. Clicks left for a person: Search Console domain verification by DNS TXT, sitemap
submit, Bing import, the first IndexNow send. Answer blocks for the pricing page go to AI Search Strategist Agent.

# Crawler policy and robots.txt

Read this before you change robots.txt or judge a bot result from the audit.

## Four kinds of bots

| Kind | Examples | What blocking costs |
|---|---|---|
| Search crawlers | Googlebot, Bingbot, Applebot, DuckDuckBot | The site drops out of that engine and the AI answers built on it. Never block. |
| AI search | OAI-SearchBot, Claude-SearchBot, PerplexityBot | The assistant can no longer cite the site in answers. Never block. |
| On-demand fetchers | ChatGPT-User, Claude-User, Perplexity-User | The assistant cannot open a page a user asks about. These may not obey robots.txt at all, so the CDN decides. |
| Training | GPTBot, ClaudeBot, CCBot, Google-Extended, Applebot-Extended | Future models learn less about the brand. Search answers are not affected, except that some control tokens also steer grounding. |

Bot names change. Check each vendor's crawler page before you depend on a name.

**Default for a new brand: let everything in.** Training data is one way models learn a brand exists. Choose a training
opt-out only as a deliberate business decision. Keep every search bot and user fetcher allowed even then.

## How robots.txt is read (RFC 9309)

1. A bot looks for groups whose `User-agent` names it. If it finds any, it obeys only those and skips `*`.
   So a named group must repeat every private `Disallow` it still needs.
2. Inside the chosen groups, the rule with the longest matching pattern applies. If an `Allow` and a `Disallow`
   match equally, `Allow` applies.
3. `*` matches any run of characters. `$` anchors the end. Nothing else is a wildcard.
4. One directive per line. Templates squashed onto one line do not parse.
5. `User-agent: *` with `Allow: /` already admits every bot. A group per bot is not needed.
6. robots.txt is a request, not a lock. Real private data needs sign-in. Listing a secret path there only advertises it.
7. Do not block the framework's asset folders, CSS or JS. Search engines render pages with them.
8. An app host (for example `app.example.com`) gets its own robots.txt that disallows everything.

## Teaser or coming-soon mode

Leave hidden pages out of Disallow rules. Redirect them to the teaser instead and let the sitemap carry the teaser alone.
Engines then see the redirect and drop stale URLs. Keep the IndexNow key file reachable.

## The CDN layer

Most cases of "robots.txt looks right, yet bots still fail" start here.

- Some CDNs can prepend their own managed robots.txt rules. Always read the live file from the edge. The audit does.
- Bot protection can answer scripts and even real crawlers with 403, 429 or 503 plus a challenge page. The audit
  reports that as a challenge, not a broken site. Exempt verified bots from the challenge. Exempt these machine paths too:
  `/robots.txt`, `/sitemap*.xml`, `/llms*.txt`, `/.well-known/*`, the IndexNow key file and any feed.
- Some CDN AI-crawler settings judge a mixed-use crawler by its strictest job. A "block training" switch can then
  block a search crawler too. Read your CDN's current docs before you flip one.
- Sending a bot's user agent from your own machine proves nothing. CDNs verify real bots by IP address.
  Confirm access in the CDN's bot logs and in each engine's URL inspection tool.

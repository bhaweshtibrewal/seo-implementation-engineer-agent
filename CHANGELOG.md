# Changelog

All notable changes to SEO Implementation Engineer Agent are listed here. Versions follow semantic versioning.

## v0.4.4

- Fixed: with a sitemap index, the usual form on WordPress, `audit_site.py` read no inner page and did not say so. It reads the sitemaps in the index now, also when they are packed with gzip.
- Fixed: picture addresses in a sitemap were taken for pages, which gave false FAIL lines.
- Fixed: `noindex` was missed in the `X-Robots-Tag` header of an inner page, in a second robots tag, in a `googlebot` tag and when it was written as `none`.
- Fixed: a robots.txt that starts with a byte mark read as open when it blocked everybody. A `Sitemap` line between two bot names also split their group.
- Fixed: a `Sitemap` line inside a comment counted as a real one.
- Fixed: a sitemap address that redirects is named now. So is a page over 3 MB, of which only the first part is read.
- Fixed: `/llms.txt` or `security.txt` passed when the site answered with a web page.
- Fixed: words in scripts other than Latin were counted as zero.
- Fixed: `build_files.py` took `/*` as a private path, which hides the whole site. It also took `/$`, which hides the homepage.
- Fixed: any word but `disallow` under `crawl.training`, such as `block`, was read as allow without a word. Only `allow` and `disallow` pass now.
- Fixed: a date such as `20260101` passed the check and went into the sitemap in a form that is not valid there.
- Fixed: a placeholder on its own line was not found. An llms group without a heading or a link passed `--validate` and then stopped the build half way.

## v0.4.3

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.4.2

- The page has a new title: "SEO Implementation Engineer: everything search engines need, built into your site". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.4.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `seo-implementation-engineer-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
- The audit fetches only the audited origin (redirects too), caps response sizes, escapes quoted site content and labels it untrusted.

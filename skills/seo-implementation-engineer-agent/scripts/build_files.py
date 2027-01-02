#!/usr/bin/env python3
"""Build a site's crawler and entity files from one JSON config.

Python standard library only. It writes into an output folder and never touches the live site.

Examples:
    python3 build_files.py site.config.json --validate        # check the config, write nothing
    python3 build_files.py site.config.json --out seo-files   # write every file

Files written (each path is where the file must be served):
    robots.txt                  crawler policy plus the Sitemap line
    sitemap.xml                 from config "pages", with real per-page lastmod dates
    llms.txt                    llmstxt.org layout: title, summary, link sections
    .well-known/security.txt    the RFC 9116 security contact file
    <key>.txt                   IndexNow key file (only when "indexnow_key" is set or --new-indexnow-key is passed)
    entity-graph.jsonld         one @graph of WebSite, Organization and founder Person
    head.html                   tags for the homepage <head>, ending with the JSON-LD script
    WHERE-FILES-GO.md           where each file goes in common frameworks
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import secrets
import sys
from pathlib import Path

PLACEHOLDER = re.compile(r"\b(TODO|CHANGE[-_ ]?ME|REPLACE[-_ ]?ME|lorem ipsum)\b", re.I)
KEY_OK = re.compile(r"^[A-Za-z0-9-]{8,128}$")
TRAINING_BOTS = ["GPTBot", "ClaudeBot", "CCBot", "Google-Extended", "Applebot-Extended"]


def problems_in(cfg: dict) -> list[str]:
    """Every reason the config is not ready. An empty list means it is ready."""
    out = []
    site, brand, home = cfg.get("site", {}), cfg.get("brand", {}), cfg.get("home", {})
    origin = site.get("base_url", "")
    if not re.match(r"^https://[a-z0-9.-]+$", origin):
        out.append("site.base_url must look like https://www.example.com (no path, no trailing slash)")
    for key in ("name", "description", "logo"):
        if not brand.get(key):
            out.append(f"brand.{key} is required")
    desc = brand.get("description", "")
    if desc and not 50 <= len(desc) <= 170:
        out.append(f"brand.description is {len(desc)} characters; keep it to one sentence of 50 to 170")
    if not home.get("title"):
        out.append("home.title is required")
    for p in site.get("private_paths", []):
        if not p.startswith("/"):
            out.append(f"site.private_paths entry {p!r} must start with /")
        if re.fullmatch(r"/\**\$?", p.strip()):
            out.append(f"site.private_paths must not contain {p.strip()} (that hides the whole site)" if p.strip() != "/$"
                       else "site.private_paths must not contain /$ (that hides the homepage)")
    pages = cfg.get("pages", [])
    if not pages:
        out.append("pages needs at least the homepage")
    for i, pg in enumerate(pages):
        if not str(pg.get("path", "")).startswith("/"):
            out.append(f"pages[{i}].path must start with /")
        try:
            day = str(pg.get("lastmod", ""))
            if dt.date.fromisoformat(day).isoformat() != day:
                raise ValueError(day)
        except ValueError:
            out.append(f"pages[{i}].lastmod must be a real YYYY-MM-DD date")
    for url in brand.get("same_as", []):
        if not str(url).startswith("https://"):
            out.append(f"brand.same_as entry {url!r} must be an https URL")
    key = cfg.get("indexnow_key", "")
    if key and not KEY_OK.match(key):
        out.append("indexnow_key must be 8 to 128 letters, digits or hyphens")
    for c in cfg.get("security", {}).get("contact", []):
        if not re.match(r"^(https://|mailto:)", c):
            out.append(f"security.contact entry {c!r} must start with https:// or mailto:")
    training = cfg.get("crawl", {}).get("training", "allow")
    if training not in ("allow", "disallow"):
        out.append(f"crawl.training must be allow or disallow, not {training!r}")
    for i, group in enumerate(cfg.get("llms", {}).get("groups", [])):
        if not group.get("heading"):
            out.append(f"llms.groups[{i}] needs a heading")
        for j, item in enumerate(group.get("items", [])):
            if not item.get("label") or not item.get("href"):
                out.append(f"llms.groups[{i}].items[{j}] needs a label and an href")
    if PLACEHOLDER.search(re.sub(r"\\[nrt]", " ", json.dumps(cfg))):
        out.append("the config still holds placeholder text (TODO, CHANGE-ME, lorem ipsum)")
    return out


def make_robots(cfg: dict) -> str:
    site = cfg["site"]
    origin = site["base_url"]
    private = site.get("private_paths", [])
    lines = ["User-agent: *", "Allow: /"] + [f"Disallow: {p}" for p in private]
    signals = cfg.get("crawl", {}).get("content_signals")
    if signals:
        lines.append("Content-Signal: " + ", ".join(f"{k}={v}" for k, v in signals.items()))
    if cfg.get("crawl", {}).get("training", "allow") == "disallow":
        # Each training bot gets its own group. A bot with its own group ignores the * group entirely,
        # so any narrower group written here by hand must repeat the private paths.
        for bot in TRAINING_BOTS:
            lines += ["", f"User-agent: {bot}", "Disallow: /"]
    lines += ["", f"Sitemap: {origin}/sitemap.xml"]
    return "\n".join(lines) + "\n"


def make_sitemap(cfg: dict) -> str:
    origin = cfg["site"]["base_url"]
    rows = ['<?xml version="1.0" encoding="UTF-8"?>',
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for pg in cfg["pages"]:
        loc = html.escape(origin + pg["path"], quote=False)
        rows.append(f"  <url><loc>{loc}</loc><lastmod>{pg['lastmod']}</lastmod></url>")
    rows.append("</urlset>")
    return "\n".join(rows) + "\n"


def make_llms(cfg: dict) -> str:
    brand, llms = cfg["brand"], cfg.get("llms", {})
    out = [f"# {brand['name']}", "", f"> {llms.get('summary') or brand['description']}", ""]
    if llms.get("about"):
        out += [llms["about"], ""]
    for group in llms.get("groups", []):
        out.append(f"## {group['heading']}")
        for item in group.get("items", []):
            why = f": {item['why']}" if item.get("why") else ""
            out.append(f"- [{item['label']}]({item['href']}){why}")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def make_security(cfg: dict, today: dt.date) -> str | None:
    sec = cfg.get("security", {})
    if not sec.get("contact"):
        return None
    days = min(int(sec.get("expires_days", 300)), 364)
    expires = (dt.datetime.combine(today, dt.time()) + dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [f"Contact: {c}" for c in sec["contact"]] + [f"Expires: {expires}"]
    if sec.get("policy"):
        lines.append(f"Policy: {sec['policy']}")
    lines.append(f"Canonical: {cfg['site']['base_url']}/.well-known/security.txt")
    lines.append(f"Preferred-Languages: {cfg['site'].get('lang', 'en')}")
    return "\n".join(lines) + "\n"


def make_graph(cfg: dict) -> dict:
    origin, brand = cfg["site"]["base_url"], cfg["brand"]
    org_id, site_id = f"{origin}/#organization", f"{origin}/#website"
    org = {"@type": brand.get("type", "Organization"), "@id": org_id, "name": brand["name"],
           "url": origin + "/", "logo": brand["logo"], "description": brand["description"]}
    for src, dst in (("legal_name", "legalName"), ("founded", "foundingDate")):
        if brand.get(src):
            org[dst] = brand[src]
    if brand.get("alternate_names"):
        org["alternateName"] = brand["alternate_names"]
    if brand.get("same_as"):
        org["sameAs"] = brand["same_as"]
    nodes = [{"@type": "WebSite", "@id": site_id, "name": brand["name"], "url": origin + "/",
              "publisher": {"@id": org_id}, "inLanguage": cfg["site"].get("lang", "en")}, org]
    if brand.get("alternate_names"):
        nodes[0]["alternateName"] = brand["alternate_names"][0]
    person = brand.get("founder")
    if person and person.get("name"):
        pid = (person.get("url") or origin + "/").rstrip("/") + "/#person"
        node = {"@type": "Person", "@id": pid, "name": person["name"]}
        for src, dst in (("url", "url"), ("job_title", "jobTitle"), ("same_as", "sameAs")):
            if person.get(src):
                node[dst] = person[src]
        org["founder"] = {"@id": pid}
        nodes.append(node)
    parent = brand.get("parent")
    if parent and parent.get("name"):
        org["parentOrganization"] = {"@type": "Organization", "name": parent["name"], "url": parent.get("url", "")}
    return {"@context": "https://schema.org", "@graph": nodes}


def make_head(cfg: dict, graph: dict) -> str:
    origin, home, brand = cfg["site"]["base_url"], cfg["home"], cfg["brand"]
    esc = lambda s: html.escape(str(s), quote=True)
    desc = home.get("description") or brand["description"]
    tags = [f"<title>{esc(home['title'])}</title>",
            f'<meta name="description" content="{esc(desc)}">',
            f'<link rel="canonical" href="{origin}/">',
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
            f'<meta property="og:title" content="{esc(home["title"])}">',
            f'<meta property="og:description" content="{esc(desc)}">',
            f'<meta property="og:url" content="{origin}/">',
            '<meta property="og:type" content="website">',
            f'<meta property="og:site_name" content="{esc(brand["name"])}">']
    if home.get("og_image"):
        tags += [f'<meta property="og:image" content="{esc(home["og_image"])}">',
                 '<meta name="twitter:card" content="summary_large_image">']
    if cfg.get("llms"):
        tags.append('<link rel="alternate" type="text/plain" href="/llms.txt" title="llms.txt">')
    blob = json.dumps(graph, ensure_ascii=False).replace("</", "<\\/")
    tags.append(f'<script type="application/ld+json">{blob}</script>')
    return "\n".join(tags) + "\n"


WHERE = """# Where each file goes

- Static files (robots.txt, sitemap.xml, llms.txt, the key file and .well-known/security.txt): copy them into the
  folder your framework serves unchanged. In Next.js and Astro that is `public/`. On a plain host it is the web root.
- If the framework builds a file per request instead (Next.js `app/robots.ts` and `app/sitemap.ts`, or an Astro
  sitemap plugin), port the content into that route and keep only one copy.
- head.html: in Next.js use the root `metadata` export plus a JSON-LD script on the homepage. In Astro paste it into
  the base layout. On a plain host paste it into the homepage.

The canonical tag belongs to each page, never to a shared layout.
"""


def build(cfg: dict, out_dir: Path, today: dt.date, new_key: bool) -> list[str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []

    def put(rel: str, text: str):
        path = out_dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        written.append(rel)

    put("robots.txt", make_robots(cfg))
    put("sitemap.xml", make_sitemap(cfg))
    if cfg.get("llms"):
        put("llms.txt", make_llms(cfg))
    sec = make_security(cfg, today)
    if sec:
        put(".well-known/security.txt", sec)
    key = cfg.get("indexnow_key") or (secrets.token_hex(16) if new_key else "")
    if key:
        put(f"{key}.txt", key)
    graph = make_graph(cfg)
    put("entity-graph.jsonld", json.dumps(graph, indent=2, ensure_ascii=False) + "\n")
    put("head.html", make_head(cfg, graph))
    put("WHERE-FILES-GO.md", WHERE)
    return written


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", help="path to site.config.json")
    ap.add_argument("--out", default="seo-files", help="output folder (default seo-files)")
    ap.add_argument("--validate", action="store_true", help="check the config and write nothing")
    ap.add_argument("--new-indexnow-key", action="store_true", help="create a random IndexNow key when the config has none")
    args = ap.parse_args(argv)
    try:
        cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        print(f"cannot read config: {err}", file=sys.stderr)
        return 2
    issues = problems_in(cfg)
    for msg in issues:
        print(f"CONFIG  {msg}", file=sys.stderr)
    if issues:
        return 1
    if args.validate:
        print("config is ready")
        return 0
    files = build(cfg, Path(args.out), dt.date.today(), args.new_indexnow_key)
    print(f"wrote {len(files)} files to {args.out}: " + " ".join(files))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

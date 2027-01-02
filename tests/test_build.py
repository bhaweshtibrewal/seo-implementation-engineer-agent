import copy
import datetime as dt
import json
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1] / "skills" / "seo-implementation-engineer-agent"
sys.path.insert(0, str(ROOT / "scripts"))
import build_files as b  # noqa: E402

CFG = json.loads((ROOT / "assets" / "site.config.example.json").read_text())


def test_example_config_is_ready():
    assert b.problems_in(CFG) == []


def test_bad_config_is_refused():
    bad = copy.deepcopy(CFG)
    bad["site"]["base_url"] = "http://example.com/"
    bad["site"]["private_paths"].append("/")
    bad["pages"][0]["lastmod"] = "soon"
    bad["brand"]["description"] = "TODO"
    msgs = " ".join(b.problems_in(bad))
    for part in ("site.base_url", "hides the whole site", "lastmod", "placeholder"):
        assert part in msgs, part


def test_robots_keeps_site_open_and_lists_sitemap():
    txt = b.make_robots(CFG)
    assert txt.startswith("User-agent: *\nAllow: /\n")
    assert "Disallow: /api/" in txt and "Sitemap: https://www.example.com/sitemap.xml" in txt


def test_training_opt_out_adds_own_groups():
    cfg = copy.deepcopy(CFG)
    cfg["crawl"]["training"] = "disallow"
    txt = b.make_robots(cfg)
    assert "User-agent: GPTBot\nDisallow: /" in txt
    assert "User-agent: Googlebot" not in txt


def test_graph_links_nodes_by_id():
    g = b.make_graph(CFG)["@graph"]
    site, org, person = g
    assert site["publisher"]["@id"] == org["@id"] == "https://www.example.com/#organization"
    assert org["founder"]["@id"] == person["@id"]
    assert org["name"] == site["name"] == "Example"


def test_head_escapes_and_closes_script():
    cfg = copy.deepcopy(CFG)
    cfg["home"]["title"] = 'A "quoted" </script> title'
    head = b.make_head(cfg, b.make_graph(cfg))
    assert "&quot;quoted&quot;" in head
    assert head.count("</script>") == 1


def test_security_expires_under_a_year():
    txt = b.make_security(CFG, dt.date(2026, 1, 1))
    exp = [ln for ln in txt.splitlines() if ln.startswith("Expires:")][0]
    assert exp.split(" ")[1].startswith("2026-10-28")


def test_build_writes_files_and_key_only_on_request():
    with tempfile.TemporaryDirectory() as tmp:
        files = b.build(CFG, pathlib.Path(tmp), dt.date(2026, 1, 1), new_key=False)
        assert "robots.txt" in files and "llms.txt" in files
        assert not any(f.endswith(".txt") and len(f) == 36 for f in files)
        files = b.build(CFG, pathlib.Path(tmp), dt.date(2026, 1, 1), new_key=True)
        key_files = [f for f in files if len(f) == 36 and f.endswith(".txt")]
        assert len(key_files) == 1
        assert (pathlib.Path(tmp) / key_files[0]).read_text() == key_files[0][:-4]


# --- mistakes found on 2027-01-02 ---
def changed(edit):
    cfg = copy.deepcopy(CFG)
    edit(cfg)
    return " ".join(b.problems_in(cfg))


def test_every_way_to_hide_the_whole_site_is_refused():
    for path in ("/*", "/**", "/$", "/*$", " / "):
        assert "hides" in changed(lambda c: c["site"]["private_paths"].append(path)), path
    for path in ("/a*", "/*.pdf$", "/app/"):
        assert changed(lambda c: c["site"]["private_paths"].append(path)) == "", path


def test_an_unknown_word_for_training_is_not_taken_as_allow():
    for word in ("block", "Disallow", "no", False):
        assert "crawl.training" in changed(lambda c: c["crawl"].update(training=word)), word
    for word in ("allow", "disallow"):
        assert changed(lambda c: c["crawl"].update(training=word)) == "", word


def test_a_date_in_another_form_is_refused():
    for day in ("20260101", "2026-W01-1", "2026-1-1"):
        assert "lastmod" in changed(lambda c: c["pages"][0].update(lastmod=day)), day


def test_a_placeholder_on_its_own_line_is_found():
    assert "placeholder" in changed(lambda c: c["llms"].update(about="First line.\nTODO write this"))


def test_an_unfinished_llms_group_is_named_before_anything_is_written():
    assert "llms.groups[0]" in changed(lambda c: c["llms"].update(groups=[{"items": []}]))
    assert "llms.groups[0].items[0]" in changed(lambda c: c["llms"].update(groups=[{"heading": "Docs", "items": [{"label": "Guide"}]}]))

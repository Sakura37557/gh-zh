import json
import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import ghzh  # noqa: E402


class TestParseRepoRef(unittest.TestCase):
    def test_owner_repo(self):
        self.assertEqual(ghzh.parse_repo_ref("octocat/Hello-World"),
                         ("octocat", "Hello-World"))

    def test_url(self):
        self.assertEqual(
            ghzh.parse_repo_ref("https://github.com/octocat/Hello-World"),
            ("octocat", "Hello-World"))

    def test_url_with_path_and_git(self):
        self.assertEqual(
            ghzh.parse_repo_ref("https://github.com/a/b.git"),
            ("a", "b"))
        self.assertEqual(
            ghzh.parse_repo_ref("github.com/a/b/tree/main"),
            ("a", "b"))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            ghzh.parse_repo_ref("not-a-repo")


class TestClassify(unittest.TestCase):
    def test_ai(self):
        self.assertIn("ai", ghzh.classify("x/llm-agent", "An AI agent"))

    def test_finance(self):
        self.assertIn("finance",
                      ghzh.classify("x/quant", "stock trading backtest"))

    def test_game(self):
        self.assertIn("game",
                      ghzh.classify("x/wall", "A unity game", ["gamedev"]))

    def test_tool(self):
        self.assertIn("tool", ghzh.classify("x/my-cli", "a cli tool"))

    def test_other_and_no_false_ai(self):
        # "available" 不应被 "ai" 误伤
        self.assertEqual(ghzh.classify("x/foo", "available now"), ["other"])


class TestCleanReadme(unittest.TestCase):
    def test_strips_badges_and_html(self):
        raw = ("# Title\n\n![badge](https://img.shields.io/x)\n\n"
               "<p align=center>hello</p>\n\n[link](https://example.com)\n")
        out = ghzh.clean_readme(raw)
        self.assertNotIn("img.shields", out)
        self.assertNotIn("<p", out)
        self.assertIn("hello", out)
        self.assertIn("link", out)
        self.assertNotIn("example.com", out)

    def test_truncate(self):
        out = ghzh.clean_readme("a" * 100, limit=10)
        self.assertIn("已截断", out)


SAMPLE_HTML = """
<article class="Box-row">
  <h2 class="h3 lh-condensed"><a href="/foo/llm-agent">foo / llm-agent</a></h2>
  <p class="col-9 color-fg-muted my-1 pr-4">An AI agent framework</p>
  <span itemprop="programmingLanguage">Python</span>
  <a href="/foo/llm-agent/stargazers">12,345</a>
  <span class="d-inline-block float-sm-right">1,234 stars today</span>
</article>
<article class="Box-row">
  <h2 class="h3 lh-condensed"><a href="/bar/wall-game">bar / wall-game</a></h2>
  <p class="col-9 color-fg-muted my-1 pr-4">Build the great wall game</p>
  <span itemprop="programmingLanguage">C++</span>
  <a href="/bar/wall-game/stargazers">999</a>
  <span class="d-inline-block float-sm-right">88 stars today</span>
</article>
"""


class TestTrending(unittest.TestCase):
    def test_parse(self):
        items = ghzh.parse_trending_html(SAMPLE_HTML)
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["full_name"], "foo/llm-agent")
        self.assertEqual(items[0]["language"], "Python")
        self.assertEqual(items[0]["stars"], "12,345")
        self.assertIn("today", items[0]["stars_period"])

    def test_filter(self):
        items = ghzh.parse_trending_html(SAMPLE_HTML)
        ai = ghzh.filter_items(items, ["ai"])
        self.assertEqual([i["full_name"] for i in ai], ["foo/llm-agent"])
        game = ghzh.filter_items(items, ["game"])
        self.assertEqual([i["full_name"] for i in game], ["bar/wall-game"])

    def test_format(self):
        items = ghzh.parse_trending_html(SAMPLE_HTML)
        out = ghzh.format_trending(items, "daily")
        self.assertIn("foo/llm-agent", out)
        self.assertIn("AI", out)


class TestExplain(unittest.TestCase):
    META = {
        "full_name": "foo/llm-agent", "description": "An AI agent",
        "stargazers_count": 12345, "forks_count": 678,
        "language": "Python", "topics": ["llm", "agent"],
        "license": {"spdx_id": "MIT"}, "updated_at": "2026-12-28T00:00:00Z",
        "homepage": "", "html_url": "https://github.com/foo/llm-agent",
    }

    def test_format(self):
        out = ghzh.format_explain(self.META, "# Readme\nhello")
        self.assertIn("foo/llm-agent", out)
        self.assertIn("12345", out)
        self.assertIn("MIT", out)
        self.assertIn("给 AI 的解读指令", out)

    def test_fetch_repo_mocked(self):
        payload = json.dumps(self.META).encode()
        with patch.object(ghzh, "http_get", return_value=payload):
            meta = ghzh.fetch_repo("foo", "llm-agent")
        self.assertEqual(meta["full_name"], "foo/llm-agent")

    def test_ai_no_key(self):
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(ghzh.FetchError):
                ghzh.ai_explain("素材")


if __name__ == "__main__":
    unittest.main()


# ---- 独立模式：翻译 + 规则分析 ----
from datetime import datetime, timezone, timedelta  # noqa: E402


def _meta(stars=20000, days=2, spdx="MIT", archived=False):
    dt = datetime.now(timezone.utc) - timedelta(days=days)
    return {"full_name": "a/b", "description": "A tool", "topics": [],
            "stargazers_count": stars, "forks_count": 100,
            "language": "Python",
            "license": {"spdx_id": spdx} if spdx else None,
            "updated_at": dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "html_url": "https://github.com/a/b", "archived": archived}


class TestStandalone(unittest.TestCase):
    def test_is_mostly_chinese(self):
        self.assertTrue(ghzh._is_mostly_chinese("这是一个中文项目介绍"))
        self.assertFalse(ghzh._is_mostly_chinese("A fast CLI tool"))

    def test_protect_restore_terms(self):
        text, mapping = ghzh._protect_terms(
            "Use GitHub API with `code` and https://x.com/a")
        self.assertNotIn("GitHub", text)
        restored = ghzh._restore_terms(text, mapping)
        self.assertIn("GitHub", restored)
        self.assertIn("`code`", restored)

    def test_translate_mock(self):
        ghzh._translate_cache.clear()
        with patch.object(ghzh, "_translate_google",
                          lambda t: "译文:" + t):
            out, ok = ghzh.translate_zh("Hello world tool")
        self.assertTrue(ok)
        self.assertTrue(out.startswith("译文:"))

    def test_translate_fallback(self):
        def boom(t):
            raise Exception("down")
        ghzh._translate_cache.clear()
        with patch.object(ghzh, "_translate_google", boom), \
                patch.object(ghzh, "_translate_mymemory", boom):
            out, ok = ghzh.translate_zh("Hello world xyz")
        self.assertFalse(ok)
        self.assertEqual(out, "Hello world xyz")

    def test_translate_chinese_passthrough(self):
        out, ok = ghzh.translate_zh("中文简介")
        self.assertTrue(ok)
        self.assertEqual(out, "中文简介")

    def test_analyze_levels(self):
        cases = [
            (_meta(), "成熟热门"), (_meta(stars=60000), "现象级"),
            (_meta(stars=5), "早期"), (_meta(days=800), "可能停滞"),
            (_meta(spdx="Apache-2.0"), "可商用"),
            (_meta(spdx="GPL-3.0"), "传染性"),
            (_meta(spdx=""), "未声明"),
            (_meta(archived=True), "归档"),
        ]
        for meta, kw in cases:
            self.assertTrue(
                any(kw in x for x in ghzh.analyze_meta(meta, ["tool"])), kw)

    def test_format_report_structure(self):
        ghzh._translate_cache.clear()
        with patch.object(ghzh, "_translate_google", lambda t: "中文译文"):
            report = ghzh.format_report(_meta(), "Some readme paragraph.")
        for sec in ("干什么的", "README 要点", "值不值得用", "适合谁"):
            self.assertIn(sec, report)

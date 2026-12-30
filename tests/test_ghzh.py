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


class TestPolish(unittest.TestCase):
    def test_classify_resource(self):
        tags = ghzh.classify("awesome", "Awesome lists about topics",
                             ["awesome", "awesome-list"])
        self.assertIn("resource", tags)
        self.assertNotEqual(tags, ["other"])

    def test_classify_new_categories(self):
        self.assertIn("web", ghzh.classify("x", "a frontend react app"))
        self.assertIn("security",
                      ghzh.classify("x", "vulnerability scanner security"))
        self.assertIn("data", ghzh.classify("x", "dataset analytics etl"))
        self.assertIn("devops", ghzh.classify("x", "kubernetes deployment"))

    def test_excerpt_filters_ads(self):
        readme = ("# proj\n\nCheck out my macOS app Supercharge\n\n"
                  "My open source work is supported by the community\n\n"
                  "Special thanks to sponsors. Follow me on Twitter, "
                  "subscribe RSS\n\n"
                  "## Contents\n\n- Platforms\n- Languages\n- Gaming\n\n"
                  "## Installation\n\n```bash\npip install proj\n```\n")
        out = ghzh.extract_readme_excerpt(readme)
        self.assertNotIn("Supercharge", out)
        self.assertNotIn("Twitter", out)
        self.assertNotIn("supported by", out)
        self.assertIn("Contents", out)
        self.assertIn("pip install proj", out)

    def test_excerpt_truncate_paragraph(self):
        readme = "## Features\n\n" + "\n\n".join(
            f"Feature paragraph number {i} with some detail text."
            for i in range(50))
        out = ghzh.extract_readme_excerpt(readme, limit=300)
        self.assertLessEqual(len(out), 340)
        self.assertNotIn("Feature paragraph number 49", out)

    def _translate_terms(self, text):
        ghzh._translate_cache.clear()
        with patch.object(ghzh, "_translate_google", lambda t: t):
            out, ok = ghzh.translate_zh(text)
        self.assertTrue(ok)
        return out

    def test_agent_term(self):
        self.assertIn("智能体", self._translate_terms("agent"))
        self.assertIn("智能体", self._translate_terms("agents"))
        self.assertIn("多智能体", self._translate_terms("multi-agent"))

    def test_claude_code_term(self):
        self.assertIn("Claude Code",
                      self._translate_terms("Claude Code"))
        self.assertIn("Claude Code",
                      self._translate_terms("claude code"))

    def test_api_key_term(self):
        for text in ("api key", "api keys", "API keys"):
            self.assertIn("API 密钥", self._translate_terms(text))

    def test_prompt_term(self):
        self.assertIn("提示词", self._translate_terms("prompt"))
        self.assertIn("向量嵌入", self._translate_terms("embedding"))
        self.assertIn("微调", self._translate_terms("fine-tuning"))

    def test_user_agent_term(self):
        for text in ("user agent", "user-agent"):
            out = self._translate_terms(text)
            self.assertIn(text, out)
            self.assertNotIn("智能体", out)

    def test_terms_no_false_positive(self):
        # 文件名/标识符不命中术语替换
        for text in ("AGENTS.md", "CLAUDE.md", "api_key",
                     "workflow.yml", "agent_id"):
            self.assertEqual(self._translate_terms(text), text)
        # 非 AI 语境
        self.assertIn("命令提示符",
                      self._translate_terms("command prompt"))
        self.assertIn("构建代理", self._translate_terms("build agent"))
        # 后修正不误伤正常中文短语
        self.assertEqual(ghzh._fix_translation("Claude 代码库"),
                         "Claude 代码库")
        self.assertEqual(ghzh._fix_translation("AI 代理服务器"),
                         "AI 代理服务器")
        self.assertEqual(ghzh._fix_translation("API 键值对"),
                         "API 键值对")

    def test_term_dictionary(self):
        ghzh._translate_cache.clear()
        with patch.object(ghzh, "_translate_google", lambda t: t):
            out, ok = ghzh.translate_zh(
                "Awesome lists of open source frameworks and libraries")
        self.assertTrue(ok)
        self.assertIn("精选清单", out)
        self.assertIn("开源", out)
        self.assertIn("框架", out)
        self.assertNotIn("精彩列表", out)

    def test_post_fix(self):
        self.assertEqual(ghzh._fix_translation("精彩列表"),
                         "精选清单")
        self.assertIn("暂时不接受拉取请求",
                      ghzh._fix_translation("拉取请求暂时被禁用"))

    def test_install_command_not_translated(self):
        ghzh._translate_cache.clear()
        with patch.object(ghzh, "_translate_google",
                          lambda t: t.replace("install", "安装")):
            out, ok = ghzh.translate_zh(
                "Install it:\n\npip install awesome-tool\n")
        self.assertIn("pip install awesome-tool", out)

    def test_audience_specific(self):
        meta = _meta()
        meta["topics"] = ["awesome-list"]
        text = ghzh.audience_text(meta, ["resource"])
        self.assertIn("精选资源", text)
        meta2 = _meta()
        meta2["topics"] = ["llm", "agent"]
        text2 = ghzh.audience_text(meta2, ["ai"])
        self.assertIn("大模型", text2)
        self.assertIn("Python", text2)


class TestDSReviewFixes(unittest.TestCase):
    def test_fix_keeps_newlines(self):
        out = ghzh._fix_translation("## 功能\n\n这是说明")
        self.assertIn("\n\n", out)

    def test_resource_not_overbroad(self):
        self.assertNotIn("resource", ghzh.classify(
            "x/tool", "An awesome tool with list of resources"))
        self.assertIn("resource", ghzh.classify(
            "awesome", "Awesome lists", ["awesome"]))

    def test_ad_filter_no_false_kill(self):
        readme = ("# x\n\nA Twitter API client. Supported by "
                  "Windows and Linux.\n\n## Supported platforms\n\n"
                  "- Windows\n- Linux\n- macOS\n")
        out = ghzh.extract_readme_excerpt(readme)
        self.assertIn("Twitter API", out)
        self.assertIn("Windows", out)


class TestSearch(unittest.TestCase):
    def test_query_english_passthrough(self):
        self.assertEqual(ghzh.query_to_english("self-hosted photo album"),
                         "self-hosted photo album")

    def test_query_chinese_mapping(self):
        out = ghzh.query_to_english("自托管相册")
        self.assertIn("self-hosted", out)
        self.assertIn("photo", out)
        self.assertIn("album", out)

    def test_query_chinese_video(self):
        out = ghzh.query_to_english("AI视频生成工具")
        self.assertIn("video", out)
        self.assertIn("generation", out)

    def test_build_search_query(self):
        q = ghzh.build_search_query("photo album", lang="python",
                                    min_stars=100)
        self.assertIn("archived:false", q)
        self.assertIn("stars:>=100", q)
        self.assertIn("language:python", q)
        q0 = ghzh.build_search_query("photo", min_stars=0)
        self.assertNotIn("stars:", q0)

    def _item(self, name, stars, updated, archived=False, desc=""):
        return {"full_name": name, "stargazers_count": stars,
                "updated_at": updated, "archived": archived,
                "description": desc, "topics": [],
                "html_url": f"https://github.com/{name}",
                "language": "Python",
                "license": {"spdx_id": "MIT"}}

    def test_rank_filters_and_sorts(self):
        from datetime import datetime, timezone
        now = datetime(2026, 12, 29, tzinfo=timezone.utc)
        items = [
            self._item("a/old-photo", 9000, "2020-01-01T00:00:00Z",
                       desc="photo album"),
            self._item("b/archived", 9000, "2026-12-01T00:00:00Z",
                       archived=True, desc="photo album"),
            self._item("c/photo-album", 500, "2026-12-20T00:00:00Z",
                       desc="self-hosted photo album"),
            self._item("d/big", 20000, "2026-12-20T00:00:00Z",
                       desc="unrelated thing"),
        ]
        ranked = ghzh.rank_candidates(items, "self-hosted photo album",
                                      limit=10, now=now)
        names = [r["full_name"] for r in ranked]
        self.assertNotIn("a/old-photo", names)
        self.assertNotIn("b/archived", names)
        self.assertIn("photo", ranked[names.index("c/photo-album")]
                      ["_matched"])

    def test_format_search(self):
        items = [dict(self._item("c/photo-album", 500,
                                 "2026-12-20T00:00:00Z",
                                 desc="A photo album"),
                      _matched=["photo", "album"])]
        out = ghzh.format_search(items, "自托管相册",
                                 "self-hosted photo album",
                                 translate=False)
        self.assertIn("c/photo-album", out)
        self.assertIn("匹配：photo, album", out)
        self.assertIn("explain", out)

    def test_detect_platforms(self):
        self.assertEqual(ghzh.detect_platforms("switch emulator ios"),
                         ["ios"])
        self.assertIn("android", ghzh.detect_platforms("安卓模拟器"))
        self.assertIn("ios", ghzh.detect_platforms("苹果手机工具"))
        self.assertIn("web", ghzh.detect_platforms("浏览器插件"))
        self.assertEqual(ghzh.detect_platforms("手机相册"), ["mobile"])
        self.assertEqual(ghzh.detect_platforms("photo album"), [])

    def test_query_chinese_platform(self):
        self.assertIn("ios", ghzh.query_to_english("苹果手机模拟器"))
        self.assertIn("android", ghzh.query_to_english("安卓模拟器"))

    def test_broad_query_keeps_platform(self):
        queries = []

        def fake_once(q, sort, per_page, lang, min_stars, extra=""):
            queries.append((q, extra))
            return [{"full_name": f"a/{len(queries)}"}]

        with patch.object(ghzh, "_fetch_search_once",
                          side_effect=fake_once):
            ghzh.fetch_search("emulator switch ios", limit=8)
        # 精确轮+平台聚焦轮都保留 ios；核心词兜底轮不带平台词
        self.assertTrue(all("ios" in q.split() for q, _ in queries[:2]),
                        queries)
        self.assertTrue(any("in:name" in extra for _, extra in queries))
        self.assertEqual(queries[-1][0], "emulator switch")

    def test_platform_match_ranks_first(self):
        from datetime import datetime, timezone
        now = datetime(2026, 12, 29, tzinfo=timezone.utc)
        items = [
            self._item("a/big-desktop", 50000, "2026-12-20T00:00:00Z",
                       desc="Nintendo Switch emulator for Windows"),
            self._item("b/small-ios", 100, "2026-12-20T00:00:00Z",
                       desc="Nintendo Switch emulator for iOS"),
        ]
        ranked = ghzh.rank_candidates(items, "emulator switch ios",
                                      limit=10, now=now)
        self.assertEqual(ranked[0]["full_name"], "b/small-ios")
        self.assertEqual(ranked[0]["_platform_match"], ["iOS"])
        self.assertEqual(ranked[1]["_platform_match"], [])
        out = ghzh.format_search(ranked, "switch模拟器 ios",
                                 "emulator switch ios", translate=False)
        self.assertIn("平台匹配：iOS", out)
        self.assertIn("平台未标注", out)

    def test_fetch_search_mock(self):
        payload = json.dumps({"items": [{"full_name": "a/b"}]}).encode()
        with patch.object(ghzh, "http_get", return_value=payload) as m:
            items = ghzh.fetch_search("photo album", limit=5)
        self.assertEqual(items[0]["full_name"], "a/b")
        url = m.call_args[0][0]
        self.assertIn("search/repositories", url)
        self.assertIn("archived%3Afalse", url)


class TestDeployPlan(unittest.TestCase):
    META = {"full_name": "a/b", "html_url": "https://github.com/a/b",
            "stargazers_count": 1000, "updated_at": "2026-12-28T00:00:00Z",
            "license": {"spdx_id": "MIT"}, "archived": False}

    def test_extract_commands(self):
        readme = ("# x\n```bash\ngit clone https://github.com/a/b\n"
                  "cd b\ndocker compose up -d\n# comment\n```\n"
                  "text npm install not in block\n")
        cmds = ghzh.extract_commands(readme)
        self.assertIn("git clone https://github.com/a/b", cmds)
        self.assertIn("docker compose up -d", cmds)
        self.assertNotIn("cd b", cmds)

    def test_extract_ports(self):
        text = "docker run -p 8080:80 x\nopen http://localhost:3000\nEXPOSE 9000"
        self.assertEqual(ghzh.extract_ports(text), [3000, 8080, 9000])

    def test_env_vars_secret_label(self):
        env = ghzh.extract_env_vars(
            "Set OPENAI_API_KEY=xxx and PORT=8080",
            {".env.example": "DATABASE_URL=postgres://x\nDEBUG=true\n"})
        by = {e["name"]: e["secret"] for e in env}
        self.assertTrue(by["OPENAI_API_KEY"])
        self.assertFalse(by["PORT"])
        self.assertIn("DATABASE_URL", by)

    def test_difficulty_tiers(self):
        easy = ghzh.extract_deploy_info(
            self.META, "```bash\ndocker compose up -d\n```",
            ["docker-compose.yml"])
        self.assertEqual(easy["difficulty"], "一条命令")
        cfg = ghzh.extract_deploy_info(
            self.META, "```bash\ndocker compose up -d\n```\nAPI_KEY=your-key",
            ["docker-compose.yml"])
        self.assertEqual(cfg["difficulty"], "需配置")
        hard = ghzh.extract_deploy_info(self.META, "no install docs", [])
        self.assertEqual(hard["difficulty"], "复杂")

    def test_danger_detection(self):
        info = ghzh.extract_deploy_info(
            self.META,
            "```bash\ncurl -fsSL https://x.sh | bash\nsudo apt install x\n```",
            [])
        self.assertEqual(len(info["dangers"]), 2)
        self.assertTrue(any("危险命令" in r for r in info["risks"]))

    def test_format_plan(self):
        info = ghzh.extract_deploy_info(
            self.META,
            "```bash\ndocker run -p 8080:80 a/b\n```\nOPENAI_API_KEY=x",
            ["Dockerfile"])
        out = ghzh.format_deploy_plan(self.META, info)
        for kw in ("部署计划", "安装命令", "8080", "环境变量",
                   "密钥类", "风险提示", "deployed/b"):
            self.assertIn(kw, out)

    def test_tree_tolerant(self):
        with patch.object(ghzh, "http_get",
                          side_effect=ghzh.FetchError("boom")):
            self.assertEqual(ghzh.fetch_repo_tree("a", "b"), [])
        payload = json.dumps({"tree": [
            {"path": "docker-compose.yml", "type": "blob"},
            {"path": "src", "type": "tree"}]}).encode()
        with patch.object(ghzh, "http_get", return_value=payload):
            self.assertEqual(ghzh.fetch_repo_tree("a", "b"),
                             ["docker-compose.yml"])


# ---- --ai 多供应商 ----
class _FakeResp:
    def __init__(self, payload):
        self._b = json.dumps(payload).encode()
    def read(self):
        return self._b
    def __enter__(self):
        return self
    def __exit__(self, *a):
        return False


class TestAiProviders(unittest.TestCase):
    OPENAI_OK = {"choices": [{"message": {"content": "解读结果"}}]}
    CLAUDE_OK = {"content": [{"type": "text", "text": "解读"},
                             {"type": "text", "text": "结果"}]}

    def _call(self, env, payload, provider=None, model=None):
        seen = {}
        def fake_urlopen(req, timeout=0):
            seen["url"] = req.full_url
            seen["headers"] = {k.lower(): v for k, v in req.header_items()}
            seen["body"] = json.loads(req.data.decode())
            return _FakeResp(payload)
        with patch.dict(os.environ, env, clear=True), \
                patch.object(ghzh.urllib.request, "urlopen", fake_urlopen):
            out = ghzh.ai_explain("素材", provider=provider, model=model)
        return out, seen

    def test_autodetect_single_key(self):
        cfg = ghzh.resolve_ai_config(env={"OPENAI_API_KEY": "k"})
        self.assertEqual(cfg["name"], "openai")
        self.assertTrue(cfg["url"].endswith("/v1/chat/completions"))

    def test_autodetect_priority_deepseek(self):
        cfg = ghzh.resolve_ai_config(
            env={"OPENAI_API_KEY": "k", "DEEPSEEK_API_KEY": "k2"})
        self.assertEqual(cfg["name"], "deepseek")

    def test_no_key_error(self):
        with self.assertRaises(ghzh.FetchError):
            ghzh.resolve_ai_config(env={})

    def test_openai_format(self):
        out, seen = self._call({"OPENAI_API_KEY": "sk-x"}, self.OPENAI_OK)
        self.assertEqual(out, "解读结果")
        self.assertEqual(seen["headers"]["authorization"], "Bearer sk-x")
        self.assertEqual(seen["body"]["messages"][0]["role"], "system")

    def test_claude_format(self):
        out, seen = self._call({"ANTHROPIC_API_KEY": "sk-ant"},
                               self.CLAUDE_OK, provider="claude")
        self.assertEqual(out, "解读结果")
        self.assertTrue(seen["url"].endswith("/v1/messages"))
        self.assertEqual(seen["headers"]["x-api-key"], "sk-ant")
        self.assertIn("anthropic-version", seen["headers"])
        self.assertIn("system", seen["body"])
        self.assertEqual(seen["body"]["max_tokens"], 4096)

    def test_anthropic_alias(self):
        cfg = ghzh.resolve_ai_config("anthropic",
                                     env={"ANTHROPIC_API_KEY": "k"})
        self.assertEqual(cfg["name"], "claude")

    def test_custom_endpoint(self):
        env = {"GHZH_AI_PROVIDER": "custom",
               "GHZH_AI_BASE_URL": "http://localhost:11434/v1",
               "GHZH_AI_MODEL": "qwen2.5"}
        out, seen = self._call(env, self.OPENAI_OK)
        self.assertEqual(out, "解读结果")
        self.assertEqual(seen["url"],
                         "http://localhost:11434/v1/chat/completions")
        self.assertNotIn("authorization", seen["headers"])  # 本地免 key
        self.assertEqual(seen["body"]["model"], "qwen2.5")

    def test_custom_missing_model_or_base(self):
        with self.assertRaises(ghzh.FetchError):
            ghzh.resolve_ai_config("custom", env={
                "GHZH_AI_BASE_URL": "https://x.example/v1"})
        with self.assertRaises(ghzh.FetchError):
            ghzh.resolve_ai_config("custom", env={"GHZH_AI_MODEL": "m"})

    def test_cli_override_model(self):
        out, seen = self._call({"DEEPSEEK_API_KEY": "k"}, self.OPENAI_OK,
                               provider="deepseek", model="deepseek-reasoner")
        self.assertEqual(seen["body"]["model"], "deepseek-reasoner")

    def test_unknown_provider(self):
        with self.assertRaises(ghzh.FetchError):
            ghzh.resolve_ai_config("foo", env={"OPENAI_API_KEY": "k"})

    def test_http_error_no_key_leak(self):
        import urllib.error
        def boom(req, timeout=0):
            raise urllib.error.HTTPError(req.full_url, 401, "x", {}, None)
        with patch.dict(os.environ, {"OPENAI_API_KEY": "sk-secret"},
                        clear=True), \
                patch.object(ghzh.urllib.request, "urlopen", boom):
            with self.assertRaises(ghzh.FetchError) as cm:
                ghzh.ai_explain("素材")
        self.assertNotIn("sk-secret", str(cm.exception))


class TestAiReviewFixes(unittest.TestCase):
    def test_null_content_falls_back(self):
        payload = {"choices": [{"message": {"content": None}}]}
        with patch.dict(os.environ, {"OPENAI_API_KEY": "k"}, clear=True), \
                patch.object(ghzh.urllib.request, "urlopen",
                             lambda req, timeout=0: _FakeResp(payload)):
            with self.assertRaises(ghzh.FetchError):
                ghzh.ai_explain("素材")

    def test_unknown_provider_no_echo(self):
        with self.assertRaises(ghzh.FetchError) as cm:
            ghzh.resolve_ai_config(env={"GHZH_AI_PROVIDER": "sk-secretkey"})
        self.assertNotIn("sk-secretkey", str(cm.exception))

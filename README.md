# gh-zh · GitHub 项目中文解读

看不懂英文 GitHub 项目？刷 Trending 不知道哪个值得点开？

gh-zh 是一个零依赖的 Python 小工具，帮你把 GitHub 项目变成中文能看懂的样子：

- **单项目解读**：贴一个仓库链接，抓出元数据 + README 要点，生成结构化素材，交给 AI（或 DeepSeek API）输出中文解读：干什么的、解决什么问题、怎么装、值不值得用。
- **趋势榜中文筛选层**：抓 GitHub Trending，每项标注分类（AI / 金融 / 游戏 / 工具），只看你关心的领域，一眼知道哪个值得点开。

## 快速开始

只需要 Python 3.9+，不用安装任何第三方包。

```bash
git clone https://github.com/Sakura37557/gh-zh.git
cd gh-zh

# 解读单个项目（owner/repo 或链接都行）
python3 ghzh.py explain anthropics/skills
python3 ghzh.py explain https://github.com/NVIDIA/NOCA

# 今日趋势榜
python3 ghzh.py trending

# 只看 AI 和游戏类
python3 ghzh.py trending --filter ai,game

# 本周榜、只看 Python 项目、最多 10 条
python3 ghzh.py trending --since weekly --lang python --limit 10
```

## 演示输出

趋势榜按兴趣过滤（真实输出，2026-12-29）：

```text
$ python3 ghzh.py trending --filter ai,game --limit 3
# GitHub Trending 今日榜

1. [0x0funky/agent-sprite-forge] — ★ 10,358 · 1,490 stars today · Python · AI/游戏
   Agent skills that turn a request into 2D game art...
2. [Thysrael/Horizon] — ★ 22,367 · 1,851 stars today · Python · AI
   📡 Your personal AI news radar. | 用 AI 构建你专属的新闻雷达
3. [thisnick/agent-wechat] — ★ 3,287 · 873 stars today · Rust · AI/工具
   Open source WeChat client alternative for desktop, CLI, API & AI agents
```

单项目解读输出结构化素材：元数据表（星数 / 语言 / 分类 / 许可证 / 最近更新）+ 英文简介 + README 要点摘录 + 给 AI 的中文解读指令模板。可粘贴给常见 AI 工具辅助生成「干什么的 / 解决什么问题 / 怎么装 / 值不值得用 / 适合谁」的中文解读。

## 直接生成中文解读（可选）

设置 DeepSeek API key 后，加 `--ai` 直接输出中文解读，不用再粘贴给别的 AI：

```bash
export DEEPSEEK_API_KEY=你的key   # 在 platform.deepseek.com 申请
python3 ghzh.py explain anthropics/skills --ai
```

可选环境变量：

| 变量 | 作用 |
|---|---|
| `DEEPSEEK_API_KEY` | 启用 `--ai` 中文解读 |
| `DEEPSEEK_MODEL` | 指定模型，默认 `deepseek-chat` |
| `GITHUB_TOKEN` | 提高 GitHub API 限额（不设置也能用，每小时 60 次） |

## 作为 Muse 技能使用

仓库里带了 Muse 技能文件 `skills/github-zh/SKILL.md`。装到你的 Muse 技能目录后，直接把 GitHub 链接贴给 Muse，它会自动抓素材并用中文解读；问「今天 GitHub 有什么火的」也会自动抓趋势榜按你的兴趣过滤。

## 分类说明

| 标签 | 覆盖 |
|---|---|
| `ai` | AI / LLM / Agent / 大模型相关 |
| `finance` | 金融 / 量化 / 交易 / 加密货币 |
| `game` | 游戏 / Unity / Unreal / Godot |
| `tool` | CLI / SDK / 框架等开发工具 |
| `other` | 以上都不沾 |

分类靠关键词匹配（见 `ghzh.py` 里的 `CATEGORY_KEYWORDS`），欢迎 PR 补充关键词。

## 跑测试

```bash
python3 -m unittest discover -s tests -v
```

测试全部离线（mock 网络），不用联网。

## 路线图

- [x] 单项目解读素材抓取
- [x] Trending 抓取 + 分类过滤
- [x] DeepSeek 直连中文解读
- [ ] 每日中文趋势推送（定时任务）
- [ ] 网页版：贴链接出解读
- [ ] 浏览器插件：GitHub 页面内一键中文解读

## 许可证

MIT，见 [LICENSE](LICENSE)。

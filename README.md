# gh-zh · GitHub 项目中文解读

看不懂英文 GitHub 项目？刷 Trending 不知道哪个值得点开？

gh-zh 是一个零依赖的 Python 小工具，帮你把 GitHub 项目变成中文能看懂的样子：

- **单项目中文解读（独立模式）**：贴一个仓库链接，直接输出中文报告——干什么的、README 要点、值不值得用、适合谁。**不需要 AI 助手、不需要任何 key**，下载就能用。
- **趋势榜中文筛选层**：抓 GitHub Trending，简介自动译成中文，每项标注分类（资源清单 / AI / 金融 / 游戏 / 前端 / 安全 / 数据 / 运维 / 工具），只看你关心的领域。
- **README 要点清洗**：自动跳过广告、赞助、社交链接段落，优先提取目录、功能列表和安装命令（命令保留原文不翻译），截断按段落完整性。
- **术语词典**：awesome list → 精选清单、repository → 仓库、framework → 框架等常见词预替换，翻译后修正机翻腔。
- **主动检索批量找工具**：告诉它你需要什么（如「自托管相册」「AI 视频生成」），中英文需求都行，批量搜索 GitHub 返回候选列表——星数、许可证、更新时间、中文简介、匹配关键词，自动过滤归档/低星/长期未更新，按星数+活跃度综合排序。给 AI 助手用时：先 `search` 找候选，再对 Top 3 跑 `explain` 深挖对比，最后给推荐结论。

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

# 主动检索：按需求批量找工具（中文需求自动转英文关键词）
python3 ghzh.py search "自托管相册"
python3 ghzh.py search "ai video generation" --limit 10 --lang python
python3 ghzh.py search "量化回测" --min-stars 10   # 小众领域降低星数门槛
```

## 演示输出

趋势榜按兴趣过滤（真实输出，2026-12-29）：

```text
$ python3 ghzh.py trending --filter ai,game --limit 3
# GitHub Trending 今日榜

1. [0x0funky/agent-sprite-forge] — ★ 10,371 · 1,490 stars today · Python · AI/游戏
   代理技能可将请求转化为 2D 游戏艺术：角色、动作、地图，现在您可以在浏览器中玩整个游戏。
2. [Thysrael/Horizon] — ★ 22,373 · 1,851 stars today · Python · AI
   📡您的个人AI新闻雷达。噪音更少，信号更多。
3. [thisnick/agent-wechat] — ★ 3,294 · 873 stars today · Rust · AI/工具
   开源微信桌面替代客户端、CLI、API 和 AI 代理
```

单项目解读直接输出中文报告：元数据表 + 中文简介 + README 要点（中文）+ 规则化判断（成熟度 / 活跃度 / 许可证可商用性）+ 适合人群。

## 独立模式说明

默认就是独立模式：英文简介和 README 要点经免费翻译通道（Google 免费翻译接口，MyMemory 回退）译成中文，术语（GitHub / API / CLI 等）和代码会保护不乱译；「值不值得用」由规则分析元数据生成（星数、更新时间、许可证等）。翻译通道是非官方免费接口，可能被限流，失败时自动回退英文原文并标注。想要更深入的解读，加 `--ai` 用 DeepSeek 增强；只想要素材给 AI 助手用，加 `--material`。趋势榜不想翻译加 `--no-translate`。

## AI 增强解读（可选）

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
| `resource` | awesome 精选清单 / 资源汇总 |
| `ai` | AI / LLM / Agent / 大模型相关 |
| `finance` | 金融 / 量化 / 交易 / 加密货币 |
| `game` | 游戏 / Unity / Unreal / Godot |
| `web` | 前端 / React / Vue / 浏览器扩展 |
| `security` | 安全 / 漏洞 / 渗透测试 |
| `data` | 数据集 / 数据库 / 数据分析 |
| `devops` | Kubernetes / Docker / 部署运维 |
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
- [x] 独立模式：无 AI / 无 key 直接出中文报告
- [x] 主动检索：按需求批量找候选工具（中英文需求）
- [ ] 每日中文趋势推送（定时任务）
- [ ] 网页版：贴链接出解读
- [ ] 浏览器插件：GitHub 页面内一键中文解读

## 许可证

MIT，见 [LICENSE](LICENSE)。

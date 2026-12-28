# gh-zh · 给 AI 用的 GitHub 中文工具

中文开发者用 GitHub 的全流程烦恼：想找工具不知道搜什么、英文项目看不懂、趋势榜不知道挑哪个、找到项目不会部署。gh-zh 一次打通——**说需求找项目 → 看懂 → 一句话部署到本地**，专为 AI 助手设计，也可独立使用。从发现到部署，全流程中文。

## 四大功能

🔍 **找工具 `search`**
说出需求就能批量找：「自托管相册」「量化回测」，中文自动转英文关键词，GitHub 官方 API 实时搜索，自动过滤归档 / 低星 / 停更项目，按星数 + 活跃度综合排序，候选列表带中文简介。

📖 **看懂项目 `explain`**
贴仓库链接，抓取元数据 + README 并清洗广告噪音，输出结构化素材供 AI 解读：干什么的、解决什么问题、怎么装、值不值得用、适合谁。无 AI 时独立模式直接生成中文报告（免费翻译 + 规则判断），配大模型 key 可增强（DeepSeek/OpenAI/Claude/自定义接口）。

🚀 **一键部署 `deploy-plan`**
检索到想要的项目后，跟 AI 说「部署到本地」即可：先生成部署计划（安装命令原文、端口、环境变量、依赖、难度、风险提示），确认后克隆到独立目录按计划部署（优先 Docker Compose），验证启动并报告访问地址与停止/删除方法。安全层写死：只部署点名项目、危险命令检出拦截、密钥停下来问用户、不 sudo 不改系统配置。

📈 **刷榜挑项目 `trending`**
每日 GitHub 趋势中文版，简介自动翻译，按 AI / 金融 / 游戏 / 工具等分类，支持兴趣过滤，扫一眼就知道哪个值得点开。

## 为什么用它

- **零依赖**：纯 Python 标准库，一条命令运行
- **免注册免 key**：开箱即用，可选 token 提限额
- **为 AI 而生**：附 Muse 技能，贴链接自动解读、说需求自动找工具、说「部署到本地」自动部署（先出计划确认，安全层写死）
- **中文优先**：术语保护翻译，GitHub / API / 代码不乱译

## 适合谁

用 AI 助手（Muse / Claude Code 等）的中文开发者、0 基础想找开源工具的人、每天刷 GitHub 趋势的人。

---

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
python3 ghzh.py deploy-plan immich-app/immich   # 部署计划：命令/端口/环境变量/风险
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

默认就是独立模式：英文简介和 README 要点经免费翻译通道（Google 免费翻译接口，MyMemory 回退）译成中文，术语（GitHub / API / CLI 等）和代码会保护不乱译；「值不值得用」由规则分析元数据生成（星数、更新时间、许可证等）。翻译通道是非官方免费接口，可能被限流，失败时自动回退英文原文并标注。想要更深入的解读，加 `--ai` 用大模型增强（DeepSeek/OpenAI/Claude/自定义接口任选）；只想要素材给 AI 助手用，加 `--material`。趋势榜不想翻译加 `--no-translate`。

## AI 增强解读（可选，多供应商）

加 `--ai` 直接用大模型生成中文解读，不用再粘贴给别的 AI。支持四种供应商，任选其一设置 key 即可（只设一个时自动识别）：

| 供应商 | key 环境变量 | 默认模型 | 说明 |
|---|---|---|---|
| DeepSeek | `DEEPSEEK_API_KEY` | `deepseek-chat` | 在 platform.deepseek.com 申请 |
| OpenAI | `OPENAI_API_KEY` | `gpt-4o-mini` | ChatGPT 会员额度不能当 API key 用，需单独的 API key |
| Claude | `ANTHROPIC_API_KEY` | `claude-sonnet-4-5` | Anthropic Messages API |
| 自定义 | `GHZH_AI_API_KEY`（本地可免） | 须指定 | 任意 OpenAI 兼容接口：Kimi、通义、本地 Ollama 等 |

```bash
export DEEPSEEK_API_KEY=你的key        # 或 OPENAI_API_KEY / ANTHROPIC_API_KEY
python3 ghzh.py explain anthropics/skills --ai

# 自定义接口（如本地 Ollama，免 key）
export GHZH_AI_PROVIDER=custom
export GHZH_AI_BASE_URL=http://localhost:11434/v1
export GHZH_AI_MODEL=qwen2.5
python3 ghzh.py explain anthropics/skills --ai
```

可选环境变量：

| 变量 | 作用 |
|---|---|
| `GHZH_AI_PROVIDER` | 指定供应商：`deepseek` / `openai` / `claude` / `custom`（不设则按已设置的 key 自动探测，多个时优先 DeepSeek） |
| `GHZH_AI_MODEL` | 指定模型名（`--ai-model` 参数可覆盖；DeepSeek 也兼容旧变量 `DEEPSEEK_MODEL`） |
| `GHZH_AI_BASE_URL` | 自定义接口地址（custom 必填，其他供应商也可覆盖默认地址） |
| `GITHUB_TOKEN` | 提高 GitHub API 限额（不设置也能用，每小时 60 次） |

命令行也可临时指定：`--ai-provider claude --ai-model 模型名`。无 key 或调用失败时自动回退独立模式并中文提示，不会报错中断。key 只从环境变量读取，不硬编码、不打印。

## 作为 Muse 技能使用

仓库里带了 Muse 技能文件 `skills/github-zh/SKILL.md`。装到你的 Muse 技能目录后：把 GitHub 链接贴给 Muse，它自动抓素材中文解读；说「帮我找 XX 工具」，它批量检索候选并深挖对比推荐；问「今天 GitHub 有什么火的」，它抓趋势榜按你的兴趣过滤；看中项目说「部署到本地」，它先生成部署计划给你确认，再克隆部署验证并报告访问地址。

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
- [x] 大模型直连中文解读（DeepSeek/OpenAI/Claude/自定义 OpenAI 兼容接口）
- [x] 独立模式：无 AI / 无 key 直接出中文报告
- [x] 主动检索：按需求批量找候选工具（中英文需求）
- [x] 部署到本地：部署计划提取 + AI 部署工作流（安全确认）
- [ ] 每日中文趋势推送（定时任务）
- [ ] 网页版：贴链接出解读
- [ ] 浏览器插件：GitHub 页面内一键中文解读

## 许可证

MIT，见 [LICENSE](LICENSE)。

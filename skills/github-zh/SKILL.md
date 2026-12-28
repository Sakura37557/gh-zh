---
name: github-zh
description: GitHub 项目中文解读、主动检索与一键部署。用户贴 GitHub 仓库链接、问某个开源项目是干什么的、问 GitHub 趋势/有什么火的项目、说「帮我找 XX 工具/有没有做 XX 的开源项目」、或说「部署到本地/把这个装上/跑起来」时使用。先用 ghzh.py 抓素材/批量找候选，再用中文解读对比，术语保留英文。
---

# github-zh — GitHub 项目中文解读

适用 gh-zh 0.1.0（`python3 ghzh.py --version` 可查）。

目标用户看不懂英文 README，刷 Trending 不知道哪个值得点。你的任务是当中文筛选层 + 解读层。

## 单项目解读

用户贴 GitHub 链接或 owner/repo 时：

```bash
python3 <仓库路径>/ghzh.py explain <owner/repo 或链接>
```

拿到素材后，用中文输出（专业术语保留英文），结构固定：

1. **干什么的**：一句话说清。
2. **解决什么问题**：替谁省了什么事。
3. **怎么装/怎么用**：最短上手路径。
4. **值不值得用**：结合星数、更新时间、许可证给明确结论，不含糊。
5. **适合谁**：哪类人值得点开，哪类人跳过。

## 趋势榜

用户问「GitHub 有什么火的/最新开源项目」时：

```bash
python3 <仓库路径>/ghzh.py trending --filter ai,finance,game
```

按用户兴趣选 filter（默认 ai,finance,game）。输出时把每项英文简介翻成一句话中文，标注分类和星数，并挑出最值得看的 2-3 个说明理由。不要只贴英文原样。

## 主动检索：帮我找工具

用户说「帮我找 XX 工具」「有没有做 XX 的开源项目」「我需要一个 XX」时，不要凭记忆推荐，先批量检索：

```bash
# 需求中英文均可，中文自动转英文关键词
python3 <仓库路径>/ghzh.py search "自托管相册" --limit 10
python3 <仓库路径>/ghzh.py search "ai video generation" --limit 10 --lang python
```

工作流（固定三步）：

1. **批量找候选**：跑 `search`，拿到按星数+活跃度+关键词匹配综合排序的候选列表（已过滤归档/低星/长期未更新）。需求太宽泛时先问清场景，或拆成 2-3 个具体需求分别搜。
2. **深挖 Top 3**：对前 3 名逐个跑 `explain <owner/repo> --material` 抓素材，对比功能、成熟度、许可证、部署难度。
3. **给推荐结论**：明确推荐 1 个首选 + 理由，列备选及各自适合谁；不要只贴列表。数字以脚本抓取为准，注明数据日期。

参数：`--min-stars` 调质量门槛（小众领域降到 0-10）、`--max-age-days` 调活跃度过滤、`--sort updated` 看最新动态。

## 部署到本地

用户说「部署这个/部署到本地/把这个装上/跑起来」时，按固定流程执行：

1. **先出计划**：跑 `python3 <仓库路径>/ghzh.py deploy-plan <owner/repo>`，拿到部署方式、命令原文、端口、环境变量、依赖、难度和风险提示。
2. **汇报并确认**：向用户汇报要装什么、开什么端口、需要哪些密钥、预估难度；用户确认后才动手。计划里检出的危险命令（curl|bash、sudo、rm -rf、--privileged 等）必须单独点名，默认不执行，先检查脚本内容并说明。
3. **隔离部署**：克隆到独立目录 `~/workspace/deployed/<repo>/`，优先 Docker Compose，其次官方安装命令；不污染系统目录。
4. **密钥停问**：密钥类环境变量（API_KEY/SECRET/TOKEN/PASSWORD 等）停下来问用户本人提供，绝不编造、绝不外传、绝不写进仓库或日志。
5. **验证启动**：查端口监听/进程/日志，确认服务真的起来了，再报告访问地址（如 http://localhost:<端口>）。
6. **报告收尾**：说明停止方法（如 `docker compose down`）和删除方法（删 `~/workspace/deployed/<repo>/` 及对应容器/卷）。

安全层（写死，不可跳过）：

- 只部署用户明确点名的项目，不自动连环安装、不顺带部署其他项目。
- 执行陌生脚本前先读内容；`curl | bash` 类命令默认拒绝，确需执行须用户逐项确认。
- 不 sudo、不改系统配置、不开放公网端口（除非用户明确确认）；服务默认只绑本机。
- 部署失败如实报告卡点和日志要点，不假装成功。

## 注意

- 脚本零依赖，仅标准库；网络失败时如实报告，不要编造项目信息。
- 星数等数字以脚本抓取为准，注明数据日期。
- 用户没明确说部署，就不要主动安装或运行项目代码，只做解读。

## AI 增强模式（--ai，多供应商）

`explain --ai` 可直连大模型生成解读，供应商任选：DeepSeek（`DEEPSEEK_API_KEY`）、OpenAI（`OPENAI_API_KEY`）、Claude（`ANTHROPIC_API_KEY`）、自定义 OpenAI 兼容接口（`GHZH_AI_PROVIDER=custom` + `GHZH_AI_BASE_URL` + `GHZH_AI_MODEL`，如 Kimi/通义/本地 Ollama）。只设一个 key 时自动识别；`--ai-provider/--ai-model` 可临时覆盖。无 key 或调用失败自动回退独立模式。key 只走环境变量，绝不硬编码或打印。

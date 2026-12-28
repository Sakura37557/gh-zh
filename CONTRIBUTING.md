# 参与贡献

欢迎 PR 和 issue。最容易上手的贡献：

- **补分类关键词**：`ghzh.py` 里的 `CATEGORY_KEYWORDS`
- **补中文需求词映射**：`search` 的中英文关键词表（自托管→self-hosted 这类）
- **补术语词典**：翻译保护词（awesome list→精选清单这类）
- **修 bug / 加功能**：先开 issue 说清场景再动手，避免白忙

## 约定

- 零第三方依赖：只用 Python 3.9+ 标准库，不引入 pip 包。
- 改动附测试：`python3 -m unittest discover -s tests` 全过再提交；测试保持离线（mock 网络）。
- key 只走环境变量，绝不硬编码、绝不打印、绝不提交进仓库。
- 部署相关改动不得削弱安全层（确认、危险命令拦截、密钥停问、不 sudo）。
- 提交信息一句话说清改了什么、为什么。

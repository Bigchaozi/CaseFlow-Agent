# 跨平台适配说明

案序采用“通用核心 + 技能规则 + 平台适配”的结构。`.kplugin` 和 `kimi.plugin.json` 是 Kimi 专用外层；`AGENT.md` 与技能目录才是可迁移的核心。

| 目标环境 | 使用方式 | 当前限制 |
|---|---|---|
| Kimi Web / Work | 安装 Kimi 插件，加载 `caseflow-litigation` 技能 | 文件能力取决于当前会话 |
| Kimi Claw | 迁移或同步技能内容 | 不等同于安装完整 Kimi 插件 |
| Claude / Claude Code | 使用 `AGENT.md`、技能目录及 `adapters/claude/CLAUDE.md` | 按客户端当前技能机制配置 |
| OpenAI Codex（Code X） | 将 `AGENT.md` 接入 `AGENTS.md`，技能复制到 `.agents/skills/` | 需要终端与文件写入能力才能生成 DOCX |
| Gemini Gem | 将 `AGENT.md` 放入自定义说明，提供技能和五份参考规则 | 文件与代码执行能力取决于当前账户和客户端 |
| Gemini CLI | 将 `AGENT.md` 复制为 `GEMINI.md`，在项目中读取技能目录 | 个人账号如已迁移至 Antigravity CLI，应使用对应入口 |
| Google Antigravity | 技能复制到工作区 `.agents/skills/`，在 Customizations 中确认 | 规则入口与调用方式以当前客户端为准 |
| WorkBuddy | 桌面版上传或创建 Skill；企业智能体配置 System Prompt 并挂载技能 | 脚本、依赖和输出目录必须存在于实际运行工作区 |
| 通用自定义智能体 | 将 `AGENT.md` 放入系统提示词，将参考规则放入知识库 | 不自动获得 OCR、DOCX 或持久化能力 |
| MCP 客户端 | 当前无需 MCP；未来可接独立 MCP Server | 当前版本没有可安装的 MCP 服务 |

## 迁移检查清单

1. 确认目标工具能够读取用户上传的文件格式。
2. 配置通用核心和五份参考规则，而不只是复制一句角色提示。
3. 需要固定版式 DOCX 时，一并迁移 `scripts/` 中的样式 JSON、内容结构和生成脚本，并安装项目声明的依赖。
4. 检查目标工具是否会自动执行外部动作；如有，保留用户确认机制。
5. 使用 `evals/cases.json` 做基础回归，尤其是“未上传文件不得声称已识别”。
6. 使用完全虚构或脱敏材料，不上传真实案件隐私。
7. 不将平台界面截图、品牌图标或第三方凭证混入开源仓库。

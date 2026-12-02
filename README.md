# 案序 CaseFlow Agent

一个以**事实、证据和程序边界**为基础的开源案件工作流智能体。当前版本面向中国大陆物业服务合同纠纷，覆盖从法院材料上传到案件归档的完整闭环。

项目发起人与维护署名：**RenChao**  
开源许可证：**MIT**  
当前版本：**0.3.2**  
开源仓库：**https://github.com/Bigchaozi/CaseFlow-Agent**

## 为什么做案序

通用聊天模型可以生成一份看似完整的法律文书，但案件工作真正困难的是：

- 哪些内容来自证据，哪些只是某一方主张；
- 哪个金额对应哪个面积、单价和期间；
- 哪份证据能证明什么，又不能证明什么；
- 新材料出现后，哪些表格和文书需要一起更新；
- 哪些诉求属于本案，哪些需要另行程序处理；
- 正式文书能否稳定复用指定版式，而不是每次重新排版。

案序把这些问题变成明确的工作流、识别状态、生成脚本和交付检查，而不是只提供一段写作提示词。

## 当前能力

- 识别和登记传票、应诉通知、起诉状、上诉状、证据目录及附件；
- 区分“已辨认、待核对、无法确认、不适用”；
- 提取开庭、答辩、举证和履行等时间事项；
- 建立案件事实底稿、时间线、证据卡片和争议焦点矩阵；
- 复核面积、单价、期间、违约金、诉讼费和已付款项；
- 起草答辩状、质证意见、证据目录、庭审提纲和庭后补充意见；
- 按固定基准生成正式 DOCX：A4、指定页边距、宋体／Times New Roman、正文 14 磅与 1.75 倍行距、分级标题、页眉和居中页码；
- 管理裁判分析、判决履行、后续争议和案件归档；
- 在新材料出现时回流更新所有受影响成果。

## 使用要求

1. **提供实际材料与目标**：可上传或粘贴传票、起诉状、证据目录及附件，并说明当前处于一审、二审、庭后还是履行阶段。只有任务描述而没有材料时，案序会先列出材料缺口，不会假装已经读取附件。
2. **运行环境具备相应能力**：材料识别依赖所用 AI 工具的图片、PDF 或 DOCX 读取能力；在本地重新生成 DOCX 需要 Python 3.12（运行测试）和 Node.js 18 或更高版本（运行生成脚本），并安装 `package-lock.json` 锁定的依赖。
3. **核对关键事实与期限**：当事人、案号、法院、金额、日期和证据页码应由用户根据原件复核；开庭、答辩、举证和上诉期限不能仅凭模型识别结果处理。
4. **保护案件隐私**：公开演示、 issue、pull request 和评测样例只能使用完全虚构或充分脱敏的材料；不要提交真实姓名、住址、身份证号、联系方式、账户、真实案号或法院材料扫描件。
5. **明确授权外部动作**：向法院提交、联系对方、发布材料、创建提醒或调用第三方服务，需要用户另行明确要求并由实际运行环境提供对应能力。

## 适用场景

- 收到传票、应诉通知和起诉状后，盘点材料、诉讼请求、期限与缺口；
- 物业费调价、面积、期间、违约金、租户代缴和已付款项的事实与金额核验；
- 一审或二审答辩状、质证意见、证据目录和争议焦点整理；
- 庭前准备庭审提纲、发问问题、举证说明与风险提示；
- 庭后补充意见、裁判文书分析、履行事项和后续争议分流；
- 新材料到来后，同步更新受影响的时间线、金额、证据链和文书。

暂不直接适用于劳动、租赁、买卖等其他案件类型；扩展前需要增加对应领域规则和评测，不能直接套用物业争议结论。

## 最终输出结果

| 工作阶段 | 主要结果 | 默认形式 |
| --- | --- | --- |
| 材料接收 | 材料清单、识别状态、页码坐标、缺失与待核对项 | 对话内结构化清单或表格，可整理为 Markdown |
| 事实与程序 | 期限任务表、事实底稿、时间线、诉请与金额复核表 | 对话内表格，可整理为 Markdown |
| 证据与争点 | 证据卡片、证明目的与边界、质证意见、争议焦点矩阵 | 对话内表格或文书草稿 |
| 一审／二审应诉 | 民事答辩状、证据目录、代理或质证要点 | 对话文本；正式文书可生成 DOCX |
| 庭审与庭后 | 庭审提纲、发问清单、庭后补充意见、裁判分析 | 对话文本或 Markdown；正式文书可生成 DOCX |
| 履行与归档 | 履行清单、后续事项、案件进度与归档摘要 | 对话内清单或表格 |

正式 DOCX 使用仓库内固定法律文书样式，并对生成后的页面、字体、字号、段落、页眉、页码和分页进行检查。对话表格和 Markdown 用于分析与协作；DOCX 用于正式文书交付。案序不会把对话中的草稿伪称为已经向法院提交的文件，也不会虚构发送记录或回执。

## 能力边界

案序用于材料整理和文书辅助，不替代执业律师的独立判断，不承诺诉讼结果，不会自行对接法院系统或自动对外提交材料。

当前版本不内置外部 MCP 服务，不需要额外授权。实际图片、PDF、DOCX 识别与生成能力取决于运行它的 AI 工具；无法读取或生成时必须明确说明，不得猜测或伪造完成结果。固定 Word 样式保证生成参数一致，不代表不同内容会具有相同页数，也不替代对案件事实和法律内容的核验。

## 项目结构

```text
caseflow-agent/
├── AGENT.md                        # 平台无关的智能体核心说明
├── kimi.plugin.json                # Kimi 插件适配清单
├── package.json                    # 可复现的 DOCX 生成依赖
├── locales/                        # 插件市场中英文文案
├── skills/
│   └── caseflow-litigation/
│       ├── SKILL.md                # 触发规则与核心工作流
│       ├── references/
│       │   ├── material-intake.md  # 上传识别与页码坐标
│       │   ├── closed-loop.md      # 完整案件闭环与回流规则
│       │   ├── dispute-rules.md    # 常见争议与程序边界
│       │   ├── drafting-quality.md # 文书规则与质量检查
│       │   └── word-style.md       # 固定 Word 版式与使用规则
│       └── scripts/
│           ├── legal_style.json    # 页面、字体、段落精确参数
│           ├── create_legal_docx.js# 正式文书生成脚本
│           └── sample_content.json # 完全虚构的生成输入
├── adapters/                       # 其他 AI 工具适配说明
├── examples/                       # 虚构文本与 DOCX 样式演示
├── evals/                          # 可复用的模型评测场景
├── tests/                          # 仓库与 DOCX 参数自动校验
└── .github/workflows/              # GitHub Actions 自动校验
```

## 在 Kimi 中使用

### 已创建个人插件

在 Kimi 中进入“插件 → 自定义 → 我创建的”，找到“案序 CaseFlow Agent”，安装后在会话中使用。已经安装旧版时，在插件页面选择 0.3.2；发布新版不会替你自动切换所选版本。

插件清单中的第一条预填提示词为：

```text
把你手头上的资料都给我，我来帮你干活
```

选择插件后是否自动填入输入框取决于当前客户端；如果没有自动填入，可直接复制这句话，再上传或粘贴案件材料。

### 从 GitHub 仓库导入

在 Kimi Work 中打开 Plugin Builder，发送：

```text
把这个 GitHub 仓库导入为个人插件：https://github.com/Bigchaozi/CaseFlow-Agent
```

转换完成后，进入个人插件页安装。也可以直接使用发布包中的 `.kplugin` 文件进行分发和校验，具体入口以当前 Kimi 版本为准。

## 在其他 AI 工具中使用

### 通用聊天智能体

1. 将 `AGENT.md` 作为系统提示词、角色说明或自定义指令；
2. 将技能目录中的五份参考规则作为知识文件上传；
3. 需要实际 Word 输出时，同时提供 `scripts/` 中的样式、生成脚本和运行依赖；
4. 使用 `examples/脱敏演示.md` 验证识别、计算和边界控制；
5. 不要把“已配置提示词”等同于“已经具备文件识别或正式文档生成能力”，仍需运行环境提供相应工具。

### Claude / Claude Code

参考 `adapters/claude/CLAUDE.md`，将通用核心和技能目录接入项目。不同客户端的技能安装方式可能不同，需按当前客户端文档配置。

### OpenAI Codex（Code X）

1. 克隆仓库并用 Codex CLI 或 IDE 扩展打开项目根目录。
2. 将 `AGENT.md` 复制为根目录的 `AGENTS.md`，让 Codex 自动读取持久项目指令；也可以在 Codex 配置中把 `AGENT.md` 加入 `project_doc_fallback_filenames`，避免维护两份副本。
3. 将 `skills/caseflow-litigation/` 完整复制到 `.agents/skills/caseflow-litigation/`。必须保留 `SKILL.md`、`references/` 和 `scripts/` 的相对结构。
4. 启动 Codex，使用 `/skills` 确认已发现 `caseflow-litigation`，再发送“把你手头上的资料都给我，我来帮你干活”，并上传实际材料或虚构演示。
5. 需要生成 DOCX 时，允许 Codex 在项目终端安装锁定依赖并运行生成脚本；没有终端或文件写入能力时，只能交付文本草稿。

官方说明：[Codex 项目指令](https://developers.openai.com/codex/agent-configuration/agents-md) · [Codex Skills](https://developers.openai.com/codex/customization/overview)

### Gemini

**方式一：Gemini 网页版／Gem**

1. 新建 Gem，命名为“案序 CaseFlow Agent”，将 `AGENT.md` 的角色、工作流和边界要求粘贴到自定义说明。
2. 将 `skills/caseflow-litigation/SKILL.md` 和五份 `references/` 规则作为配套资料提供；先用 `examples/脱敏演示.md` 测试，不要直接使用真实案件材料做公开演示。
3. Gem 是否能读取附件、运行代码和生成 DOCX 取决于当前账户与客户端能力。不能实际运行生成脚本时，不得声称已经生成正式 Word 文件。

**方式二：Gemini CLI**

1. 克隆仓库，在项目根目录将 `AGENT.md` 复制为 `GEMINI.md`。
2. 在项目根目录启动 `gemini`，要求它读取 `skills/caseflow-litigation/SKILL.md`，并按任务需要加载 `references/` 中的规则。
3. 需要 DOCX 时，在项目终端运行 `npm ci` 和 `npm run build:sample` 验证虚构示例；真实文书仍须使用已确认的内容 JSON。
4. 如果当前 Google 账号已被引导至 Antigravity CLI，直接使用下一节，不必重复配置 Gemini CLI。

官方说明：[Gemini CLI 与 GEMINI.md](https://github.com/google-gemini/gemini-cli)

### Google Antigravity

1. 将仓库作为工作区打开，把 `skills/caseflow-litigation/` 完整复制到 `<工作区根目录>/.agents/skills/caseflow-litigation/`。
2. 在 Agent 侧栏的 **Customizations** 中确认技能已被发现；将 `AGENT.md` 中需要长期生效的角色、隐私和人工确认要求加入工作区规则，或明确要求 Agent 开始任务前先读取该文件。
3. 发送 `/caseflow-litigation` 可显式调用技能，也可以直接发送案件整理任务，由 Agent 根据技能描述自动选择。
4. 首次使用先运行虚构演示；需要 DOCX 时，保留技能内脚本并在本地终端安装项目依赖。

官方说明：[Antigravity Agent Skills](https://antigravity.google/docs/skills/)

### WorkBuddy

**桌面版／个人工作区**

1. 下载并解压完整项目，在 WorkBuddy 的技能入口上传或创建自定义 Skill，名称使用 `caseflow-litigation`。
2. 优先保留并上传完整的 `skills/caseflow-litigation/` 目录。如果当前版本只接受单个 `SKILL.md`，先创建技能，再将五份 `references/` 文件放入同一工作区，并要求按需读取；不能只复制一句角色提示来代替完整工作流。
3. 将 `AGENT.md` 放入可用的自定义指令或工作区说明；没有独立指令入口时，在首次任务中明确要求先读取 `AGENT.md` 和 `SKILL.md`。
4. 先提供 `examples/脱敏演示.md` 做只读测试。生成 DOCX 需要 WorkBuddy 当前工作区能够访问项目脚本、安装 Node.js 依赖并写入文件，否则只输出可复制的文本结果。

**企业智能体**

1. 进入“企业后台 → 企业智能体”，新建 Agent 并填写名称“案序 CaseFlow Agent”。
2. 将 `AGENT.md` 的核心内容填入 **System Prompt**，在“技能／专家”中添加自定义 `caseflow-litigation` 技能后发布。
3. 在 Runtime 或工作区中保留 `references/`、`scripts/`、`package.json` 和 `package-lock.json`；需要 DOCX 时提供 Node.js 18 或更高版本的运行环境。

官方说明：[WorkBuddy 企业智能体](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/CloudAgent)

以上平台都应先通过虚构演示验证“未收到文件不得假装识别、金额必须复算、正式文书必须实际生成并校验”。不同客户端的按钮和技能入口可能调整，以各自当前官方文档为准。

### MCP 客户端

当前版本是纯智能体指令、技能与文档生成项目，不需要 MCP。后续如果接入案件数据库、文件存储、通知或外部服务，应新增独立 MCP Server，而不是把账号凭证写入提示词或插件清单。

## 快速演示

使用 `examples/脱敏演示.md` 中的虚构材料，向智能体发送：

```text
请只读识别这批虚构演示材料，整理诉讼请求、金额差异、证据边界和待确认事项，不要起草答辩状
```

打开 `examples/案序文书样式示例.docx`，可以查看固定版式的三页虚构示例。所有主体、事实和金额均完全虚构，不构成法律意见。

本地重新生成该示例：

```bash
npm install
npm run build:sample
```

生成真实文书时，复制 `skills/caseflow-litigation/scripts/sample_content.json` 的字段结构，以已经确认的案件内容替换全部虚构值，并通过 `CASEFLOW_CONTENT` 指定新 JSON。不得把虚构演示值留在正式文书中。

## 质量验证

在本地运行：

```bash
python3 -m unittest discover -s tests -v
```

测试检查仓库结构、JSON、技能元数据、引用路径、固定样式参数，以及实际 DOCX 内的页面、字体、标题、行距、缩进、页眉和页码。GitHub Actions 会重新安装依赖、生成虚构 DOCX，并对新生成文件运行同一组检查；当生成源文件变化时，构建工作流会重新生成并提交虚构示例。

Kimi 发布前还会执行 DOCX 包结构验证和逐页渲染检查。模型行为评测场景位于 `evals/cases.json`，需要在目标 AI 工具中逐项运行；静态测试和文档验证通过，不代表模型效果已经通过全部回归测试。

## 面试展示

`面试项目说明.md` 提供了项目背景、设计决策、架构、演示路径和真实性边界，可直接作为作品集案例底稿。

## 参与和扩展

当前优先完善物业纠纷案件闭环。扩展到劳动、租赁、买卖或其他民事案件前，应新增独立领域规则、评测场景和隐私检查，不应直接复用物业争议结论。

提交内容前，请确保不含真实姓名、住址、身份证号、电话号码、案号、账户、法院材料扫描件或其他未脱敏信息。

## License

本项目采用 [MIT License](LICENSE)。引用第三方服务、法律数据库或文档工具时，仍需遵守对应服务条款。

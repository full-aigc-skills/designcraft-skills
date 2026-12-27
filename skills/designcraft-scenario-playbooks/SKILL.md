---
name: designcraft-scenario-playbooks
description: 用 DesignCraft 排版活动海报、串接简报、双页说明、活表格、品牌文案修订、溢出修复、出血审阅稿和交互阅读链接时使用，提供逐步 CLI/MCP 方法、参数及实际输出检查。适合核对受影响页面、框链和最小字号，尤其要避免给整份文件统一缩字。
license: Apache-2.0
---

# DesignCraft 排版场景

## 快速开始

- “简报文字溢出了，帮我判断先串接还是调版心。”
- “只检查排版方法选择所需的受影响页面、框链和最小字号，先给我缺项清单。”
- “帮我复核排版方法选择，重点排查是否给整份文件统一缩字，按证据逐项说明。”

## 能力边界说明

排版人员什么时候用本技能？需要排版方法选择时，个人直接说目标。团队可补充偏好（字号下限）、保留项和复核人代号。

- **擅长**　检查受影响页面、制定排版方法选择步骤、复核最小字号。
- **需补材料**　受影响页面不明时给样本或说明；框链有歧义时给范围；最小字号未定时先给方案。
- **不适用**　代替印厂签样，请提交可复核的样张和印前问题表。不覆盖未确认原件，改用副本；不代发成品，改交本地预览。

**禁止行为与隐私**　最小权限。未发布文案、姓名和链接地址用代号替换。不上传源文件，不记录凭据或无关原文。共享前复查隐藏内容。禁止猜测数据或编造成功。

## 工作流

### Step 1　确认意图
有现成素材先检查，问做法时只给步骤，要求实作时核对工具与写入范围。
### Step 2　检查输入
核对成品尺寸、页序和链接素材。信息不足先按只读假设列方案，再问会改变结果的缺项。
### Step 3　安排顺序
多项任务先保全页码和链接素材，再处理影响判断的输入，最后调整偏好。
### Step 4　按下文操作
只检查时保持只读。需要改动时先确认范围，另存副本后做最小变更。
### Step 5　验证结果
只读请求只汇报观测。实际执行后，另存工程，重开逐页检查并比对导出。说明判断依据，缺证据标待核。

## 具体操作

从[8条具体流程](references/workflows.md)选任务，[recipes.json](references/recipes.json)提供有序参数，[命令证据](references/command-evidence.json)与[GitHub来源](references/sources.json)分别记录实际方法和工作流参考。文案、页面及示例数据是原创演示，不执行InDesign JSX。

## 先确认单位和范围

先运行`designcraft-cli --version`及`commands`；CLI不随本技能安装，缺失时按[官方发行说明](https://github.com/storytold/designcraft/releases)选择系统版本并遵守安装授权。本文原生0.8命令与插件Web桥可能不同，实际宿主先读schema。用font.list检查本次使用字体；本例采用运行时自带的Source Serif 4 / Source Sans 3，不默认要求系统安装商业字体。

坐标、字号、出血均为点，1毫米=72/25.4点。rect=[左,上,右,下]，不是[x,y,宽,高]。frame.create.spread从0，图中位置是跨页坐标；file.exportPdf.pages按1开始的页面位置，不能混用。text.select.anchor/focus是UTF-8字节，不能把中文字符数直接当偏移。

## 同会话MCP与独立CLI

编辑器就绪后用同一个MCP服务的execute逐步调用，具体封装以tools/list为准。先创建文本框，保存真实返回的id/story，再传给后续方法；inspect_document、get_story和render_page核对结构与页面。独立CLI文件操作不能证明内嵌编辑器同步。

手册capture为返回值命名，`{"$ref":"title.story"}`必须绑定实际值，不能原样发给CLI/MCP。CLI原生支持`$N.story`等引用，可用[编译脚本](scripts/write_script.py)生成：`python write_script.py --recipes recipes.json --scene event-poster --output steps.json`，两个输入路径换成本技能实际路径。随后`designcraft-cli script steps.json --save new.designcraft --export review.pdf --export exchange.idml`。编译脚本只重排引用，不执行排版；所有业务仍由原生CLI完成。

已有文档编译加`--existing`再用`script steps.json --in input.designcraft --save new.designcraft`。该模式跳过newDocumentOnly并重排引用，仍须先调整本次位置、页数、故事和样式冲突；不能把完整新文档示例原样塞入已有版面。不要手工只删file.new而保留旧$N编号。MCP直接使用实际返回值；只有CLI脚本的引用解析器会解释$N。

## 结果与交付

每次输出采用未占用的新路径；原生CLI不会替你防止覆盖。保留可编辑.designcraft和需要的IDML、PDF。重开查询document.inspect、story.get、table.get；检查预检issues，不靠退出码或文件头宣称完整交付。溢出修复先证明确有overset，再检查修复后消失且内容未删；字体、行距、图片和分页变化后重新检查。

模板中的assertions只适用于示例输入。逐页查看实际PDF，核对阅读顺序、数据、换行和对象覆盖。出血与PDF导出成功不代表CMYK、PDF/X、印厂或无障碍验收。交互PDF含注释也不代表目标网站可用，示例URL必须替换。

## 技能商店场景经验

遇到先规划阅读顺序再排页、长文按故事流排版、把印前发现转成待处理项时，读取[商店工作流适配](references/market-workflows.md)，使用对应的Craft方法和实际结果检查。上游技能不作为运行依赖。

## main开发候选

将SVG导入原生版式、交付可编辑PPTX、使用Flex模块排版或跨文档加载样式时，先读[main新增工作流与版本边界](references/main-workflows.md)。完整新增和变化参数单独记录，不把目录数量当作实际验收。

## Gotchas（常见误区）

1. **范围不清**　先答“暂按只读处理，缺少受影响页面，请给脱敏样本或可访问位置”。不要只贴报错。
2. **给整份文件统一缩字**　先查断开的文字框，按局部问题选择续排方法。
3. **只在当前电脑检查字体**　对照字体清单、替换告警和目标环境字形。
4. **中途断开**　先查当前状态、输出和最后保存点。无法判断时标记结果未知，不自动重放。
5. **只看成功提示**　先核实最小字号，再给处理范围、可复核位置和未完成项。

## FAQ

**哪些信息必须先定？** 先确认受影响页面、框链和最小字号。只要建议时可用虚构例子。
**能改默认值吗？** 可以指定字号下限，和原要求冲突时先并列差异。
**最容易错在哪？** 给整份文件统一缩字。先查断开的文字框，按局部问题选择续排方法。
**如何独立检查？** 对照字体清单、替换告警和目标环境字形。
**超时能再来一次吗？** 先查当前状态、输出和最后保存点。无法判断时标记结果未知，不自动重放。
**团队交接看什么？** 交付处理范围、可复核位置和未完成项。本例逐项核对是否满足“能定位第一处溢出，修复后末句完整且其他栏顺序未变”。

遇到误用读[反例与修正](references/anti-patterns.md)，遇到缺项、冲突或交接读[进阶问答](references/faq-deep.md)。 试跑前可先看[带预期结果的请求](examples/review.json)。

# 排版导出的操作细节

## 首次使用

把 `SKILL_DIR` 设置为宿主实际加载的本 SKILL.md 所在绝对目录。
技能可独立安装到项目 `.agents/skills`、用户技能目录或插件缓存；不猜测兄弟目录，不修改技能文件。
用户请求已授权必要依赖时，公开 cli.py 自动校验并安装固定原生版本到用户数据目录；不使用 sudo，不修改 PATH。

```bash
: "${SKILL_DIR:?设置为本技能真实加载目录}"
python3 -I -B "$SKILL_DIR/scripts/cli.py" -- commands
```

需要只检查安装时：

```bash
python3 -I -B "$SKILL_DIR/scripts/bootstrap.py"
python3 -I -B "$SKILL_DIR/scripts/cli.py" -- --version
```

`--runtime-home` 或 CRAFT_RUNTIME_HOME 指定隔离运行时目录，放在 `--` 之前。
`--archive` 指向已有固定 ZIP，仍校验归档与二进制摘要。
安装失败返回 dependencySetup，不自动重试编辑或渲染；校验失败保留已有目录。
当前锁仅固定原生 CLI，发布快照与宿主自动发现仍须另行验证。

## 当前场景

先记录用户素材、目标、输出位置、尺寸／页码／格式及修改边界。
从原生目录查询真实参数，确认命令后执行；不虚构命令、不把本地源码的新接口当成固定制品已支持。
以下示例中的素材路径与输出位置必须替换成当前任务实际授权路径。

```bash
python3 -I -B "$SKILL_DIR/scripts/cli.py" -- run --in /absolute/path/input.designcraft --export /absolute/path/output.pdf
```

交付原生 .designcraft 工程、收集素材与字体许可清单、逐页预览及适用的 PDF／IDML／EPUB。重新打开原生工程核对页数、文字和链接素材；交换格式损失单独记录。

CLI 参数按 argv 传递，不执行 shell。原生命令可能具有文件写入和网络行为；仅在任务授权范围内使用。
执行失败先核对工程与输出，未知结果不重放写入。同路径输出需先保护已有文件。
命令查询或零退出不等于交付通过：检查实际文件、保存重开、内容与修改后的结果，另记录创作审阅。
运行时与技能安装、宿主技能发现、模型自然语言选用是分别验收的门禁。

结构化产物清单字段、重开核验记录和状态含义见本技能的 `references/artifact-manifest.md`。使用 `scripts/artifact_manifest.py` 校验清单与本地文件；`NOT_RUN` 表示只核对了产物身份，不能作为 AV-02 重开通过证据，也不能标记任务完成。

需要单独核对导出文件的可识别结构时，使用 `scripts/format_probe.py --file <绝对路径>`；格式检查覆盖范围及 `PASS`/`PARTIAL` 边界见 `references/format-checks.md`。探针结果不是视觉、内容、可编辑性、损失或原生支持验收。

逐页预览审阅记录和固定 rubric 见 `references/page-review.md`。仅在 AV-02 的工程重开通过后，使用 `scripts/page_review.py` 校验逐页预览摘要、审阅来源和独立结论；校验器绑定记录，不代替人或视觉模型实际审阅页面。

页/对象/Story 局部修订、受影响页面闭包和修订后导出身份重验见 `references/revision-evidence.md`；`scripts/revision_evidence.py` 校验两轮 AV-02/AV-03 证据、规范化对象快照和授权声明的一致性。它不执行原生编辑，也不证明这些声明真实发生；真实 CLI 目录与创作验收仍需单独完成。

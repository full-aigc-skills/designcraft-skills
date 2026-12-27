# 版面出版交付的操作细节

## 首次使用

把 `SKILL_DIR` 设置为宿主实际加载的本 SKILL.md 所在绝对目录。
技能可独立安装到项目 `.agents/skills`、用户技能目录或插件缓存；不猜测兄弟目录，不修改技能文件。
用户请求已授权必要依赖时，公开 cli.py 自动校验并安装固定原生版本到用户数据目录；不使用 sudo，不修改 PATH。

```bash
: "${SKILL_DIR:?设置为本技能真实加载目录}"
python3 -I -B "$SKILL_DIR/scripts/cli.py" -- commands
```

安装诊断和隔离运行时参数见执行前必读资料。

## 当前场景

先记录用户素材、目标、输出位置、尺寸／页码／格式及修改边界。
从原生目录查询真实参数，确认命令后执行；不虚构命令、不把本地源码的新接口当成固定制品已支持。
以下示例中的素材路径与输出位置必须替换成当前任务实际授权路径。

```bash
python3 -I -B "$SKILL_DIR/scripts/cli.py" -- commands
```

交付原生 .designcraft 工程、收集素材与字体许可清单、逐页预览及适用的 PDF／IDML／EPUB。重新打开原生工程核对页数、文字和链接素材；交换格式损失单独记录。

CLI 参数按 argv 传递，不执行 shell。原生命令可能具有文件写入和网络行为；仅在任务授权范围内使用。
执行失败先核对工程与输出，未知结果不重放写入。同路径输出需先保护已有文件。
命令查询或零退出不等于交付通过：检查实际文件、保存重开、内容与修改后的结果，另记录创作审阅。
运行时与技能安装、宿主技能发现、模型自然语言选用是分别验收的门禁。

## 路由范围

这是用户提出 DesignCraft 新建文档、页面设计、完整排版或出版目标时的唯一默认入口。即使用户只提到“两页”“可编辑文档”、新建文件，或尚未提交大纲，只要需要内容/版面规划，就先在本入口澄清内容、页面、素材、修改范围和交付物。`designcraft-cli-document` 只处理已有工程的单项生命周期操作，不负责创建空白工程或新文档。局部版面调整交给 `designcraft-cli-layout`（Install: `npx skills add full-aigc-skills/designcraft-skills --skill designcraft-cli-layout`），已有工程的明确导出交给 `designcraft-cli-export`（Install: `npx skills add full-aigc-skills/designcraft-skills --skill designcraft-cli-export`）。用户明确只问原生命令或安装诊断时，交给对应原子技能；无关请求不触发本技能。执行可能安装运行时、修改工程并写出产物；只有在授权路径内继续。未知执行结果先核对持久工程和回执，不自动重放写入。完成以保存并重开工程、核对导出及逐页审阅为准，命令成功不代表验收完成。

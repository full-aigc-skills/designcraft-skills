# 批量胸牌的操作细节

## 可执行入口

英文且内置字体覆盖输入时：`python3 <本技能目录>/scripts/build_badges.py --cli <designcraft-cli> --csv <输入.csv> --output-dir <不存在的输出目录>`。

中文：先`python3 <本技能目录>/scripts/fetch_font.py --directory <任务字体目录>`，按返回的fontFile调用上述入口并加`--font-file <字体路径>`。获取失败则停止，不把缺字输出记为成功。也可传入有使用权的字体和`--font-family`，但仍须真实预检。字体与许可证仅放任务目录，不依赖技能兄弟目录或全局安装。

输出包括可编辑模板、合并工程、PDF、逐页PNG及检查结果；失败时可能留下草稿和诊断文件，不应交付为通过。命令用argv，stdout为ASCII转义JSON以保留Windows中文路径。

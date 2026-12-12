# Realms of Exether × Tech & Res

[简体中文](#玩法改动) · [English guide](README.en.md) · [下载 / Releases](https://github.com/sleepyts/exether-tech-res-compat/releases/latest) · [更新记录 / Changelog](CHANGELOG.md) · [反馈 / Issues](https://github.com/sleepyts/exether-tech-res-compat/issues)

《维多利亚 3》1.15.x 的非官方联动补丁。把 Tech & Res 的资源和工业接入 Exether 的奇幻地图，保留魔法产业和当地历法。已在游戏 1.15.3 的本地文件上验证构建。

An unofficial Victoria 3 **1.15.x** patch that brings Tech & Res deposits and industry to Exether while preserving its magical industries and calendar. The build has been verified with game files from **1.15.3**.

**安装 / Installation**  
下载版本页的源码 ZIP，解压并安装下方列出的 Steam 订阅和 Python 3.9+。Windows 双击 `Build-Windows.cmd`，再将生成的 `dist/Exether_TechRes_115` 复制到游戏的用户模组目录。  
Download and extract the release source ZIP, install Python 3.9+ and the required Steam subscriptions, then run `Build-Windows.cmd` on Windows or `python3 build.py` on macOS/Linux. Copy the generated `dist/Exether_TechRes_115` folder into your Victoria 3 user mod directory. See the [English guide](README.en.md) for dependencies and load order.

**1.1.8** 为 38 类建筑补回 52 处生产方式栏目，包括神血矿藏的碳捕集和数据优化。飞机厂与空艇厂改为独立生产线。建议备份存档，重启游戏后读档检查飞机厂的选项。已核对文件，尚未进游戏实测。

## 玩法改动

- 天然气井四档在产气的同时分别产出 5、10、30、70 神血。工坊版和本地版均已适配工业原料、供暖、节油科技和相关军需。

- 九家通用公司将昔穹与 Tech & Res 的电力、重工业、采矿等产业连在一起。已整合地区的任一主营建筑达到 5 级即可满足该公司的产业条件。
- 炼油、燃油发电、制药等生产方式消耗神血，神血矿藏的高级钻井也产出神血。轻燃油、重燃油和润滑油保留各自的用途。
- AI 国家在市场缺货时会优先考虑首座媒体园区、电子元件厂、炼油厂和奇迹核心铸造厂。已有同类建筑或已开工时恢复常规评分。重启游戏并读取原存档即可生效。

- 在 Exether 的 716 个陆地地区上分配水、铜、铀、天然气等资源潜力，适配奇械工坊、药剂蒸馏厂等建筑的生产方式。
- 使用 1178–1378 年历，调整部分科技、人口日志和界面组件，停用面向现实地球国家的部分历史内容。
- 建筑每种职业的最低可容纳人群组数提高到 999。岗位资质、工资和盈利仍影响招聘。
- 恐惧沼泽完成「避世潜藏」后，如果「食物链顶端」与「吸血鬼禁食期」同时存在，可以通过决议解除禁食期。

## 构建

需要 Python 3.9 或更新版本，以及以下创意工坊文件。

| 订阅 | 用途 |
| --- | --- |
| [Community Mod Framework](https://steamcommunity.com/sharedfiles/filedetails/?id=3385002128) | 构建和游玩 |
| [Realms of Exether](https://steamcommunity.com/sharedfiles/filedetails/?id=3279217222) | 构建和游玩 |
| [Tech & Res](https://steamcommunity.com/sharedfiles/filedetails/?id=3472248460) | 构建和游玩 |
| [原实验性联动补丁](https://steamcommunity.com/sharedfiles/filedetails/?id=3594039791) | 构建时读取建筑与生产方式，游玩时保持禁用 |
| [牛奶汉化](https://steamcommunity.com/sharedfiles/filedetails/?id=2880069248) | 可选。已下载时会提取 Tech & Res 简中条目 |
| [昔穹国度汉化](https://steamcommunity.com/sharedfiles/filedetails/?id=3284862608) | 可选的 Exether 简体中文翻译 |

从上方「版本下载」下载 **Source code (zip)** 并解压。Windows 玩家安装 Python 3.9+ 后，双击 `Build-Windows.cmd` 即可按默认设置生成补丁。脚本会从 Steam 的库列表查找游戏和订阅目录。

也可以在解压后的目录打开终端手动构建：

```powershell
py -3 build.py
```

macOS 和 Linux 使用 `python3 build.py`。可选参数可以组合：

| 参数 | 用途 |
| --- | --- |
| `--vanilla-hiring` | 保留原版招聘人群数量规则 |
| `--steamapps "D:/SteamLibrary/steamapps"` | 手动指定游戏库 |
| `--workshop "E:/SteamLibrary/steamapps/workshop/content/529340"` | 手动指定订阅内容目录 |
| `--output <新目录>` | 指定输出目录。再次构建可使用新的输出位置 |

## 安装

将生成的 `dist/Exether_TechRes_115` 整个文件夹放到文档目录的 `Paradox Interactive/Victoria 3/mod/` 下。启动器中依次启用 Community Mod Framework、Realms of Exether、Tech & Res、昔穹国度汉化（如使用），最后启用本补丁。资源初始化在新开局时执行。已有存档可以使用招聘参数和满足条件的解除禁食期决议。

## 贡献者 / Contributors

**sleepyts** 发起了这个联动项目，提出玩法需求，在游玩中报告问题，并决定补丁的发布范围。**OpenAI Codex** 根据这些需求实现了补丁代码和构建工具，编写文档并执行构建验证。

**sleepyts** initiated the project, defined gameplay requirements, reported issues during play, and chose what to release. **OpenAI Codex** implemented the patch and build tools, wrote the documentation, and ran the build checks.

## 维护与许可

在 `mod/` 里直接编辑补丁自己的决议、定义和本地化。修改上游文件的合并逻辑在 `build.py`。提交问题时请附游戏版本、订阅和加载顺序，以及构建错误或游戏内复现步骤。

本项目的原创代码、配置和文档采用 [MIT 许可证](LICENSE)。游戏、上游 Mod 和翻译由各自作者提供，适用各自的许可条款。版本包分发构建工具和原创文件，使用时从本机安装内容生成完整补丁。

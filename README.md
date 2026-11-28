# Realms of Exether × Tech & Res

《维多利亚 3》1.15.x 的非官方联动补丁。本仓库提供构建脚本，从玩家本机安装的游戏和创意工坊订阅生成可供启动器加载的 Mod。已在 1.15.2 的本地文件上验证构建。

## 玩法改动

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
| [UNIPOLAR](https://steamcommunity.com/sharedfiles/filedetails/?id=3725477773) 和 [昔穹国度汉化](https://steamcommunity.com/sharedfiles/filedetails/?id=3284862608) | 可选。启用字体构建时需下载两者，游玩时可保持 UNIPOLAR 禁用 |

在项目目录打开终端。把示例路径换成安装游戏的 Steam 库路径。

```powershell
py -3 build.py --steamapps "D:/SteamLibrary/steamapps"
```

要同时生成中英混排的界面字体配置，请在上面命令末尾加上 `--ui-fonts`。如果创意工坊与游戏分属两个库，用 `--workshop "E:/SteamLibrary/steamapps/workshop/content/529340"` 指定订阅目录。重新构建时可用 `--output` 指定一个新的输出目录。

## 安装

将生成的 `dist/Exether_TechRes_115` 整个文件夹放到文档目录的 `Paradox Interactive/Victoria 3/mod/` 下。启动器中依次启用 Community Mod Framework、Realms of Exether、Tech & Res、昔穹国度汉化（如使用），最后启用本补丁。资源初始化在新开局时执行。已有存档可以使用招聘参数和满足条件的解除禁食期决议。

上游 Mod、翻译与字体素材归各自作者所有。仓库只分发构建工具和配置，游戏脚本及字体文件由构建工具在本机读取。

# Changelog

## 1.1.7

常规发电厂在接入国家电网和升级现代电网时，会沿用各地区原来的发电方式，只要新法律允许对应配方。例如，燃煤电厂会切到并网燃煤。魂能工厂也有两档并网配方，每级分别产出 12 魂能和 13 国家电力，或 3 魂能和 22 国家电力。

已有存档重启后可使用。若升级前就已发生配方回退，可在建筑面板重新选择原燃料。已核对发行包和两阶段的六类配方映射，尚未进游戏实测。

When a national grid goes online or is modernized, each conventional power plant keeps its existing generation method if the corresponding recipe is available. Coal plants continue burning coal. Anima plants now supply 12 local and 13 national electricity per level on the national grid, or 3 local and 22 national on the modern grid.

Restart and reload to use the patch. If a prior grid transition already changed a plant’s fuel, reselect the original fuel in the building panel. The package and six generation methods at both grid stages were checked against the game scripts. In-game testing is pending.

## 1.1.6

- 天然气井四档伴生原油改为等量神血（5、10、30、70），三个经济基础档位的原油产出也改为神血。17 个工业配方直接指定神血投入，保留成品燃料及原有替代量。
- 工坊版和本地完整版均已适配供暖、节油科技、能源建筑 AI、商品筛选、相关军需和造舰成本。
- Gas wells now yield 5/10/30/70 godsblood alongside their usual gas. The three economic baseline tiers also supply godsblood. Seventeen industrial methods use godsblood directly and retain refined fuels and signed substitutions.
- Both the Workshop and full local builds switch heating, efficiency technologies, energy AI, goods filters and relevant military and ship costs to the Exether commodity.

## 1.1.5

- 神血矿藏的内燃机井架直接产出 100 神血。水平钻井、水力压裂和二氧化碳强化开采也改为直接指定神血产出。
- Combustion derricks now produce 100 godsblood directly. Horizontal drilling, hydraulic fracturing and enhanced recovery also specify godsblood as their output.

## 1.1.4

- 修复舰队海域分配。选中舰队并指定海军任务后，右键海域节点即可添加或移除该海域。重启游戏后可继续原存档。
- Updated sea-node controls for Victoria 3 1.15.2. Select a fleet and its naval mission, then right-click a sea node to add or remove the region. Restart the game to use the update in an existing campaign.

## 1.1.3

- Industry now buys godsblood wherever its production methods called for crude oil. Advanced drilling at godsblood deposits also yields godsblood. Refinery fuel outputs and the heavy-fuel substitution retain their original quantities.
- 炼油、燃油发电、制药等生产方式改用神血，神血矿藏的高级钻井也统一产出神血。成品燃油产量和重燃油替代配方沿用原有数值。

- Added nine generic companies for the Exether map. Their charters pair Exether industries with Tech & Res power generation, advanced manufacturing, pharmaceuticals, publishing and resource extraction. Each industry requirement can be met with one level 5 core building in an incorporated state.
- 新增九家昔穹地图通用公司，涵盖电力、云银冶金、核心电子、魔药制药、航空、出版、深井钻探、战略矿业和魂塑机械。已整合地区的任一主营建筑达到 5 级，即满足该公司的产业条件。

## 1.1.2

- AI countries give their first media park, electronics industry, oil refinery and thaumacore foundry a higher construction score when their market has unmet demand. The bonus ends once construction starts. Existing campaigns pick up the rules after restarting the game.
- AI 国家在市场缺货时会优先考虑国内第一座媒体园区、电子元件厂、炼油厂和奇迹核心铸造厂。同类建筑开始施工即停止加分。重启游戏后可继续使用原存档。

## 1.1.1

- Simplified the build options and optional dependencies.

## 1.1.0

- Steam library discovery and a double-click Windows build entry point. Explicit game and Workshop paths remain supported.
- The base mod files are now editable under `mod/`. Optional translations are assembled locally from installed subscriptions.
- Added `--vanilla-hiring` for players who prefer the base game's workforce group limits. The default remains 999.
- Added English installation instructions and an MIT license for the project's original work.

## 1.0.0

- Initial compatibility builder for Victoria 3 1.15.x. Includes Exether resource deposits, industrial production methods, calendar and UI fixes, and the decision to end the vampire fast.

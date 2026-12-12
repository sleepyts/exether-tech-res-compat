# Realms of Exether × Tech & Res

[中文](README.md) · [Download](https://github.com/sleepyts/exether-tech-res-compat/releases/latest) · [Changelog](CHANGELOG.md) · [Report an issue](https://github.com/sleepyts/exether-tech-res-compat/issues)

Unofficial compatibility patch for Victoria 3 **1.15.x**, built against **1.15.3**. It places Tech & Res deposits on the Exether map, integrates industrial and magical production methods, adapts dates to the 1178–1378 calendar, and fixes UI and technology references. The default patch raises the workforce group setting to 999 and lets a country end its vampire fast after completing the Masquerade.

**1.1.8** restores 52 production group links across 38 building types, including carbon capture and data optimization at godsblood rigs. Aircraft factories and airship yards now have separate production lines. Back up your save, restart and reload, then check the aircraft factory settings. File checks passed. In-game testing is pending.

Nine generic companies connect Exether industries with Tech & Res power, manufacturing, mining and other sectors. One level 5 core building in an incorporated state satisfies a company's industry requirement. Refineries, oil-fired power plants and other industrial users consume godsblood, and advanced drilling at godsblood deposits produces it. Gas wells yield 5/10/30/70 godsblood alongside their normal gas output. Heating, fuel efficiency technologies and military costs also use godsblood. Refined fuels and lubricants retain their uses.

AI countries prioritize their first media park, electronics industry, oil refinery and thaumacore foundry when their market has unmet demand. The bonus ends when a matching building exists or is under construction. Restart the game and reload an existing campaign to use these rules.

## Install

1. Install Python 3.9+ and download the Steam subscriptions listed below.
2. Download **Source code (zip)** from the latest release and extract it. On Windows, double-click `Build-Windows.cmd`. Alternatively run `py -3 build.py` on Windows or `python3 build.py` on macOS or Linux.
3. Copy the complete generated `dist/Exether_TechRes_115` folder into the game's user-data `mod` directory. On Windows this is under `Documents/Paradox Interactive/Victoria 3/`.
4. Enable **Community Mod Framework → Realms of Exether → Tech & Res → optional Exether Chinese translation → this patch**, in that order. Leave the original experimental compatch disabled. Start a new campaign for initial map deposits. The hiring setting and the conditional end-fast decision also work with existing saves.

| Subscription | Use |
| --- | --- |
| [Community Mod Framework](https://steamcommunity.com/sharedfiles/filedetails/?id=3385002128), [Realms of Exether](https://steamcommunity.com/sharedfiles/filedetails/?id=3279217222), [Tech & Res](https://steamcommunity.com/sharedfiles/filedetails/?id=3472248460) | Required for building and playing |
| [Experimental compatch](https://steamcommunity.com/sharedfiles/filedetails/?id=3594039791) | Build input for buildings and production methods |
| [Chinese localization](https://steamcommunity.com/sharedfiles/filedetails/?id=2880069248) | Optional. The builder includes the Tech & Res translations if installed |
| [Exether Chinese translation](https://steamcommunity.com/sharedfiles/filedetails/?id=3284862608) | Optional Simplified Chinese translation for Exether |

## Build options

The builder detects Steam libraries from the client. Use `--steamapps PATH` for a custom game library or `--workshop PATH` for the directory ending in `workshop/content/529340`. Add `--vanilla-hiring` to keep the base game's workforce group rules. Use `--output PATH` for a fresh output directory when rebuilding.

## Contributors

**sleepyts** initiated the project, defined gameplay requirements, reported issues during play, and chose what to release. **OpenAI Codex** implemented the patch and build tools, wrote the documentation, and ran the build checks.

## Development

Edit the original decisions, defines, and localization in `mod/`. Edit `build.py` for changes to upstream integration. When reporting an issue, include the game version, load order, and either the build error or steps to reproduce the in-game behavior.

Original code, configuration, and documentation are available under the [MIT License](LICENSE). Third-party game files, mods, and translations retain their respective terms. The builder reads those files from local installations.

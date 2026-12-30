<div align="center">

<img src="https://gongxliang.github.io/Claude-paper/assets/readme-logo.png" width="112" height="112" alt="Claude Paper Theme 折纸虎鲸图标" />

# Claude Paper Theme

**面向 Orca 的 5 套暖调主题（「素宣 / 松烟」纯色、「竹笺 / 墨竹」纸纹、「玄墨」超深 OLED）、455 枚原创文件图标与四组内置中英文字体**

[![Check](https://img.shields.io/github/actions/workflow/status/GongXLiang/Claude-paper/check.yml?branch=main&label=check)](https://github.com/GongXLiang/Claude-paper/actions/workflows/check.yml)
[![License](https://img.shields.io/github/license/GongXLiang/Claude-paper?label=license)](LICENSE)
[![Release](https://img.shields.io/github/v/release/GongXLiang/Claude-paper?label=release&color=D97757)](https://github.com/GongXLiang/Claude-paper/releases)
[![Orca](https://img.shields.io/badge/Orca-%3E%3D1.4.255-266BA6)](https://orca.dev/plugins/gongxliang/claude-paper)

[Orca 社区商店](https://orca.dev/plugins/gongxliang/claude-paper) · [在线预览](https://gongxliang.github.io/Claude-paper/zh-CN.html) · [安装与设置](#安装与设置) · [更新日志](CHANGELOG.md)

[English](README.md) | **简体中文**

</div>

![Claude Paper Theme 在 Orca 中的整体效果](https://gongxliang.github.io/Claude-paper/assets/cover.png)

> [!IMPORTANT]
> **使用纸纹主题（`竹笺 (Light Grain)` / `墨竹 (Dark Grain)`）必看：请将「背景不透明度」设为 `0.78`（推荐 `0.75–0.80`）。**
>
> Orca 默认的**背景不透明度为 `1.0`（完全不透明）**，会彻底遮住底层 `960 × 960` 无缝纸纹与淡金竹叶，导致 `竹笺` / `墨竹` 看上去与纯色 `素宣` / `松烟` 几乎没有区别。请在 **设置 → 外观 → 终端 → 高级** 中将**背景不透明度**（Background opacity）调至 **`0.78`（`0.75–0.80`）**，也可以在设置里直接搜索 `opacity`；**窗口和侧边栏**中的**侧边栏外观**保持**默认**（避免浅色侧栏混色发灰）。由于 Orca 将原生对话的不透明度下限限制在 `0.80` 附近，设在 **`0.75–0.80`** 正好能让终端与对话以接近 **1:1** 的均衡质感透出竹帘横纹/棉纤维与淡金竹叶，而侧栏、代码编辑器、差异审阅、卡片和输入框仍保持 100% 不透明。纯色版 **`素宣 (Light)`**、**`松烟 (Dark)`** 和超深 **`玄墨 (Dark OLED)`** 均无壁纸，无需调整不透明度。

## 安装与设置

需要 Orca 1.4.255 或更高版本，可直接前往[社区商店](https://orca.dev/plugins/gongxliang/claude-paper)安装，也可以在终端执行：

```sh
orca plugin install GongXLiang/Claude-paper --json
```

安装完成后，打开「设置 → 外观」依次选好：

- **界面 → 浅色主题**：`Claude Paper · 素宣 (Light)`（默认纯色），或 `Claude Paper · 竹笺 (Light Grain)`（纸纹）
- **界面 → 深色主题**：`Claude Paper · 松烟 (Dark)`（默认纯色）、`Claude Paper · 墨竹 (Dark Grain)`（纸纹），或 `Claude Paper · 玄墨 (Dark OLED)`（超深暖炭纯色，无壁纸）
- **终端配色**：主题下方如果出现「使用主题配色」，点一下即可选中 **1:1 严格同名**的终端主题
- **界面 → 图标主题**：`Claude Paper · 纸折图标`
- **界面 → 界面字体**：`WenKai Paper`（或 `IBM Plex Sans`）
- **终端 → 字体家族**：`Maple Mono CN`（或 `IBM Plex Mono`），编辑器默认跟随终端字体
- **终端 → 高级 → 背景不透明度**（仅 `竹笺` / `墨竹`）：`0.78`（`0.75–0.80`），同时「窗口和侧边栏」中的「侧边栏外观」保持「默认」

### 5 套主题命名与 1:1 终端镜像

纯色日常版排在浅色、深色各自首位，新安装默认即选中 `素宣` / `松烟`；全部既有主题 `id` 与字体 `family` 保持不变，老用户升级零破坏。5 套终端主题与对应应用主题逐字同名，确保 Orca 的「使用主题配色」在每一套下都能精确匹配。

| 主题名称 | 明暗 | 风格 | 核心色阶（`背景` / `框架` / `内容` / `卡片`） | 终端配色文件 |
| --- | --- | --- | --- | --- |
| `Claude Paper · 素宣 (Light)` | 浅色 | 纯色（默认） | `#F8F7F4` / `#F1F0EC` / `#F8F7F4` / `#FFFFFF` | `terminal-light.json` |
| `Claude Paper · 竹笺 (Light Grain)` | 浅色 | 纸纹（建议 `0.78`） | `#F8F7F4` / `#F1F0EC` / `#F8F7F4` / `#FFFFFF` | `terminal-light.json` |
| `Claude Paper · 松烟 (Dark)` | 深色 | 纯色（默认） | `#161513` / `#1B1A18` / `#201F1D` / `#242320` | `terminal-dark.json` |
| `Claude Paper · 墨竹 (Dark Grain)` | 深色 | 纸纹（建议 `0.78`） | `#161513` / `#1B1A18` / `#201F1D` / `#242320` | `terminal-dark.json` |
| `Claude Paper · 玄墨 (Dark OLED)` | 深色 | 超深纯色（无壁纸） | `#040303` / `#0F0E0D` / `#0F0E0D` / `#151311` | `terminal-dark-oled.json` |

「编辑器主题」保持「与应用主题相同」，换成其他选项会改用别的代码配色。Orca 不会自动改动你原本的字体，所以字体需要手动选一次。

如果想保留截图里那套独立的暖纸对话配色，在「设置 → 聊天界面」中保持「匹配终端外观」关闭即可；偏爱聊天区域直接跟随终端时，再按需打开。

## 界面预览

点击任意图片都可以打开对应场景的 2880 × 1800 原始无标注截图。

### 终端与对话纸纹对照

[![竹笺模式下终端与原生对话的连续纸纹及 0.78 背景不透明度提示](https://gongxliang.github.io/Claude-paper/assets/store-paper-light.png)](https://gongxliang.github.io/Claude-paper/assets/cover-scene-light-large.png)

同步提供[墨竹（深色纸纹）](https://gongxliang.github.io/Claude-paper/assets/store-paper-dark.png)（[2880 × 1800 原图](https://gongxliang.github.io/Claude-paper/assets/cover-scene-large.png)），以及 [TSX 编辑器与对话分屏](https://gongxliang.github.io/Claude-paper/assets/chat-light-large.png)。

### 双智能体终端协作

[![墨竹模式下 Claude Code 与 Codex 左右分屏协作](https://gongxliang.github.io/Claude-paper/assets/agents-dark.png)](https://gongxliang.github.io/Claude-paper/assets/agents-dark-large.png)

同步提供[竹笺（浅色纸纹）](https://gongxliang.github.io/Claude-paper/assets/agents-light-large.png)效果。

### 文件树、代码着色与差异审阅

| 竹笺 · 文件与预览 | 墨竹 · TSX 代码与差异分屏 |
| --- | --- |
| [![Orca Markdown 预览与展开文件树（竹笺）](https://gongxliang.github.io/Claude-paper/assets/files-light.png)](https://gongxliang.github.io/Claude-paper/assets/files-light-large.png) | [![墨竹模式下左侧 DateBadge.tsx TSX 着色与右侧 analyze.py 差异分屏](https://gongxliang.github.io/Claude-paper/assets/store-code-diff-dark.png)](https://gongxliang.github.io/Claude-paper/assets/store-code-diff-dark-large.png) |

更多截图：[竹笺并排差异](https://gongxliang.github.io/Claude-paper/assets/diff-light-large.png) · [墨竹并排差异](https://gongxliang.github.io/Claude-paper/assets/diff-dark-large.png) · [墨竹文件树](https://gongxliang.github.io/Claude-paper/assets/files-dark-large.png)

## 文件图标

目录图标全部统一为柔和的牛皮纸金棕色，只区分收起与展开两种状态，把色彩留给里面的文件本身。

![明暗双模式下的部分文件图标与牛皮纸文件夹](https://gongxliang.github.io/Claude-paper/assets/icons.png)

图标库为 340 个常用扩展名和 115 个固定文件名各绘制了一枚矢量图标，包含 `package.json`、`Dockerfile`、`.gitignore`、`.env`、`Cargo.toml` 和 `pyproject.toml` 等常见工程文件。另有 49 种相关文件沿用同一工具或语言的图标，例如 `SKILL.md`、`.mcp.json`、`eslint.config.ts`、`Podfile` 和 `.zshrc`。Orca 会优先匹配完整文件名，再按最长后缀匹配，因此 `format.test.js` 和 `types.d.ts` 会分别显示测试与声明图标，普通脚本保持语言图标，未收录类型则回退到中性纸页图标。

[全部图标映射](icons/COVERAGE.md) · [JSON 清单](icons/catalogue.json)

## 字体与终端适配

插件内置四组开源字体，均采用 SIL OFL 1.1 协议，生僻字会自动回退到系统字体。界面字体推荐 `WenKai Paper`，它裁剪自霞鹜文楷 GB（LXGW WenKai GB v1.530），收录 6,765 个汉字，覆盖 GB2312 一、二级汉字、《通用规范汉字表》一级字和项目用字。另附 `IBM Plex Sans` 供偏爱无衬线风格的用户切换。代码与终端字体推荐 `Maple Mono CN`（v7.9，收录 3,765 个汉字），支持中英 2:1 等宽对齐和编程连字，另附 `IBM Plex Mono` 可选。完整的子集说明、校验值与许可原文见 [fonts/README.md](fonts/README.md)。

在终端配合方面，使用 Claude Code 时可以在「设置 → 外观 → 终端」中开启「Claude Code 跟随终端主题」，让它同步跟随终端色板。如果使用 Codex CLI，可以按 [extras/codex/README.md](extras/codex/README.md) 安装配套语法主题，再通过 `/theme` 手动选择 `claude-paper-light` 或 `claude-paper-dark`。

## 覆盖范围

| 范围 | 说明 |
| --- | --- |
| 应用、对话、编辑器与差异 | 5 套主题（浅/深纯色、浅/深纸纹、超深 OLED），各含 79 项 Orca 配色令牌，适配 Orca 1.4.310+ 的 E′ 胶囊标签与圆角分屏卡片 |
| 代码高亮 | 26 组编辑器语法高亮规则，细分 JS、TS、JSX、TSX 和 JSON 语法 |
| 文件与文件夹图标 | 455 枚文件图标、中性默认图标与统一开合文件夹，共 507 条映射 |
| 终端色板 | 5 套 1:1 同名终端主题（复用 `terminal-light`、`terminal-dark` 及新建 `terminal-dark-oled`），覆盖背景、前景、光标、选区与 16 色 ANSI 色板 |
| 内置字体 | `WenKai Paper`、`IBM Plex Sans`、`Maple Mono CN`、`IBM Plex Mono` |
| 不干预部分 | CLI 程序自行输出的 24 位真彩色、窗口布局与宿主功能开关 |

## 致谢与许可

[更新日志](CHANGELOG.md) · [维护说明](DEVELOPMENT.md) · [设计记录](DESIGN.md) · [截图说明](https://github.com/GongXLiang/Claude-paper/blob/site/docs/MEDIA.md) · [历史版本](https://github.com/GongXLiang/Claude-paper/releases)

- 字体来源：`WenKai Paper` 裁剪自落霞孤鹜（LXGW）的开源字体 [LXGW WenKai GB](https://github.com/lxgw/LxgwWenkaiGB)，其上游基于 [Klee](https://github.com/fontworks-fonts/Klee)；`Maple Mono CN` 来自 subframe7536 的 [maple-font](https://github.com/subframe7536/maple-font)；`IBM Plex Sans` 与 `IBM Plex Mono` 来自 [IBM Plex](https://github.com/IBM/plex)，均遵循 SIL OFL 1.1 协议。
- 配色参考：早期明暗层次与令牌整理参考了社区项目 [open-claude-ui](https://github.com/Caho1/open-claude-ui)。
- 展示网页与图标：在线展示页使用 GSAP 与 ScrollTrigger，许可说明见 [docs/vendor/NOTICE.txt](https://github.com/GongXLiang/Claude-paper/blob/site/docs/vendor/NOTICE.txt)；折纸虎鲸标识来源见 [docs/IDENTITY.md](https://github.com/GongXLiang/Claude-paper/blob/site/docs/IDENTITY.md)。

插件代码与原创 SVG 采用 MIT 协议开源，内置字体保留各自的 SIL OFL 1.1 许可。本项目为独立社区主题，与 Anthropic、Stably 无官方隶属关系。

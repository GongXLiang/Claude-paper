<div align="center">

<img src="docs/assets/readme-logo.png" width="112" height="112" alt="Claude Paper Theme 折纸虎鲸图标" />

# Claude Paper Theme

**面向 Orca 的暖纸与暖夜双模式主题、455 枚原创文件图标与四组内置中英文字体**

[![Check](https://img.shields.io/github/actions/workflow/status/GongXLiang/Claude-paper/check.yml?branch=main&label=check)](https://github.com/GongXLiang/Claude-paper/actions/workflows/check.yml)
[![License](https://img.shields.io/github/license/GongXLiang/Claude-paper?label=license)](LICENSE)
[![Release](https://img.shields.io/github/v/release/GongXLiang/Claude-paper?label=release&color=D97757)](https://github.com/GongXLiang/Claude-paper/releases)
[![Orca](https://img.shields.io/badge/Orca-%3E%3D1.4.255-2970AD)](https://www.onorca.dev/plugins/gongxliang/claude-paper)

[Orca 社区商店](https://www.onorca.dev/plugins/gongxliang/claude-paper) · [在线预览](https://gongxliang.github.io/Claude-paper/zh-CN.html) · [安装与设置](#安装与设置) · [更新日志](CHANGELOG.md)

[English](README.md) | **简体中文**

</div>

![Claude Paper Theme 在 Orca 中的整体效果](docs/assets/cover.png)

## 安装与设置

需要 Orca 1.4.255 或更高版本，可直接前往[社区商店](https://www.onorca.dev/plugins/gongxliang/claude-paper)安装，也可以在终端执行：

```sh
orca plugin install GongXLiang/Claude-paper --json
```

安装完成后，打开「设置 → 外观」依次选好即可：浅色主题与浅色终端选 `Claude Paper · 暖纸`，深色主题与深色终端选 `Claude Paper · 暖夜`，文件图标选 `Claude Paper · 纸折图标`。因为 Orca 不会自动改动你原本的字体配置，界面字体需要手动切到 `WenKai Paper` 或 `IBM Plex Sans`，终端与编辑器字体选 `Maple Mono CN` 或 `IBM Plex Mono`。

如果想保留截图里那套独立的暖纸对话配色，保持「匹配终端外观」关闭即可；偏爱聊天区域直接跟随终端底色时，再按需打开。

## 界面预览

点击任意图片都可以打开 2880 × 1800 的原始截图。

### 对话与代码分屏

[![暖纸模式下的原生 Chat、代码编辑器与文件树](docs/assets/chat-light.png)](docs/assets/chat-light-large.png)

同步提供[暖夜模式](docs/assets/chat-dark-large.png)效果。

### 双智能体终端协作

[![暖夜模式下 Claude Code 与 Codex 左右分屏协作](docs/assets/agents-dark.png)](docs/assets/agents-dark-large.png)

同步提供[暖纸模式](docs/assets/agents-light-large.png)效果。

### 编辑器与差异审阅

| 暖纸 · 编辑器 | 暖夜 · 差异审阅 |
| --- | --- |
| [![Orca 原生代码编辑器暖纸视图](docs/assets/editor-light.png)](docs/assets/editor-light-large.png) | [![Orca 原生差异审阅暖夜视图](docs/assets/diff-dark.png)](docs/assets/diff-dark-large.png) |

更多截图：[深色编辑器](docs/assets/editor-dark-large.png) · [浅色差异](docs/assets/diff-light-large.png) · [暖纸文件树](docs/assets/files-light-large.png) · [暖夜文件树](docs/assets/files-dark-large.png)

## 文件图标

目录图标全部统一为柔和的牛皮纸金棕色，只区分收起与展开两种状态，把色彩留给里面的文件本身。

![明暗双模式下的部分文件图标与牛皮纸文件夹](docs/assets/icons.png)

图标库覆盖 340 个常用扩展名和 115 个固定文件名，包含 `package.json`、`Dockerfile`、`.gitignore`、`.env`、`Cargo.toml` 和 `pyproject.toml` 等常见工程文件，每一项都有单独绘制的矢量轮廓。Orca 会优先匹配完整文件名，再按最长后缀匹配，因此 `format.test.js` 和 `types.d.ts` 会分别显示测试与声明图标，普通脚本保持语言图标，未收录类型则回退到中性纸页图标。

[全部 455 项图标映射](icons/COVERAGE.md) · [JSON 清单](icons/catalogue.json)

## 字体与终端适配

插件内置四组开源字体，均采用 SIL OFL 1.1 协议，生僻字会自动回退到系统字体。界面字体推荐 `WenKai Paper`，它基于霞鹜文楷 Lite 裁剪而成，保留了 3,759 个常用简体汉字，也同时附带 `IBM Plex Sans` 供偏爱无衬线风格的用户切换。代码与终端字体推荐 `Maple Mono CN`，支持中英 2:1 等宽对齐和编程连字，另附 `IBM Plex Mono` 可选。完整的子集说明、校验值与许可原文见 [fonts/README.md](fonts/README.md)。

在终端配合方面，使用 Claude Code 时可以在 Orca 外观设置中开启「Match Claude Code to Terminal Theme」，让它同步跟随终端色板。如果使用 Codex CLI，可以按 [extras/codex/README.md](extras/codex/README.md) 安装配套语法主题，再通过 `/theme` 手动选择 `claude-paper-light` 或 `claude-paper-dark`。

## 覆盖范围

| 范围 | 说明 |
| --- | --- |
| 应用、对话、编辑器与差异 | 79 项 Orca 配色令牌与 19 组编辑器语法高亮规则 |
| 文件与文件夹图标 | 455 枚文件图标、中性默认图标与统一开合文件夹，共 458 条映射 |
| 终端色板 | 背景、前景、光标、选区与 16 色 ANSI 色板 |
| 内置字体 | `WenKai Paper`、`IBM Plex Sans`、`Maple Mono CN`、`IBM Plex Mono` |
| 不干预部分 | CLI 程序自行输出的 24 位真彩色、窗口布局与宿主功能开关 |

## 致谢与许可

[更新日志](CHANGELOG.md) · [维护说明](DEVELOPMENT.md) · [设计记录](DESIGN.md) · [截图说明](docs/MEDIA.md) · [历史版本](https://github.com/GongXLiang/Claude-paper/releases)

- 字体来源：`WenKai Paper` 裁剪自落霞孤鹜（LXGW）的开源字体 [LxgwWenKai-Lite](https://github.com/lxgw/LxgwWenKai-Lite)，其上游基于 [Klee](https://github.com/fontworks-fonts/Klee)；`Maple Mono CN` 来自 subframe7536 的 [maple-font](https://github.com/subframe7536/maple-font)；`IBM Plex Sans` 与 `IBM Plex Mono` 来自 [IBM Plex](https://github.com/IBM/plex)，均遵循 SIL OFL 1.1 协议。
- 配色参考：早期明暗层次与令牌整理参考了社区项目 [open-claude-ui](https://github.com/Caho1/open-claude-ui)。
- 展示网页与图标：在线展示页使用 GSAP 与 ScrollTrigger，许可说明见 [docs/vendor/NOTICE.txt](docs/vendor/NOTICE.txt)；折纸虎鲸标识来源见 [docs/IDENTITY.md](docs/IDENTITY.md)。

插件代码与原创 SVG 采用 MIT 协议开源，内置字体保留各自的 SIL OFL 1.1 许可。本项目为独立社区主题，与 Anthropic、Stably 无官方隶属关系。

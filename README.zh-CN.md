# DocCase

[![PyPI](https://img.shields.io/pypi/v/doccase)](https://pypi.org/project/doccase/)
[![GitHub release downloads](https://img.shields.io/github/downloads/yangeddo-cpu/DOCCASE/total?label=GitHub%20downloads)](https://github.com/yangeddo-cpu/DOCCASE/releases)
[![Check](https://github.com/yangeddo-cpu/DOCCASE/actions/workflows/check.yml/badge.svg)](https://github.com/yangeddo-cpu/DOCCASE/actions/workflows/check.yml)
[![MIT](https://img.shields.io/badge/license-MIT-126451)](LICENSE)

[English](README.md) · [免安装版](https://github.com/yangeddo-cpu/DOCCASE/releases/download/v1.1.0/DocCase.html) · [反馈问题](https://github.com/yangeddo-cpu/DOCCASE/issues)

README 里写的是 `docs/start.md`，仓库里却是 `Docs/Start.md`。这样的链接在不区分大小写的 Mac 上能打开，推到 GitHub 后可能失效。DocCase 逐层检查本地链接和图片路径，指出文件、行号和建议写法。

## 快速开始

需要 Python 3.9 或以上版本。建议在虚拟环境中安装。

```sh
python3 -m pip install doccase
doccase .
```

![DocCase CLI demo](demo.svg)

默认只读。确认建议后，用 `doccase . --fix` 修复匹配唯一的大小写错误。缺失的文件需要手动处理。也可以下载 [单文件脚本](doccase.py)，运行 `python3 doccase.py .`。退出码 0 表示通过，1 表示发现问题，2 表示输入错误。

## 免安装网页版

[下载 DocCase.html](https://github.com/yangeddo-cpu/DOCCASE/releases/download/v1.1.0/DocCase.html)，双击用桌面浏览器打开。点击「运行示例」体验，或选择本地文件夹离线检查。输入 GitHub 公开仓库地址可通过 GitHub API 检查默认分支，最多 40 个 Markdown 文件，每个不超过 2 MB，受 GitHub 请求频率限制。网页检查常见行内相对路径，可导出静态 SVG 徽章。项目变化后需重新生成。修复和双语检查请使用命令行版。

## GitHub Action

[GitHub Marketplace · DocCase Markdown check](https://github.com/marketplace/actions/doccase-markdown-check)

将下方配置保存为 `.github/workflows/docs.yml`。路径缺失或大小写错误会导致检查失败，双语标题差异仅作提示。运行环境为 Ubuntu 和 Python 3.9 以上版本。

```yaml
name: Documentation
on: [push, pull_request]
permissions:
  contents: read
jobs:
  links:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: yangeddo-cpu/doccase-action@v1.1.0
        with:
          root: '.'
          bilingual: 'true'
```

## 离线报告

```sh
doccase . --html report.html
doccase . --bilingual
```

用浏览器打开生成的报告。每次请用新文件名，工具不会覆盖已有报告。分享前请检查其中的本地路径。得分是通过检查的本地引用占比，向下取整。重复引用分别计数，无引用时显示 N/A。

两个命令都会比较同目录下成对的文件，例如 guide.md 和 guide.zh-CN.md。只对比从行首开始、用一到六个井号加空白标记的标题层级顺序。差异仅作提示，不检查漏译或语义。

## 修复与 AI 配置文件

第一条命令只预览。建议先提交手头修改，再执行第二条命令，最后查看差异。

```sh
doccase .
doccase . --fix
git diff
```

仅在目标存在且大小写匹配唯一时修复，可能对中文和空格进行 URL 编码。工具逐个替换文件，完成后重新扫描。中途出错时，之前的修改会保留。缺失或匹配不唯一的路径仍需手动处理。

在 AGENTS.md 和 CLAUDE.md 中，额外检查用空白分隔的文件引用，例如 `@./docs/guide.md`。路径要带扩展名，不能含空格。不会解析自然语言或执行命令。跳过含 HTML 注释的行和缩进代码。

黄色表示修复建议，红色表示未解决的问题，绿色表示已修复或检查通过。可用 `--color always` 或 `--color never` 覆盖终端自动检测。自动模式支持 `NO_COLOR`。

## 检查范围

扫描 UTF-8 编码的 .md 文件，支持常见单行相对链接、图片、百分号编码和尖括号包裹的含空格路径。跳过围栏代码块、简单行内代码、外部网址和以斜杠开头的路径。不会验证锚点、Git 跟踪状态或引用式链接。复杂语法可能误报。遇到符号链接或越界路径时会报告并停止追踪该链接。

## 参与贡献

运行 `python3 -m unittest -v` 执行测试。反馈问题时请附上最小 Markdown 示例、文件目录结构和预期结果。

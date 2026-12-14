![DocCase](doccase.svg)

# DocCase

在 Mac 上能打开的 Markdown 链接，推到 GitHub 后可能因文件名大小写不一致而失效。DocCase 会逐层对照磁盘上的真实名称，给出修正建议。全程离线，默认只读。

[English](README.md) · [MIT 许可证](LICENSE)

[在线使用](https://doccase-yangeddo.slategrouse16.chatgpt.site/?lang=zh) · 支持中英文切换，本地文件无需上传。

## GitHub Action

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
      - uses: yangeddo-cpu/DOCCASE@v1.1.0
        with:
          root: '.'
          bilingual: 'true'
```

## 免安装网页版

[下载 DocCase.html](https://github.com/yangeddo-cpu/DOCCASE/releases/download/v1.1.0/DocCase.html)，双击用桌面浏览器打开。点击「运行示例」体验，或选择本地文件夹离线检查。输入 GitHub 公开仓库地址可通过 GitHub API 检查默认分支，最多 40 个 Markdown 文件，每个不超过 2 MB，受 GitHub 请求频率限制。网页检查常见行内相对路径，可导出静态 SVG 徽章。项目变化后需重新生成。修复和双语检查请使用命令行版。

## 安装命令行版

```sh
python3 -m pip install https://github.com/yangeddo-cpu/DOCCASE/releases/download/v1.1.0/doccase-1.1.0-py3-none-any.whl
doccase . --bilingual
```

建议使用虚拟环境，也可以按下方说明直接运行脚本。

## 快速使用

下载 [doccase.py](doccase.py)，用 Python 3.9 或更高版本运行，无需安装依赖。把最后一个参数换成项目根目录，省略时检查当前目录。

```sh
python3 doccase.py /path/to/repository
```

假设 README.md 第 8 行写的是 docs/setup.md，实际路径是 Docs/Setup.md，输出如下。

```text
README.md:8: docs/setup.md#install — case mismatch -> Docs/Setup.md#install
DocCase 1.1.0 | 0 fixed | 1 issue(s)
```

把链接改为箭头右侧的路径，再运行一次。退出码 0 表示通过，1 表示发现问题，2 表示输入错误。可参考 [GitHub Actions 配置](.github/workflows/check.yml)。

## 离线报告 · 0.3.0

```sh
python3 doccase.py . --html report.html
python3 doccase.py . --bilingual
```

用浏览器打开生成的报告。每次请用新文件名，工具不会覆盖已有报告。分享前请检查其中的本地路径。得分是通过检查的本地引用占比，向下取整。重复引用分别计数，无引用时显示 N/A。

两个命令都会比较同目录下成对的文件，例如 guide.md 和 guide.zh-CN.md。只对比从行首开始、用一到六个井号加空白标记的标题层级顺序。差异仅作提示，不检查漏译或语义。

## 0.2.0 新功能

第一条命令只预览。建议先提交手头修改，再执行第二条命令，最后查看差异。

```sh
python3 doccase.py .
python3 doccase.py . --fix
git diff
```

仅在目标存在且大小写匹配唯一时修复，可能对中文和空格进行 URL 编码。工具逐个替换文件，完成后重新扫描。中途出错时，之前的修改会保留。缺失或匹配不唯一的路径仍需手动处理。

在 AGENTS.md 和 CLAUDE.md 中，额外检查用空白分隔的文件引用，例如 `@./docs/guide.md`。路径要带扩展名，不能含空格。不会解析自然语言或执行命令。跳过含 HTML 注释的行和缩进代码。

黄色表示修复建议，红色表示未解决的问题，绿色表示已修复或检查通过。可用 `--color always` 或 `--color never` 覆盖终端自动检测。自动模式支持 `NO_COLOR`。

## 检查范围

扫描 UTF-8 编码的 .md 文件，支持常见单行相对链接、图片、百分号编码和尖括号包裹的含空格路径。跳过围栏代码块、简单行内代码、外部网址和以斜杠开头的路径。不会验证锚点、Git 跟踪状态或引用式链接。复杂语法可能误报。遇到符号链接或越界路径时会报告并停止追踪该链接。

## 参与贡献

运行 `python3 -m unittest -v` 执行测试。反馈问题时请附上最小 Markdown 示例、文件目录结构和预期结果。

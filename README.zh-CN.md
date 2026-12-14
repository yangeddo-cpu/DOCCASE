# DocCase

在 Mac 上能打开的 Markdown 链接，推到 GitHub 后可能因文件名大小写不一致而失效。DocCase 会逐层对照磁盘上的真实名称，给出修正建议。全程离线，只读文件。

[English](README.md) · [MIT 许可证](LICENSE)

## 快速使用

下载 [doccase.py](doccase.py)，用 Python 3.9 或更高版本运行，无需安装依赖。把最后一个参数换成项目根目录，省略时检查当前目录。

```sh
python3 doccase.py /path/to/repository
```

假设 README.md 第 8 行写的是 docs/setup.md，实际路径是 Docs/Setup.md，输出如下。

```text
README.md:8: docs/setup.md#install — case mismatch -> Docs/Setup.md#install
1 issue(s)
```

把链接改为箭头右侧的路径，再运行一次。退出码 0 表示通过，1 表示发现问题，2 表示输入错误。可参考 [GitHub Actions 配置](.github/workflows/check.yml)。

## 检查范围

扫描 UTF-8 编码的 .md 文件，支持常见单行相对链接、图片、百分号编码和尖括号包裹的含空格路径。跳过围栏代码块、简单行内代码、外部网址和以斜杠开头的路径。不会验证锚点、Git 跟踪状态或引用式链接。复杂语法可能误报。遇到符号链接或越界路径时会报告并停止追踪该链接。

## 参与贡献

运行 `python3 -m unittest -v` 执行测试。反馈问题时请附上最小 Markdown 示例、文件目录结构和预期结果。

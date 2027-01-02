# Quanta

[English](README.md) | 简体中文

> **已冻结（2026 年 12 月）。** Lumeri Quanta 已冻结：不再加新功能，`.qua` 格式停在第 4 版。
> Quanta 想做的事（内容按时间播放、停下来等观众、按选择分支）现在用普通 HTML 就能做到，
> 单独维持一种格式已经没有必要。规范和样片继续按 CC0 留在这里，代码继续按仓库的许可留在这里。

Lumeri Quanta 是下一代 PPT：会播放、会停下来等观众、会分支，也记得观众选过什么。一份
Quanta 作品就是一个 `.qua` 文件。

| 路径 | 内容 | 许可 |
|---|---|---|
| [`format/SPEC.md`](format/SPEC.md) | `.qua` 文件格式第 4 版（英文） | CC0 1.0 |
| [`format/examples/`](format/examples/) | 四个样片，都通过了 Lumeri 的校验 | CC0 1.0 |

只看规范就能写出 `.qua` 的读取器、写入器、播放器或转换器。Quanta 的排版引擎已经在
[`lumeri/quanta/`](../lumeri/quanta/)，画布渲染器 LumenFrame 在
[`lumenframe/`](../lumenframe/)。冻结之后，第 4 版的读取器、播放器和编辑器不会再放进这个仓库。

## 许可

[`format/`](format/) 里的一切都按 [CC0 1.0](format/LICENSE) 贡献给公有领域：可以用在任何产品里、
配任何许可，不用问，也不用署名。

Quanta 实现代码的许可及适用范围见仓库的 [LICENSE](../LICENSE) 和 [NOTICE](../NOTICE)。

产品页：[quanta.lumeri.io](https://quanta.lumeri.io/)

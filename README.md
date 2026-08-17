# log-analyzer

一个用于学习 CI/CD 的简单 Python 日志分析命令行工具。

## 功能

- 从文本文件读取日志
- 识别 `INFO` / `WARNING` / `ERROR` 三种级别
- 统计每种级别的日志数量
- 支持 `--level` 参数，只输出指定级别的日志详情
- 文件不存在时给出友好的错误信息

## 安装

```bash
pip install -e ".[dev]"
```

## 使用

```bash
log-analyzer path/to/app.log
log-analyzer path/to/app.log --level ERROR
```

## 测试

```bash
pytest
```

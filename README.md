# 入职前培训 实验包（学员）

这是一套只用于练习的小服务和数据。里面的名字、地址、密钥都是虚构的，不对应任何真实系统。

## 环境

- Python 3.10 或更高（只用标准库，不需要 pip install）
- Git、bash、curl。Windows 请用 WSL。
- 可选：Docker（Day 3 可以只读 compose.yaml，不强制运行）
- 一个 AI 编程助手（培训方提供账号）

## 目录

| 路径 | 内容 |
| --- | --- |
| `relay/` | 练习用的服务：接收库存流水事件，带鉴权、序号检查、日志和指标 |
| `tests/` | 单元测试和端到端测试 |
| `tools/` | 发送事件、计算 key 摘要、巡检和对账的脚本（部分要你完成） |
| `data/` | 练习数据：事件流、外部盘点表、访问日志、key 摘要文件 |
| `labs/` | 每个 workshop 的材料 |
| `templates/` | AI 任务单、PR 正文、变更单、事故记录、运行手册、AI 使用记录、日报 |

## 跑测试

```bash
python -m unittest discover -s tests -t .
```

Day 3 之前，`test_auth.py` 和 `test_server.py` 会失败，这是预期的：Workshop 3-1 由你实现 `relay/auth.py` 的 `verify()`。

## 启动服务（Workshop 3-1 完成之后）

```bash
export RELAY_LOG_FILE=relay.log
python -m relay.server
```

另开一个终端：

```bash
curl -s http://127.0.0.1:8080/healthz
export RELAY_API_KEY=lab-demo-key-7f3a      # 练习用 key，只在这个实验包里有效
python tools/send_events.py data/events_day1.jsonl
curl -s -H "X-Api-Key: $RELAY_API_KEY" http://127.0.0.1:8080/totals
curl -s http://127.0.0.1:8080/metrics
```

## 规则

- 密钥从环境变量读，不写进命令行参数、不写进代码、不提交到 git、不贴给模型。
- 没有采集到的值写 NOT COLLECTED，不写 0。
- 所有修改走分支和 PR，由人审阅后合并。
- 练习脚本只在 `sandbox/` 目录里创建和删除文件。

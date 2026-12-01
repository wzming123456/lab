# PR 描述：为 send_events.py 添加 --dry-run 预览模式

## 1. 改动原因
为了在不启动 relay 服务、不真实发出网络请求的情况下，测试并预览 `send_events.py` 发送的数据内容。防止开发调试阶段产生脏数据或引发连接报错。

## 2. 改前现象
- 脚本直接发起网络请求，若服务未启动会报 `Connection refused`。
- 无法直观看到发送的 payload 和 headers 结构。

## 3. AI 参与情况说明
- **AI 起草部分**：核心 `argparse` 参数解析、`--dry-run` 拦截逻辑、Header 脱敏代码均由 AI 生成。
- **人工检查与优化**：
  - 修复了 AI 代码中未考虑 Python 3.8 兼容性的类型注解报错。
  - 纠正了 AI 原版在 dry-run 模式下依然强制要求环境变量 `RELAY_API_KEY` 的缺陷。
  - 纠正了 AI 原版在 dry-run 模式下返回 `200` 成功状态码的误导性逻辑（现改为返回 `0`）。

## 4. 测试命令和结果
**测试命令**（不需要配置 RELAY_API_KEY）：
`python tools/send_events.py data/events_day1.jsonl --dry-run`

**测试结果**：
正常打印每条事件的 Body 及脱敏后的 Headers（X-Api-Key 显示为 `***`），无网络请求，无连接报错，输出结尾状态码为 `0 {"status": "dry-run simulated (no request sent)"}`。

## 5. 回滚方法
如果在主分支合并后发现异常，可执行：
`git revert <本次合并的 commit hash>`
# PR 描述：为 send_events.py 添加 --dry-run 预览模式

## 1. 改动原因
为了在不启动 relay 服务、不真实发出网络请求的情况下，测试并预览 `send_events.py` 发送的数据内容。防止开发调试阶段产生脏数据或引发连接报错。

## 2. 改前现象
- 脚本直接发起网络请求，若服务未启动会报 `Connection refused`。
- 无法直观看到发送的 payload 和 headers 结构。

## 3. AI 参与情况说明
- **AI 起草部分**：核心 `argparse` 参数解析、`--dry-run` 拦截逻辑、Header 脱敏代码均由 AI 生成。
- **人工检查与优化**：
  - 将试运行改为每条事件输出一行 `[dry-run] {...}`，与演示格式一致。
  - 试运行无需配置 `RELAY_API_KEY`，也不会调用发送函数。正式发送仍要求配置密钥。

## 4. 测试命令和预期结果
`python tools/send_events.py --dry-run data/events_day1.jsonl`

预期每条有效事件输出一行 `[dry-run] {...}`，保持输入顺序，不发起 HTTP 请求。

## 5. 回滚方法
如果在主分支合并后发现异常，可执行：
`git revert <本次合并的 commit hash>`
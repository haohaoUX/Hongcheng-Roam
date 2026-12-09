# 测试证据说明

本目录存放《测试报告》引用的原始证据，全部由 `../scripts/` 下的脚本或浏览器实测生成，文件名与报告附录一一对应。

## 一、证据清单

| 文件 | 生成方式 | 关键内容 | 对应用例 / 指标 |
| --- | --- | --- | --- |
| `api_test_results.json` | `run_api_tests.py` | 30 条接口用例逐条结果（`case_id` / `fr` / `expected` / `actual` / `status` / `evidence`） | TC-API-001～030，SRS 第 7 章接口验收 |
| `performance_results.json` | `run_performance.py` | 4 组接口各 100 次调用的 median / P95 / max，错误数 0 | NFR-PERF-05（P95 ≤ 300 ms） |
| `frontend_performance.json` | 浏览器 Navigation / Paint Timing，连续刷新 3 次取中位 | FCP 116 ms、load 381.6 ms | 首屏加载（SRS 5.1，不含瓦片下载） |
| `frontend_ui_perf.json` | 底部导航切换 10 次，两帧 `requestAnimationFrame` 计时 | map→plan 中位 19.4 ms、plan→map 43.9 ms、最大 86.4 ms | NFR-PERF-06（页面切换 ≤ 300 ms） |
| `build_result.txt` | `npm run build` | vite 5.4.21，60 modules，JS 216.35 kB（gzip 77.13 kB） | 前端生产构建验收 |
| `db_snapshot.json` | `export_db_snapshot.py` | 7 张表、37 点位（景点 22 / 正餐 8 / 休闲 4 / 配套 3）、6 个行政区、2 条基线路线 | 数据一致性与回归基线 |
| `ui-map-37.png` | 手工截图 | 地图页 37 个点位与四类 Marker 配色 | TC-FR-01 |
| `ui-filter-eastlake.png` | 手工截图 | 东湖区 + 景点筛选结果 | TC-FR-08 / TC-FR-09 |
| `ui-marker-mode.png` | 手工截图 | Marker 模式切换 | TC-FR-05 |
| `ui-route3.png` | 手工截图 | 3 点位路线生成与查看 | TC-FR-21 |

## 二、阅读说明

- `executed_at`、`measured_at` 为脚本写入的执行时间，可以与《测试报告》章节和《测试用例表》的「执行日期」对上。
- `db_snapshot.json` 的 `db_path` 记录导出时所在机器上的数据库绝对路径，用于回溯同一份库文件；文件内不含账号、密钥等敏感信息，仓库也不跟踪 `.sqlite3` 本体。
- 证据均为纯数据（JSON / TXT）与截图（PNG），可直接用文本编辑器或看图工具复核，无需依赖脚本运行。
- 重跑脚本会覆盖同名文件，覆盖后请同步更新《测试报告》第四章中的数字，并在提交说明里写清重跑时间。

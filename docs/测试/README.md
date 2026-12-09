# 测试材料索引（洪城漫游 · 第二阶段）

本目录是《洪城漫游——南昌旅游路线规划工具》第二阶段的全部测试交付物，对应 SRS v1.3 的 32 条功能需求（FR-01～FR-32）与 14 条非功能 / 安全 / 兼容用例。
负责人：张仕琪（测试与文档）；被测基线：2026-12-07 的 37 点位版本（6 个行政区、2 条基线路线）。

## 一、目录结构

| 路径 | 类别 | 说明 |
| --- | --- | --- |
| `测试计划.docx` | 四件套① | 测试目的与范围、依据、准入准出、进度分工与风险，含 6 张表 |
| `测试用例表.xlsx` | 四件套② | 46 条用例（32 条 FR + 14 条非功能 / 安全 / 兼容）、需求覆盖矩阵、执行统计、环境与数据，共 5 个工作表 |
| `缺陷记录.xlsx` | 四件套③ | 缺陷清单、分级规则与统计；当前 1 条（D-01），已修复并回归 |
| `测试报告.docx` | 四件套④ | 执行结果汇总、性能与构建、安全与兼容、缺陷与遗留、测试结论 |
| `evidence/` | 证据 | 接口、性能、前端、构建、数据库快照与 4 张 UI 截图，逐项说明见 `evidence/README.md` |
| `scripts/` | 工具 | 重建四件套、接口用例、性能测量、数据库快照导出 |

## 二、结论摘要

- 用例执行：46 条中 40 条通过、3 条部分通过、3 条未执行；P0 14/14、P1 9/9 全部通过，P2 为 4 通过 / 2 部分通过 / 3 未执行，必测为 13/14 通过、NFR-COMPAT-01 部分通过。未执行与部分通过项按 SRS 7.1 记录后延，不静默缺失。
- 接口验收：30 条 API 用例（TC-API-001～030）全部通过，见 `evidence/api_test_results.json`。
- 缺陷：D-01（`PATCH /api/routes/{id}` 传入非字符串 `name` 返回 500）已由肖睿修复，回归用例 TC-API-020/021 通过。
- 性能：15 点位路线生成 P95 76.38 ms（门槛 300 ms）；首屏 FCP 116 ms、load 381.6 ms。
- 构建：`npm run build` 通过，60 modules，JS 216.35 kB（gzip 77.13 kB）。
- 结论：有条件通过，待补项为 P2 遗留场景与 NFR-COMPAT-01 兼容性补测，已列入 12 月 15～17 日优化窗口。

## 三、复现步骤

前置条件：后端 FastAPI 监听 `127.0.0.1:8000`、前端 Vite 监听 `127.0.0.1:5173`，`backend/nanchang_trip.sqlite3` 为 37 点位版本，前端 `.env.local` 配置高德 Key（缺失时走 `MockMap` 降级）。

```powershell
# 1. 接口用例：30 条，写 evidence/api_test_results.json
python docs/测试/scripts/run_api_tests.py

# 2. 性能测量：每个接口 100 次，写 evidence/performance_results.json
python docs/测试/scripts/run_performance.py

# 3. 数据库快照：表结构、点位分布与基线路线，写 evidence/db_snapshot.json
python docs/测试/scripts/export_db_snapshot.py

# 4. 重建四件套：重写本目录下的 docx / xlsx
python docs/测试/scripts/build_test_docs.py
```

三个测量脚本只依赖 Python 标准库，接口地址取脚本顶部的 `BASE`（默认 `http://127.0.0.1:8000`）；`build_test_docs.py` 额外需要 `python-docx` 与 `openpyxl`，用例数据内嵌在脚本中，改完用例重跑即可同步四件套。

前端证据（`evidence/ui-*.png`、`frontend_performance.json`、`frontend_ui_perf.json`、`build_result.txt`）来自手工与浏览器实测，操作步骤见《测试报告》第四章和 `evidence/README.md`。

## 四、追溯链

需求 → 用例 → 结果 → 证据：

- `测试用例表.xlsx` 的「需求覆盖矩阵」逐条列出 FR-01～FR-32 对应的用例编号与结论；
- 每条用例的「证据」列指向 `evidence/` 下的具体文件；
- 《测试报告》附录汇总同一批证据，三者编号一一对应，可回查。

## 五、维护约定

1. 新增或调整用例时，先改用例表与覆盖矩阵，再重跑对应脚本刷新证据，最后同步《测试报告》的数字。
2. 证据只追加、不改写；确需覆盖重跑时，在《测试报告》第四章注明重跑日期与结论变化。
3. 提交前确认本目录不含测试产生的临时数据库、浏览器缓存与截图草稿。

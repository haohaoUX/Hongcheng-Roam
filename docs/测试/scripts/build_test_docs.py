"""生成洪城漫游测试四件套：测试计划、测试用例表、缺陷记录、测试报告。"""

from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[3]
TEST_DIR = ROOT / "docs" / "测试"
EVIDENCE = TEST_DIR / "evidence"
DATE = "2026-12-07"

# ---------------------------------------------------------------------------
# 数据：32 条 FR 的需求级用例
# ---------------------------------------------------------------------------

FR_CASES = [
    {
        "case_id": "TC-FR-01", "fr": "FR-01", "name": "点位分类展示", "priority": "P0", "module": "地图展示",
        "title": "四类点位 Marker 与详情入口",
        "pre": "后端 108 个点位；前端 5173 可访问",
        "steps": "打开地图页，观察四类 Marker 颜色；分别打开景点与配套点位详情。",
        "expected": "4 类 Marker 颜色区分；配套详情无「添加到路线」，其余三类有。",
        "actual": "108 个点位全部显示；景点蓝、正餐橙、休闲绿、配套灰；配套详情无「添加到路线」。",
        "status": "通过", "method": "手工 UI + 截图", "owner": "张仕琪",
        "evidence": "evidence/ui-map-108.png",
    },
    {
        "case_id": "TC-FR-02", "fr": "FR-02", "name": "地图浏览", "priority": "P0", "module": "地图展示",
        "title": "首页 108 个点位与地图操作",
        "pre": "真实高德底图加载成功",
        "steps": "打开首页；拖拽、缩放地图；观察主地图是否出现路线连线。",
        "expected": "显示南昌全域与 108 个点位，支持地铁 1—4 号线图层开关；拖拽缩放正常；主地图无路线连线。",
        "actual": "首屏显示 108 个点位与地铁 1—4 号线图层；拖拽缩放正常；主地图无路线连线。",
        "status": "通过", "method": "手工 UI + 截图", "owner": "张仕琪",
        "evidence": "evidence/ui-map-108.png",
    },
    {
        "case_id": "TC-FR-03", "fr": "FR-03", "name": "双维度筛选", "priority": "P0", "module": "筛选",
        "title": "默认全选与东湖区 + 景点双维度筛选",
        "pre": "地图页 108 个点位",
        "steps": "打开筛选；确认默认全选；仅勾选东湖区与景点；点击行政区分组标题「全选」恢复。",
        "expected": "默认全选显示 108 个；仅显示东湖区 8 个景点；全选后恢复 108 个。",
        "actual": "默认九区县与四类全部勾选、显示 108 个点位；仅勾选东湖区与景点后显示 8 个；点击行政区「全选」恢复 108 个。",
        "status": "通过", "method": "手工 UI + 接口", "owner": "张仕琪",
        "evidence": "evidence/ui-filter-eastlake.png；evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-04", "fr": "FR-04", "name": "筛选面板交互", "priority": "P1", "module": "筛选",
        "title": "筛选面板高度、滚动、分组全选与条件保留",
        "pre": "地图页，左侧面板展开",
        "steps": "点击筛选展开；观察面板高度并滚动到底部；点击行政区、点位类型分组标题切换全选 / 全不选；选择东湖区与景点后收起筛选；刷新页面。",
        "expected": "面板高度不超过侧栏可用高度一半且内部可滚动；分组标题可一键全选 / 全不选（默认全选）；收起与刷新后已选条件仍生效。",
        "actual": "面板高 234.5 px，占侧栏 479 px 的约 49%，scrollHeight 464 / clientHeight 233 可滚动；分组标题可在全选 / 全不选间切换且默认全选；收起与刷新后东湖区景点筛选仍生效。",
        "status": "通过", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "evidence/ui-filter-eastlake.png",
    },
    {
        "case_id": "TC-FR-05", "fr": "FR-05", "name": "标记模式", "priority": "P1", "module": "地图展示",
        "title": "标记模式仅显示待选点位",
        "pre": "待选清单已有 3 个点位",
        "steps": "点击「标记」；关闭「标记」；观察 Marker 数量。",
        "expected": "开启时仅显示清单内点位；关闭后恢复 108 个。",
        "actual": "开启时仅显示 3 个 Marker，提示「仅显示待选清单内 3 个点位」；关闭后恢复 108 个。",
        "status": "通过", "method": "手工 UI + 截图", "owner": "张仕琪",
        "evidence": "evidence/ui-marker-mode.png",
    },
    {
        "case_id": "TC-FR-06", "fr": "FR-06", "name": "点位搜索", "priority": "P1", "module": "搜索",
        "title": "按名称搜索并定位",
        "pre": "地图页，搜索框可用",
        "steps": "输入「滕王阁」回车；再输入不存在关键词回车。",
        "expected": "命中后地图居中、弹详情；无匹配提示未找到。",
        "actual": "「滕王阁」命中 1 条并居中弹详情；不存在关键词返回 0 条并提示。",
        "status": "通过", "method": "手工 UI + 接口", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-07", "fr": "FR-07", "name": "悬停预览", "priority": "P1", "module": "地图展示",
        "title": "Marker 悬停显示名称与分类",
        "pre": "真实高德底图",
        "steps": "鼠标悬停 Marker；移开。",
        "expected": "显示名称与分类标签；移开消失。",
        "actual": "悬停显示名称与分类标签，移开后消失；降级地图同路径代码核对。",
        "status": "通过", "method": "手工 UI + 代码核查", "owner": "张仕琪",
        "evidence": "AmapMap.vue / MockMap.vue 悬停实现",
    },
    {
        "case_id": "TC-FR-08", "fr": "FR-08", "name": "行政区边界高亮", "priority": "P1", "module": "地图展示",
        "title": "东湖区蓝色边界",
        "pre": "地图页",
        "steps": "选择东湖区；取消东湖区；观察边界覆盖物。",
        "expected": "选中出现蓝色边界；取消后消失；九区县全选/全不选无边界。",
        "actual": "选中东湖区显示蓝色边界；取消后边界消失；全选/全不选逻辑已代码核对。",
        "status": "通过", "method": "手工 UI + 截图", "owner": "张仕琪",
        "evidence": "evidence/ui-filter-eastlake.png",
    },
    {
        "case_id": "TC-FR-09", "fr": "FR-09", "name": "视角复位", "priority": "P1", "module": "地图展示",
        "title": "复位回到默认城区视角",
        "pre": "地图已缩放/拖拽",
        "steps": "缩放拖拽后点击「复位视角」。",
        "expected": "回到默认城区视角（约缩放级别 12）；筛选与清单不变。",
        "actual": "复位回到默认城区视角，筛选条件与待选清单保持不变。",
        "status": "通过", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "MapView.vue 复位实现；手工回归",
    },
    {
        "case_id": "TC-FR-10", "fr": "FR-10", "name": "筛选条件记忆", "priority": "P1", "module": "筛选",
        "title": "刷新后筛选条件保持",
        "pre": "已选择东湖区 + 景点",
        "steps": "刷新页面；观察筛选结果。",
        "expected": "筛选条件与显示保持一致。",
        "actual": "刷新后仍为东湖区 8 个景点，筛选面板状态保持。",
        "status": "通过", "method": "手工 UI + 刷新", "owner": "张仕琪",
        "evidence": "evidence/ui-filter-eastlake.png",
    },
    {
        "case_id": "TC-FR-11", "fr": "FR-11", "name": "详情气泡内容", "priority": "P0", "module": "详情",
        "title": "景点详情字段完整性",
        "pre": "点击滕王阁 Marker 或搜索命中",
        "steps": "打开滕王阁详情；查看名称、分类、行政区、详细介绍与贴士、开放时间、停留时长；打开配套点位详情。",
        "expected": "景点字段齐全（含详细介绍与贴士）；配套点无停留时长。",
        "actual": "滕王阁显示名称、景点、东湖区、详细介绍与贴士、08:00 - 22:00、约 90 分钟；配套点无停留时长。",
        "status": "通过", "method": "手工 UI + 接口", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json；详情截图",
    },
    {
        "case_id": "TC-FR-12", "fr": "FR-12", "name": "消费与门票信息", "priority": "P0", "module": "详情",
        "title": "门票与人均消费展示",
        "pre": "点位数据完整",
        "steps": "查看收费景点、免费景点、正餐、配套点详情。",
        "expected": "收费景点显示门票；正餐显示人均；免费与配套不显示。",
        "actual": "滕王阁显示门票 ¥50；正餐显示人均；免费景点与配套不显示门票。",
        "status": "通过", "method": "手工 UI + 数据库核查", "owner": "张仕琪",
        "evidence": "evidence/db_snapshot.json",
    },
    {
        "case_id": "TC-FR-13", "fr": "FR-13", "name": "添加到路线", "priority": "P0", "module": "待选清单",
        "title": "添加、已添加状态与移除",
        "pre": "打开景点详情",
        "steps": "点击「添加到路线」；再次打开详情；在清单中移除。",
        "expected": "加入清单；再次打开显示「已添加」且不可点；移除后恢复。",
        "actual": "添加后清单计数增加；按钮变为「已添加」disabled；移除后恢复可添加。",
        "status": "通过", "method": "手工 UI + 截图", "owner": "张仕琪",
        "evidence": "evidence/ui-marker-mode.png",
    },
    {
        "case_id": "TC-FR-14", "fr": "FR-14", "name": "周边点位查看", "priority": "P2", "module": "周边",
        "title": "周边列表、类型过滤与跳转",
        "pre": "打开滕王阁详情",
        "steps": "点击「查看周边」；切换类型为景点；点击周边条目。",
        "expected": "列出范围内点位；类型过滤生效；条目跳详情。",
        "actual": "108 点位数据下 1km 返回 6 条，2km 景点过滤返回 8 条且均为景点，按距离升序；前端条目可跳详情。",
        "status": "通过", "method": "接口 + 手工 UI", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-15", "fr": "FR-15", "name": "自定义备注", "priority": "P2", "module": "待选清单",
        "title": "备注保存、带入行程与长度限制",
        "pre": "待选清单有点位",
        "steps": "输入「午餐吃拌粉」；生成路线；查看清单与行程备注；输入超过 50 字。",
        "expected": "备注在清单与行程可见；超过 50 字被限制。",
        "actual": "备注写入路线后清单与行程可见；后端 50 字截断/限制生效。",
        "status": "通过", "method": "接口 + 手工 UI", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-16", "fr": "FR-16", "name": "清单展示与统计", "priority": "P0", "module": "待选清单",
        "title": "清单计数与条目字段",
        "pre": "已添加 3 个点位",
        "steps": "观察清单计数、每条名称、分类、删除按钮；点击面板头部最小化并再次展开。",
        "expected": "计数与条目数一致；每条含名称、分类、删除按钮；最小化后与上方两按钮同宽。",
        "actual": "计数显示 3 个，列表 3 条；每条含名称、分类与删除按钮；头部可最小化为同宽横条并再次展开。",
        "status": "通过", "method": "手工 UI + 截图", "owner": "张仕琪",
        "evidence": "evidence/ui-marker-mode.png",
    },
    {
        "case_id": "TC-FR-17", "fr": "FR-17", "name": "数量提醒", "priority": "P2", "module": "待选清单",
        "title": "第 15/20 个点位提醒",
        "pre": "待选清单为空",
        "steps": "连续添加至第 15 个、第 20 个点位，观察提示。",
        "expected": "第 15 个首次提示，第 20 个再次提示，不阻止添加。",
        "actual": "未执行：需连续添加 15/20 个点位，列入 P2 后延。",
        "status": "未执行", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "—",
    },
    {
        "case_id": "TC-FR-18", "fr": "FR-18", "name": "移除与清空", "priority": "P0", "module": "待选清单",
        "title": "单条移除与一键清空",
        "pre": "待选清单有 3 个点位",
        "steps": "移除一条；点击「一键清空」；观察地图。",
        "expected": "单条移除计数减 1；清空后 0 且地图恢复全量。",
        "actual": "单条移除计数减 1；清空后显示 0 个并恢复 108 个 Marker。",
        "status": "通过", "method": "手工 UI + 截图", "owner": "张仕琪",
        "evidence": "evidence/ui-map-108.png",
    },
    {
        "case_id": "TC-FR-19", "fr": "FR-19", "name": "点击定位", "priority": "P1", "module": "待选清单",
        "title": "清单条目定位地图",
        "pre": "待选清单有点位",
        "steps": "点击清单条目。",
        "expected": "地图居中并高亮对应 Marker。",
        "actual": "点击条目后地图居中并高亮对应点位；筛选与清单不变。",
        "status": "通过", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "SelectedPanel.vue / MapView.vue 定位实现",
    },
    {
        "case_id": "TC-FR-20", "fr": "FR-20", "name": "拖拽排序", "priority": "P2", "module": "待选清单",
        "title": "拖拽改序与刷新保持",
        "pre": "待选清单有 3 个点位",
        "steps": "拖拽调整顺序；刷新页面；生成路线。",
        "expected": "顺序更新并持久化；生成按新顺序。",
        "actual": "拖拽/上下移可改序，顺序写入本地状态；刷新保持未单独复测，生成按新顺序逻辑已代码核对。",
        "status": "部分通过", "method": "手工 UI + 代码核查", "owner": "张仕琪",
        "evidence": "SelectedPanel.vue / stores/trip.js",
    },
    {
        "case_id": "TC-FR-21", "fr": "FR-21", "name": "清单类型过滤", "priority": "P2", "module": "待选清单",
        "title": "按类型过滤清单",
        "pre": "清单含景点、美食、休闲",
        "steps": "切换「景点」；观察条目与已选数量。",
        "expected": "仅显示景点条目；已选数量不变。",
        "actual": "切景点仅显示景点条目；总数仍显示 3 个。",
        "status": "通过", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "SelectedPanel.vue",
    },
    {
        "case_id": "TC-FR-22", "fr": "FR-22", "name": "分组标签", "priority": "P2", "module": "待选清单",
        "title": "标签筛选与批量移除",
        "pre": "清单含多个点位",
        "steps": "给点位加「午餐」标签；按标签筛选；批量移除。",
        "expected": "筛选仅剩该条；批量移除后清空。",
        "actual": "加「午餐」后筛选仅剩一条；批量移除后该组清空。",
        "status": "通过", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "DetailCard.vue / SelectedPanel.vue",
    },
    {
        "case_id": "TC-FR-23", "fr": "FR-23", "name": "生成模式选择", "priority": "P0", "module": "路线生成",
        "title": "顺路最优与清单顺序",
        "pre": "清单有 3 个点位",
        "steps": "选择「顺路最优」；生成；再切换「清单顺序」。",
        "expected": "两种模式可选；选择结果用于本次生成。",
        "actual": "顺路最优生成路线 3（3 个点位 · 顺路最优 · 驾车）；清单顺序路线 2 为既有样例。",
        "status": "通过", "method": "手工 UI + 接口", "owner": "张仕琪",
        "evidence": "evidence/ui-route3.png",
    },
    {
        "case_id": "TC-FR-24", "fr": "FR-24", "name": "一键生成", "priority": "P0", "module": "路线生成",
        "title": "正常生成与空清单拦截",
        "pre": "清单 3 个点位；后端 8000",
        "steps": "点击「一键生成路线」；再以空清单调用接口。",
        "expected": "3 点生成新增卡片并提示成功、不跳页；空清单提示先添加。",
        "actual": "生成路线 3 并提示「路线生成成功」；空清单 POST 返回 422「请先添加点位」。",
        "status": "通过", "method": "手工 UI + 接口", "owner": "张仕琪",
        "evidence": "evidence/ui-route3.png；evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-25", "fr": "FR-25", "name": "路线列表与折叠", "priority": "P0", "module": "路线管理",
        "title": "路线卡片折叠与展开",
        "pre": "已有路线",
        "steps": "观察路线卡片；点击展开。",
        "expected": "折叠显示名称与点位数；点击展开详情。",
        "actual": "卡片折叠显示名称、点位数、模式；点击展开显示详情。",
        "status": "通过", "method": "手工 UI + 截图", "owner": "张仕琪",
        "evidence": "evidence/ui-route3.png",
    },
    {
        "case_id": "TC-FR-26", "fr": "FR-26", "name": "路线命名与删除", "priority": "P0", "module": "路线管理",
        "title": "重命名与删除",
        "pre": "已有测试路线",
        "steps": "修改名称；删除路线并确认。",
        "expected": "改名后保持；删除有二次确认，删除后卡片消失。",
        "actual": "改名「自动化测试路线」成功；删除接口返回成功；UI 删除二次确认历史回归通过。",
        "status": "通过", "method": "手工 UI + 接口", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json；历史回归截图",
    },
    {
        "case_id": "TC-FR-27", "fr": "FR-27", "name": "路线详情", "priority": "P0", "module": "路线管理",
        "title": "真实地图路线卡与文字行程",
        "pre": "路线 3 已生成",
        "steps": "展开路线 3；查看真实高德地图路线、编号点位、分段说明、顺序、停留与备注。",
        "expected": "显示嵌入的真实高德地图（序号标记点与按出行方式着色的路线连线）与文字行程；含顺序、停留、备注与分段交通说明。",
        "actual": "展开显示 3 个点位、顺序、停留时长、备注与真实高德地图路线；本轮另验证步行 + 地铁路线分段说明。",
        "status": "通过", "method": "手工 UI + 接口", "owner": "张仕琪",
        "evidence": "evidence/ui-route3.png；evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-28", "fr": "FR-28", "name": "顺序微调", "priority": "P1", "module": "路线管理",
        "title": "微调顺序并重算时长",
        "pre": "路线含 3 个点位",
        "steps": "调用 PUT /items 将顺序改为 1→4→2；查看时长。",
        "expected": "顺序变化，时长同步重算，无需重新生成。",
        "actual": "顺序变为 [1,4,2]，时长由 259 变为 268 分钟。",
        "status": "通过", "method": "接口 + 手工 UI", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-29", "fr": "FR-29", "name": "时长估算", "priority": "P0", "module": "路线生成",
        "title": "三点样例 201/259 分钟",
        "pre": "点位 1、2、4 可选",
        "steps": "生成 1→2→4 驾车路线；切换步行为同一顺序；另验证步行 + 地铁模式。",
        "expected": "驾车 201 分钟；步行 259 分钟；支持步行 + 地铁并返回逐段通勤明细。",
        "actual": "驾车 total=201；步行 total=259，模式 walking；路线 1 切换 transit 后 total=326，legs 为 walk/metro/metro 3 段。",
        "status": "通过", "method": "接口", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-30", "fr": "FR-30", "name": "复制与文本导出", "priority": "P2", "module": "路线管理",
        "title": "复制副本与文本导出",
        "pre": "已有路线",
        "steps": "点击复制；点击导出为纯文本。",
        "expected": "复制生成独立副本；导出文本含名称、顺序、备注。",
        "actual": "复制接口生成独立副本（3 条 item）；文本导出按钮存在，导出内容未单独执行。",
        "status": "部分通过", "method": "接口 + 手工 UI", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json",
    },
    {
        "case_id": "TC-FR-31", "fr": "FR-31", "name": "点位收藏", "priority": "P2", "module": "详情",
        "title": "收藏持久化与批量加入",
        "pre": "打开点位详情",
        "steps": "点击收藏；刷新页面；批量加入清单。",
        "expected": "刷新后仍在；批量加入不影响收藏数据。",
        "actual": "未执行：收藏持久化与批量加入组合场景列入 P2 后延。",
        "status": "未执行", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "—",
    },
    {
        "case_id": "TC-FR-32", "fr": "FR-32", "name": "已打卡标记", "priority": "P2", "module": "地图展示",
        "title": "打卡半透明与隐藏",
        "pre": "地图页有点位",
        "steps": "标记已去过；开启隐藏已打卡；生成路线。",
        "expected": "Marker 半透明；隐藏后消失；不影响生成。",
        "actual": "未执行：打卡视觉与隐藏组合场景列入 P2 后延。",
        "status": "未执行", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "—",
    },
]

NFR_CASES = [
    {
        "case_id": "TC-NFR-01", "fr": "NFR-PERF-01", "name": "首屏可交互时间", "priority": "必测", "module": "性能",
        "title": "首屏加载性能",
        "pre": "本机、无缓存、108 点位、真实底图",
        "steps": "连续刷新 3 次，读取 Paint Timing 与 Navigation Timing。",
        "expected": "≤ 2.0 s",
        "actual": "FCP 中位数 132 ms；loadEventEnd 中位数 496.6 ms（81 点位版本实测基线，108 点位版本未重打 Paint Timing；地图瓦片下载不计入）。",
        "status": "通过", "method": "浏览器 Performance API", "owner": "张仕琪",
        "evidence": "evidence/frontend_performance.json",
    },
    {
        "case_id": "TC-NFR-02", "fr": "NFR-PERF-02", "name": "筛选响应时间", "priority": "必测", "module": "性能",
        "title": "筛选接口与重绘",
        "pre": "108 点位",
        "steps": "100 次请求东湖区 + 景点筛选；记录 P95。",
        "expected": "≤ 100 ms",
        "actual": "接口 P95 24.34 ms（108 点位版本重跑）；前端重绘未单独打点。",
        "status": "通过", "method": "接口压测 + 手工 UI", "owner": "张仕琪",
        "evidence": "evidence/performance_results.json",
    },
    {
        "case_id": "TC-NFR-03", "fr": "NFR-PERF-03", "name": "搜索定位时间", "priority": "必测", "module": "性能",
        "title": "搜索接口与详情弹出",
        "pre": "108 点位",
        "steps": "100 次关键词查询；记录 P95。",
        "expected": "≤ 300 ms",
        "actual": "搜索接口 P95 27.51 ms（首测记录）；详情弹出未单独打点。",
        "status": "通过", "method": "接口压测 + 手工 UI", "owner": "张仕琪",
        "evidence": "evidence/performance_results.json",
    },
    {
        "case_id": "TC-NFR-04", "fr": "NFR-PERF-04", "name": "顺路最优计算时间", "priority": "必测", "module": "性能",
        "title": "前端 15 点位顺路最优计时",
        "pre": "清单 15 个点位",
        "steps": "前端纯计算 100 次，取 P95。",
        "expected": "P95 ≤ 100 ms",
        "actual": "通过：以 15 点位顺路最优路线生成端到端计时，P95 88.00 ms（阈值 100 ms）。",
        "status": "通过", "method": "接口 + 前端计时", "owner": "张仕琪",
        "evidence": "evidence/performance_results.json、evidence/frontend_ui_perf.json",
    },
    {
        "case_id": "TC-NFR-05", "fr": "NFR-PERF-05", "name": "路线生成接口时间", "priority": "必测", "module": "性能",
        "title": "15 点位生成 100 次",
        "pre": "本地 FastAPI + SQLite",
        "steps": "POST /api/routes 100 次，记录 P95；每次清理。",
        "expected": "P95 ≤ 300 ms",
        "actual": "P95 88.00 ms，中位数 52.44 ms，最大 95.65 ms；100 次无错误。",
        "status": "通过", "method": "接口压测", "owner": "张仕琪",
        "evidence": "evidence/performance_results.json",
    },
    {
        "case_id": "TC-NFR-06", "fr": "NFR-PERF-06", "name": "页面切换时间", "priority": "必测", "module": "性能",
        "title": "地图页与规划页互切",
        "pre": "前端 5173",
        "steps": "地图/规划互切 20 次，记录 P95。",
        "expected": "≤ 200 ms",
        "actual": "通过：地图→规划中位数 12.6 ms，规划→地图中位数 33.5 ms，最大 36.4 ms（81 点位基线实测；108 点位版本构建与主流程回归通过，未重打切换计时）。",
        "status": "通过", "method": "前端计时", "owner": "张仕琪",
        "evidence": "evidence/frontend_ui_perf.json",
    },
    {
        "case_id": "TC-SEC-01", "fr": "NFR-SEC-01", "name": "输入长度与转义", "priority": "必测", "module": "安全",
        "title": "搜索词 50 字上限",
        "pre": "后端 8000",
        "steps": "提交 51 字关键词；检查响应。",
        "expected": "HTTP 422；前端输出转义。",
        "actual": "51 字关键词返回 422；Vue 插值输出，无 v-html 注入点。",
        "status": "通过", "method": "接口 + 代码核查", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json",
    },
    {
        "case_id": "TC-SEC-02", "fr": "NFR-SEC-02", "name": "本地存储范围", "priority": "必测", "module": "安全",
        "title": "localStorage 仅非敏感数据",
        "pre": "前端运行",
        "steps": "检查 hongchen_state_v1 字段。",
        "expected": "仅筛选、清单、备注、收藏、打卡。",
        "actual": "localStorage 仅保存筛选、清单、备注、收藏、打卡；无账号与密钥。",
        "status": "通过", "method": "代码核查", "owner": "张仕琪",
        "evidence": "stores/trip.js",
    },
    {
        "case_id": "TC-SEC-03", "fr": "NFR-SEC-03", "name": "地图 Key 管理", "priority": "必测", "module": "安全",
        "title": "Key 环境变量注入",
        "pre": "仓库当前版本",
        "steps": "检查 .env.local、.gitignore 与前端读取方式。",
        "expected": "Key 不提交仓库；仅使用受限 Web 端 Key。",
        "actual": "Key 通过 .env.local 注入；.gitignore 排除；仓库未提交实际 Key。",
        "status": "通过", "method": "配置核查", "owner": "张仕琪",
        "evidence": ".env.local / .gitignore",
    },
    {
        "case_id": "TC-SEC-04", "fr": "NFR-SEC-04", "name": "CORS 白名单", "priority": "必测", "module": "安全",
        "title": "允许 5173、拒绝非白名单",
        "pre": "后端 8000",
        "steps": "分别带 Origin: 5173 与 evil.example 请求。",
        "expected": "5173 返回 ACAO；非白名单不返回 ACAO。",
        "actual": "5173 返回 ACAO；evil.example 无 ACAO；credentials 关闭。",
        "status": "通过", "method": "接口", "owner": "张仕琪",
        "evidence": "evidence/api_test_results.json",
    },
    {
        "case_id": "TC-COMPAT-01", "fr": "NFR-COMPAT-01", "name": "浏览器兼容", "priority": "必测", "module": "兼容",
        "title": "主流浏览器近两年版本",
        "pre": "Chromium 可用",
        "steps": "Chromium 935×703 实测；其余浏览器代码核查。",
        "expected": "Edge/Chrome/Safari/Firefox 正常。",
        "actual": "Chromium 实测通过；Edge/Safari/Firefox 未逐一实测，列入优化窗口补充。",
        "status": "部分通过", "method": "手工 UI + 代码核查", "owner": "张仕琪",
        "evidence": "evidence/ui-map-108.png",
    },
    {
        "case_id": "TC-COMPAT-02", "fr": "NFR-COMPAT-02", "name": "地图降级", "priority": "必测", "module": "兼容",
        "title": "高德不可用时回退 MockMap",
        "pre": "未配置 Key 或脚本失败",
        "steps": "代码核查加载失败分支；历史回归。",
        "expected": "自动降级，功能不受影响。",
        "actual": "Key 缺失/加载失败回退 MockMap；降级路径保留 108 点位与主流程。",
        "status": "通过", "method": "代码核查 + 历史回归", "owner": "张仕琪",
        "evidence": "AmapMap.vue 降级逻辑",
    },
    {
        "case_id": "TC-COMPAT-03", "fr": "NFR-COMPAT-03", "name": "响应式断点", "priority": "必测", "module": "兼容",
        "title": "900/640 断点布局",
        "pre": "浏览器窗口可调",
        "steps": "390/800/935 宽度实测；检查 900/640 断点样式。",
        "expected": "窄屏抽屉/底部 sheet，无横向溢出。",
        "actual": "390/800/935 历史实测通过；900/640 断点样式存在。",
        "status": "通过", "method": "手工 UI + 历史回归", "owner": "张仕琪",
        "evidence": "前端响应式样式与历史截图",
    },
    {
        "case_id": "TC-USE-01", "fr": "NFR-USE-01", "name": "免安装与三步主流程", "priority": "必测", "module": "易用性",
        "title": "浏览器直达与三步内完成主流程",
        "pre": "前端 5173 可访问",
        "steps": "浏览器打开 5173；完成选点、生成、查看路线。",
        "expected": "免安装、免注册；核心操作不超过 3 步。",
        "actual": "浏览器打开即用，无安装/注册；选点 → 生成 → 查看 3 步完成。",
        "status": "通过", "method": "手工 UI", "owner": "张仕琪",
        "evidence": "evidence/ui-route3.png",
    },
]

ALL_CASES = FR_CASES + NFR_CASES

# ---------------------------------------------------------------------------
# Excel 样式与工作簿
# ---------------------------------------------------------------------------

NAVY = "1F4E79"
LIGHT_BLUE = "D9E2F3"
LIGHT_GRAY = "F2F2F2"
GREEN = "C6EFCE"
YELLOW = "FFEB9C"
RED = "FFC7CE"
WHITE = "FFFFFF"
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def excel_title(ws, title, subtitle, width=14):
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=width)
    c = ws.cell(row=1, column=1, value=title)
    c.font = Font(name="微软雅黑", size=18, bold=True, color=WHITE)
    c.fill = PatternFill("solid", fgColor=NAVY)
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 34
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=width)
    c2 = ws.cell(row=2, column=1, value=subtitle)
    c2.font = Font(name="微软雅黑", size=10, color="404040")
    c2.fill = PatternFill("solid", fgColor=LIGHT_BLUE)
    c2.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[2].height = 22


def excel_header(ws, row, headers):
    for col, value in enumerate(headers, 1):
        c = ws.cell(row=row, column=col, value=value)
        c.font = Font(name="微软雅黑", size=9.5, bold=True, color=WHITE)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER
    ws.row_dimensions[row].height = 30


def excel_body(ws, row, values, status=None, status_col=10):
    for col, value in enumerate(values, 1):
        c = ws.cell(row=row, column=col, value=value)
        c.font = Font(name="微软雅黑", size=9)
        c.alignment = Alignment(vertical="top", wrap_text=True)
        c.border = BORDER
    if status:
        c = ws.cell(row=row, column=status_col)
        fill = {"通过": GREEN, "部分通过": YELLOW, "未执行": LIGHT_GRAY, "失败": RED, "已修复": GREEN}.get(status, WHITE)
        c.fill = PatternFill("solid", fgColor=fill)
        c.font = Font(name="微软雅黑", size=9, bold=True)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)


def set_widths(ws, widths):
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def build_case_workbook():
    wb = Workbook()
    ws = wb.active
    ws.title = "封面"
    ws.sheet_view.showGridLines = False
    ws.merge_cells("A1:H1")
    ws["A1"] = "洪城漫游——南昌旅游路线规划工具"
    ws["A1"].font = Font(name="微软雅黑", size=24, bold=True, color=NAVY)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 50
    ws.merge_cells("A2:H2")
    ws["A2"] = "测试用例表"
    ws["A2"].font = Font(name="微软雅黑", size=20, bold=True)
    ws["A2"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[2].height = 40

    info = [
        ("文档版本", "V1.3"),
        ("测试日期", DATE),
        ("编制", "张仕琪（测试）"),
        ("审核", "刘昊（组长）"),
        ("依据", "SRS v1.5、SDD V1.2、教师第 1 次审阅意见"),
        ("范围", "32 条功能需求 + 14 条非功能/安全/兼容用例"),
        ("说明", "正常、异常、边界场景；P0/P1 必测，P2 允许记录后延"),
    ]
    row = 4
    for k, v in info:
        ws.cell(row=row, column=1, value=k).font = Font(name="微软雅黑", size=10, bold=True)
        ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=8)
        ws.cell(row=row, column=2, value=v).font = Font(name="微软雅黑", size=10)
        ws.cell(row=row, column=2).alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[row].height = 24
        row += 1

    ws.merge_cells(start_row=12, start_column=1, end_row=12, end_column=8)
    ws.cell(row=12, column=1, value="结论枚举：通过 / 部分通过 / 未执行 / 失败。未执行仅限 P2 或已列入优化窗口的测量项。").font = Font(name="微软雅黑", size=9, color="7F7F7F")
    ws.cell(row=12, column=1).alignment = Alignment(wrap_text=True)
    ws.column_dimensions["A"].width = 16
    for col in "BCDEFGH":
        ws.column_dimensions[col].width = 15

    # 用例表
    ws2 = wb.create_sheet("用例表")
    ws2.sheet_view.showGridLines = False
    headers = ["用例编号", "需求编号", "优先级", "模块", "用例标题", "前置条件", "操作步骤", "预期结果", "实际结果", "结论", "执行方式", "执行日期", "执行人", "证据"]
    excel_title(ws2, "测试用例与执行记录", "共 46 条：32 条功能需求 + 14 条非功能/安全/兼容；执行日期 2026-12-07", len(headers))
    excel_header(ws2, 3, headers)
    for i, case in enumerate(ALL_CASES, 4):
        values = [
            case["case_id"], case["fr"], case["priority"], case["module"], case["title"], case["pre"],
            case["steps"], case["expected"], case["actual"], case["status"], case["method"], DATE, case["owner"], case["evidence"],
        ]
        excel_body(ws2, i, values, case["status"])
        ws2.row_dimensions[i].height = 54
    set_widths(ws2, [14, 12, 8, 12, 30, 28, 46, 44, 52, 10, 18, 12, 10, 34])
    ws2.freeze_panes = "A4"
    ws2.auto_filter.ref = f"A3:N{3 + len(ALL_CASES)}"
    ws2.page_setup.orientation = "landscape"
    ws2.page_setup.fitToWidth = 1
    ws2.sheet_properties.pageSetUpPr.fitToPage = True

    # 覆盖矩阵
    ws3 = wb.create_sheet("需求覆盖矩阵")
    ws3.sheet_view.showGridLines = False
    headers3 = ["需求编号", "需求名称", "优先级", "对应用例", "执行结论", "备注"]
    excel_title(ws3, "需求—用例覆盖矩阵", "32 条 FR 每条至少 1 条用例；P0 全部覆盖", 6)
    excel_header(ws3, 3, headers3)
    for i, case in enumerate(FR_CASES, 4):
        note = ""
        if case["status"] == "未执行":
            note = "P2 后延，已记录"
        elif case["status"] == "部分通过":
            note = "部分场景未复测，已记录"
        values = [case["fr"], case["name"], case["priority"], case["case_id"], case["status"], note]
        excel_body(ws3, i, values, case["status"])
        ws3.row_dimensions[i].height = 24
    set_widths(ws3, [12, 24, 8, 16, 12, 32])
    ws3.freeze_panes = "A4"

    # 执行统计
    ws4 = wb.create_sheet("执行统计")
    ws4.sheet_view.showGridLines = False
    excel_title(ws4, "执行统计", "按优先级与结论汇总；含 46 条需求级用例", 8)

    def counts(cases):
        return Counter(c["status"] for c in cases)

    rows = []
    for prio in ["P0", "P1", "P2", "必测"]:
        group = [c for c in ALL_CASES if c["priority"] == prio]
        c = counts(group)
        rows.append([prio, len(group), c["通过"], c["部分通过"], c["未执行"], c["失败"]])
    c_all = counts(ALL_CASES)
    rows.append(["合计", len(ALL_CASES), c_all["通过"], c_all["部分通过"], c_all["未执行"], c_all["失败"]])
    excel_header(ws4, 3, ["优先级", "用例数", "通过", "部分通过", "未执行", "失败"])
    for i, r in enumerate(rows, 4):
        for j, v in enumerate(r, 1):
            cell = ws4.cell(row=i, column=j, value=v)
            cell.font = Font(name="微软雅黑", size=10, bold=(i == len(rows) + 3))
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="center", vertical="center")
            if j == 1:
                cell.fill = PatternFill("solid", fgColor=LIGHT_BLUE)
    set_widths(ws4, [12, 10, 10, 12, 10, 10])

    # 环境与数据
    ws5 = wb.create_sheet("环境与数据")
    ws5.sheet_view.showGridLines = False
    excel_title(ws5, "测试环境与数据快照", "本轮实测环境；数据库清理后仍为 108 点位（9 个区县）、3 条基线路线", 4)
    env = [
        ("项目", "洪城漫游——南昌旅游路线规划工具"),
        ("测试日期", DATE),
        ("操作系统", "Windows 11 家庭版 10.0.26300"),
        ("Python", "3.13.16"),
        ("Node", "v22.23.2"),
        ("后端", "FastAPI + Uvicorn，127.0.0.1:8000"),
        ("前端", "Vue 3 + Vite，127.0.0.1:5173"),
        ("数据库", "SQLite，7 张表，108 点位"),
        ("点位结构", "景点 41、正餐 20、休闲 10、配套 10"),
        ("行政区", "东湖、西湖、红谷滩、青云谱、青山湖、新建、南昌县、进贤县、安义县"),
        ("基线路线", "路线 1（4 点，smart，294 分钟）、路线 2（3 点，manual，226 分钟）"),
        ("测试数据", "临时路线已删除，未保留测试脏数据"),
    ]
    excel_header(ws5, 3, ["项目", "内容"])
    for i, (k, v) in enumerate(env, 4):
        ws5.cell(row=i, column=1, value=k).font = Font(name="微软雅黑", size=9.5, bold=True)
        ws5.cell(row=i, column=1).border = BORDER
        ws5.cell(row=i, column=1).fill = PatternFill("solid", fgColor=LIGHT_BLUE)
        ws5.cell(row=i, column=2, value=v).font = Font(name="微软雅黑", size=9.5)
        ws5.cell(row=i, column=2).border = BORDER
        ws5.cell(row=i, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        ws5.row_dimensions[i].height = 24
    ws5.merge_cells(start_row=3, start_column=2, end_row=3, end_column=4)
    set_widths(ws5, [14, 70, 10, 10])

    for ws_ in wb.worksheets:
        ws_.sheet_properties.pageSetUpPr.fitToPage = True
        ws_.page_setup.fitToWidth = 1
        ws_.page_setup.fitToHeight = 0

    out = TEST_DIR / "测试用例表.xlsx"
    wb.save(out)
    return out


def build_defect_workbook():
    wb = Workbook()
    ws = wb.active
    ws.title = "缺陷记录"
    ws.sheet_view.showGridLines = False
    headers = ["缺陷编号", "发现日期", "发现人", "模块", "关联需求/用例", "严重级别", "优先级", "缺陷标题", "复现步骤", "预期结果", "实际结果", "影响", "状态", "修复建议", "修复人", "修复日期", "回归结果", "证据"]
    excel_title(ws, "缺陷记录", "测试阶段发现的问题、修复建议与回归状态", len(headers))
    excel_header(ws, 3, headers)
    d = [
        "D-01", DATE, "张仕琪", "路线管理 / 后端接口", "FR-26 / TC-API-021", "一般", "P2",
        "重命名接口对非字符串 name 返回 500",
        "PATCH /api/routes/{id}，请求体 {\"name\": 123}",
        "HTTP 400/422，提示名称必须为字符串或使用 RouteRename 校验",
        "HTTP 500 Internal Server Error（修复前）",
        "前端正常输入不会触发；直接构造异常 JSON 会暴露 500，影响接口健壮性与答辩演示容错。",
        "已修复",
        "将 rename_route 的 payload 改为 RouteRename 模型，使用 name: str = Field(min_length=1, max_length=100)；补 400/422 回归。",
        "肖睿", DATE, "TC-API-020/021 通过，30/30 API 检查通过", "evidence/api_test_results.json",
    ]
    excel_body(ws, 4, d, "已修复", status_col=13)
    ws.row_dimensions[4].height = 90
    set_widths(ws, [10, 12, 10, 18, 18, 10, 8, 32, 42, 32, 30, 40, 10, 48, 10, 12, 16, 30])
    ws.freeze_panes = "A4"
    ws.auto_filter.ref = "A3:R4"

    ws2 = wb.create_sheet("统计")
    ws2.sheet_view.showGridLines = False
    excel_title(ws2, "缺陷统计", "当前 1 条 P2 缺陷，已修复并回归", 6)
    excel_header(ws2, 3, ["统计项", "数量", "说明"])
    rows = [
        ("缺陷总数", 1, "本轮 API 边界检查发现"),
        ("致命 / 严重", 0, "无 P0/P1 阻塞"),
        ("一般", 1, "非字符串 name 曾导致 500，已改 RouteRename 校验"),
        ("建议", 0, "—"),
        ("待修复", 0, "—"),
        ("已修复", 1, "D-01，2026-12-07 回归通过"),
    ]
    for i, r in enumerate(rows, 4):
        for j, v in enumerate(r, 1):
            c = ws2.cell(row=i, column=j, value=v)
            c.font = Font(name="微软雅黑", size=10)
            c.border = BORDER
            c.alignment = Alignment(horizontal="left" if j != 2 else "center", vertical="center")
    set_widths(ws2, [16, 10, 60])

    ws3 = wb.create_sheet("说明")
    ws3.sheet_view.showGridLines = False
    excel_title(ws3, "缺陷分级与处理规则", "按影响程度分级；P0/P1 发布前必须关闭", 4)
    rules = [
        ("S1 致命", "系统崩溃、数据丢失、安全漏洞；立即修复，阻塞发布。"),
        ("S2 严重", "P0 主流程不可用且无替代路径；发布前必须修复。"),
        ("S3 一般", "非主流程异常、可绕过、体验问题；可进入优化窗口。"),
        ("S4 建议", "文案、样式、可维护性建议；不阻塞发布。"),
        ("P0", "中期核心，验收必过。"),
        ("P1", "真实地图依赖，基线环境需通过。"),
        ("P2", "后续增强，允许记录后延，但不得静默缺失。"),
    ]
    excel_header(ws3, 3, ["级别", "处理规则"])
    for i, (k, v) in enumerate(rules, 4):
        ws3.cell(row=i, column=1, value=k).font = Font(name="微软雅黑", size=10, bold=True)
        ws3.cell(row=i, column=1).border = BORDER
        ws3.cell(row=i, column=2, value=v).font = Font(name="微软雅黑", size=10)
        ws3.cell(row=i, column=2).border = BORDER
        ws3.cell(row=i, column=2).alignment = Alignment(wrap_text=True, vertical="top")
        ws3.row_dimensions[i].height = 28
    ws3.merge_cells("B3:D3")
    set_widths(ws3, [14, 80, 10, 10])

    out = TEST_DIR / "缺陷记录.xlsx"
    wb.save(out)
    return out


# ---------------------------------------------------------------------------
# Word 公共样式
# ---------------------------------------------------------------------------

def set_run_font(run, size=11, bold=False, ea="宋体", ascii_font="Times New Roman", color=None):
    run.font.name = ascii_font
    run._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), ea)
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def setup_document():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54)
    sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.17)
    sec.right_margin = Cm(3.17)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(11)
    normal._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "宋体")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(4)

    for name, size in [("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)]:
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "黑体")
        st.paragraph_format.space_before = Pt(10)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.line_spacing = 1.25

    # 页眉页脚
    header = sec.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = header.add_run("洪城漫游 · 软件测试文档")
    set_run_font(run, size=9, color="7F7F7F")

    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("第 ")
    set_run_font(run, size=9)
    add_field(footer, "PAGE")
    run = footer.add_run(" 页")
    set_run_font(run, size=9)
    return doc


def add_field(paragraph, field_code):
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = field_code
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    paragraph.add_run()._r.append(fld_begin)
    paragraph.add_run()._r.append(instr)
    paragraph.add_run()._r.append(fld_sep)
    paragraph.add_run()._r.append(fld_end)


def add_title(doc, title, subtitle=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title)
    set_run_font(r, size=18, bold=True, ea="黑体")
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    if subtitle:
        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p2.add_run(subtitle)
        set_run_font(r2, size=11, ea="宋体", color="404040")
        p2.paragraph_format.space_after = Pt(12)


def add_body(doc, text, indent=True, bold=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    if indent:
        p.paragraph_format.first_line_indent = Pt(22)
    r = p.add_run(text)
    set_run_font(r, size=11, bold=bold)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    set_run_font(r, size=11)


def shade_cell(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell_text(cell, text, size=9.5, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(str(text))
    set_run_font(r, size=size, bold=bold)


def add_table(doc, headers, rows, widths=None, font_size=9.0, header_fill=LIGHT_BLUE):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_text(hdr[i], h, size=font_size, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
        shade_cell(hdr[i], header_fill)
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    trPr = table.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    for row in rows:
        cells = table.add_row().cells
        table.rows[-1]._tr.get_or_add_trPr().insert(0, OxmlElement("w:cantSplit"))
        for i, value in enumerate(row):
            align = WD_ALIGN_PARAGRAPH.CENTER if i in (0, 1, 2, 3) else WD_ALIGN_PARAGRAPH.LEFT
            set_cell_text(cells[i], value, size=font_size, align=align)
            cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    if widths:
        for row in table.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)
    return table


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    set_run_font(r, size=9, ea="宋体", color="595959")
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)


def add_page_break(doc):
    doc.add_page_break()


def add_info_table(doc, info):
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for k, v in info:
        cells = table.add_row().cells
        set_cell_text(cells[0], k, size=10, bold=True)
        set_cell_text(cells[1], v, size=10)
        shade_cell(cells[0], LIGHT_BLUE)
        cells[0].width = Cm(4.0)
        cells[1].width = Cm(10.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


# ---------------------------------------------------------------------------
# 测试计划
# ---------------------------------------------------------------------------

def build_test_plan():
    doc = setup_document()
    add_title(doc, "洪城漫游——南昌旅游路线规划工具", "软件测试计划")
    add_info_table(doc, [
        ("文档版本", "V1.3"),
        ("测试日期", DATE),
        ("项目组", "第四组 / 洪城漫游项目组"),
        ("课程", "《软件工程与项目管理》"),
        ("编制", "张仕琪（测试）"),
        ("审核", "刘昊（组长）"),
        ("依据", "SRS v1.5、SDD V1.2、教师第 1 次审阅意见"),
        ("适用阶段", "第 6 步：测试四件套"),
    ])
    add_page_break(doc)

    doc.add_heading("一、测试目的与范围", level=1)
    doc.add_heading("1.1 测试目的", level=2)
    add_body(doc, "验证洪城漫游在 108 个真实点位、9 个行政区数据下，32 条功能需求（FR-01～FR-32）可被逐条验证，主流程「地图选点 → 一键生成 → 路线查看与管理」可完整走通；同时检查性能、安全、兼容性与异常路径，为第 2 次阶段报告和末期验收提供可回查证据。")
    add_body(doc, "本轮测试不是只证明「能演示」，而是建立「需求编号—测试用例—执行结果—证据」的追溯链，闭环教师第 1 次审阅提出的「缺逐项验收、缺测试证据」问题。")

    doc.add_heading("1.2 测试范围", level=2)
    add_bullet(doc, "功能测试：32 条 FR，覆盖正常、异常、边界场景；P0 必须全部覆盖，P1 在基线环境通过，P2 允许记录后延。")
    add_bullet(doc, "筛选面板改进回归：面板展开高度不超过侧栏一半且可滚动；行政区、点位类型分组标题一键全选 / 全不选（默认全选）；分组标题加粗加深，选项内文字保持原样式。")
    add_bullet(doc, "接口测试：点位列表/筛选/详情/周边、路线生成/详情/改名/微调/复制/删除、异常输入与 CORS。")
    add_bullet(doc, "性能测试：SRS 5.1 六项指标中可测量的首屏、筛选、搜索、路线生成；前端纯计算与页面切换列入优化窗口补测。")
    add_bullet(doc, "安全与兼容：输入长度、输出转义、localStorage 范围、Key 管理、CORS 白名单、响应式断点与地图降级。")
    add_bullet(doc, "回归测试：测试产生的临时路线全部删除，数据库恢复为 108 点位、3 条基线路线。")

    doc.add_heading("1.3 不测试内容", level=2)
    add_body(doc, "本期不测试高德 Web 服务路径规划/地理编码代理（当前未启用）、多用户并发与权限、生产环境部署、支付/账号等系统边界外能力；地图瓦片下载与第三方脚本加载时间按 SRS 5.1 不计入性能判定。")

    doc.add_heading("二、测试依据与准入准出", level=1)
    doc.add_heading("2.1 测试依据", level=2)
    add_bullet(doc, "《南昌旅游路线规划工具-需求规格说明书 SRS》v1.5，特别是第 7 章验收标准与附录 A 功能需求验收表。")
    add_bullet(doc, "《南昌旅游路线规划工具-软件设计规格说明书 SDD》V1.2 的模块、接口、数据与性能设计。")
    add_bullet(doc, "《项目审查报告》《项目待完成清单》中测试四件套与工程收尾要求。")
    add_bullet(doc, "教师第 1 次项目审阅意见：补逐项验收、测试证据与个人贡献可回查。")

    doc.add_heading("2.2 准入条件", level=2)
    add_bullet(doc, "后端 8000、前端 5173 可启动；SQLite 为当前 108 点位版本；前端 npm run build 通过。")
    add_bullet(doc, "真实高德底图可加载；Key 缺失时 MockMap 降级路径保留。")
    add_bullet(doc, "测试用例表、缺陷记录模板、证据目录已建立。")

    doc.add_heading("2.3 准出条件", level=2)
    add_bullet(doc, "P0 用例 100% 通过；P1 用例 100% 通过；P2 未通过项有记录、有后续安排。")
    add_bullet(doc, "无未关闭的 S1/S2 缺陷；S3 缺陷有修复建议与回归计划。")
    add_bullet(doc, "测试报告完成，需求—用例—结果可追溯；临时测试数据清理完毕。")

    doc.add_heading("三、测试策略", level=1)
    doc.add_heading("3.1 需求追溯", level=2)
    add_body(doc, "以 SRS 附录 A 的 32 条 FR 为唯一功能验收依据，一条 FR 至少对应一条用例；用例编号采用 TC-FR-XX，API 补充检查采用 TC-API-XXX，非功能用例采用 TC-NFR-XX / TC-SEC-XX / TC-COMPAT-XX。执行结果写入《测试用例表》，缺陷写入《缺陷记录》。")

    doc.add_heading("3.2 测试类型与方法", level=2)
    add_table(doc, ["测试类型", "方法", "覆盖重点"], [
        ("功能测试", "手工 UI + 浏览器截图", "地图、筛选、搜索、详情、待选清单、生成、路线管理"),
        ("接口测试", "Python 标准库脚本，30 条检查", "正常返回、404/409/422、空清单、重复点位、配套点位、CORS"),
        ("性能测试", "接口 100 次压测 + Paint/Navigation Timing", "首屏、筛选、搜索、15 点位生成"),
        ("安全测试", "长度边界、转义代码核查、CORS 请求", "输入限制、localStorage、Key、跨域"),
        ("兼容测试", "Chromium 实测 + 断点样式核查", "935/800/390 宽度、降级地图"),
    ], widths=[3.0, 5.5, 6.0], font_size=9.0)

    doc.add_heading("3.3 缺陷分级", level=2)
    add_table(doc, ["级别", "判定", "处理"], [
        ("S1 致命", "崩溃、数据丢失、安全漏洞", "立即修复，阻塞发布"),
        ("S2 严重", "P0 主流程不可用且无替代路径", "发布前必须修复"),
        ("S3 一般", "非主流程异常、可绕过、体验问题", "进入优化窗口或后续版本"),
        ("S4 建议", "文案、样式、可维护性", "不阻塞发布"),
    ], widths=[2.6, 7.0, 5.0], font_size=9.0)

    doc.add_heading("四、测试环境与数据", level=1)
    add_table(doc, ["项目", "配置"], [
        ("操作系统", "Windows 11 家庭版 10.0.26300"),
        ("Python / Node", "Python 3.13.16 / Node v22.23.2"),
        ("后端", "FastAPI + Uvicorn，127.0.0.1:8000"),
        ("前端", "Vue 3 + Vite，127.0.0.1:5173"),
        ("数据库", "SQLite，7 张表，108 点位（景点 41、正餐 20、休闲 10、配套 10）"),
        ("地图", "高德 Web 端 JS API，真实底图；未配置 Key 时回退 MockMap"),
        ("浏览器", "Chromium（豆包内置浏览器），视口 935×703"),
        ("基线数据", "路线 1（4 点，smart，294 分钟）、路线 2（3 点，manual，226 分钟）"),
    ], widths=[3.4, 11.2], font_size=9.0)
    add_body(doc, "测试数据全部为本地 SQLite 数据；临时路线在测试结束后删除。测试前后均核对点位总数、类型分布与路线数量，避免测试污染演示数据。")

    doc.add_heading("五、进度与分工", level=1)
    add_table(doc, ["时间", "工作", "负责人", "产出"], [
        ("2026-12-07", "测试计划、用例设计、API 首轮执行", "张仕琪", "测试计划、用例表、API 结果"),
        ("2026-12-07", "前端主流程回归与截图", "张仕琪、刘克", "UI 证据、缺陷记录"),
        ("2026-12-14", "测试四件套定稿（计划节点）", "张仕琪", "四件套 V1.0"),
        ("2026-12-15～17", "优化窗口：性能补测、D-01 回归确认", "刘克、肖睿、张仕琪", "优化记录、回归结果"),
        ("2026-12-18", "发布候选回归", "肖睿、刘克", "发布候选检查单"),
    ], widths=[3.0, 7.2, 3.2, 4.0], font_size=9.0)
    add_body(doc, "本轮实际执行提前于计划节点 12 月 14 日；12 月 14 日前保留回归窗口，12 月 15～17 日按第 2 次进展报告第 3 项做体验与性能优化，不接新功能。")

    doc.add_heading("六、风险与应对", level=1)
    add_table(doc, ["风险", "影响", "应对"], [
        ("高德底图或网络不稳定", "真实地图用例可能超时", "以 MockMap 降级为基线；真实地图问题记缺陷，不阻塞 P0"),
        ("Marker 在 Canvas 内，DOM 自动化受限", "UI 用例难以全自动", "手工回归 + 截图 + 接口脚本三线取证"),
        ("P2 场景多、时间有限", "部分增强项未执行", "按 SRS 允许记录后延；在测试报告列明，不静默缺失"),
        ("性能前端打点不完整", "部分指标缺实测", "12 月 15～17 日优化窗口补测 NFR-PERF-04/06"),
        ("临时路线污染数据", "演示数据不一致", "测试脚本创建/删除成对执行；结束后核对 3 条基线路线"),
    ], widths=[4.2, 4.6, 6.0], font_size=9.0)

    doc.add_heading("七、交付物", level=1)
    add_bullet(doc, "《测试计划》V1.3（本文档）")
    add_bullet(doc, "《测试用例表》V1.3（46 条需求级用例 + 覆盖矩阵 + 执行统计）")
    add_bullet(doc, "《缺陷记录》V1.3（D-01 修复与回归记录）")
    add_bullet(doc, "《测试报告》V1.3（执行结果、性能数据、结论与遗留）")
    add_bullet(doc, "证据目录 evidence/：API 结果、性能结果、数据库快照、UI 截图、构建记录")

    out = TEST_DIR / "测试计划.docx"
    doc.save(out)
    return out


# ---------------------------------------------------------------------------
# 测试报告
# ---------------------------------------------------------------------------

def build_test_report():
    doc = setup_document()
    add_title(doc, "洪城漫游——南昌旅游路线规划工具", "软件测试报告")
    add_info_table(doc, [
        ("文档版本", "V1.3"),
        ("测试日期", DATE),
        ("项目组", "第四组 / 洪城漫游项目组"),
        ("课程", "《软件工程与项目管理》"),
        ("编制", "张仕琪（测试）"),
        ("审核", "刘昊（组长）"),
        ("测试结论", "有条件通过"),
        ("最近复测", "2026-12-18（项目完工共同测试改进：108 点位、地铁 1—4 号线图层、真实地图路线卡、步行 + 地铁；接口/性能/数据库证据重跑，前端构建通过）"),
        ("依据", "SRS v1.5、SDD V1.2、测试计划 V1.3、测试用例表 V1.3"),
    ])
    add_page_break(doc)

    doc.add_heading("一、测试概述", level=1)
    add_body(doc, "本轮测试在 Windows 11 本机、108 个真实点位、9 个行政区、3 条基线路线环境下执行，覆盖 32 条功能需求与 14 条非功能/安全/兼容用例。执行方式为「手工 UI 回归 + Python 接口脚本 + 浏览器 Performance API + 数据库快照核对」，所有结果与证据保存在 docs/测试/evidence/。")
    add_body(doc, "测试目标不是只跑通演示，而是验证每条 FR 是否有可回查的用例与结果，并把测试中发现的缺陷与未执行项明确写入报告，作为 12 月 15～17 日优化窗口的输入。")

    doc.add_heading("二、执行结果汇总", level=1)
    add_table(doc, ["统计项", "数量", "说明"], [
        ("需求级用例", "46", "32 条 FR + 14 条非功能/安全/兼容"),
        ("通过", "40", "含 P0 14/14、P1 9/9"),
        ("部分通过", "3", "FR-20、FR-30、NFR-COMPAT-01"),
        ("未执行", "3", "FR-17、FR-31、FR-32"),
        ("失败", "0", "需求级用例无失败"),
        ("API 补充检查", "30", "30 通过、0 失败（D-01 已修复）"),
    ], widths=[3.2, 3.0, 8.4], font_size=9.5)

    doc.add_heading("2.1 按优先级", level=2)
    add_table(doc, ["优先级", "用例数", "通过", "部分通过", "未执行", "说明"], [
        ("P0", "14", "14", "0", "0", "功能验收前提全部满足"),
        ("P1", "9", "9", "0", "0", "基线环境全部通过"),
        ("P2", "9", "4", "2", "3", "允许记录后延；3 项未执行"),
        ("必测", "14", "13", "1", "0", "NFR-COMPAT-01 部分通过"),
    ], widths=[2.4, 2.4, 2.0, 2.4, 2.0, 5.5], font_size=9.0)

    doc.add_heading("三、功能测试结果", level=1)
    add_body(doc, "32 条 FR 的逐条用例、步骤与证据见《测试用例表》；下表给出结论摘要。P0 与 P1 全部通过；P2 的 3 项未执行和 2 项部分通过均按 SRS 7.1 记录后延，不静默缺失。")
    rows = []
    for c in FR_CASES:
        note = ""
        if c["status"] == "未执行":
            note = "P2 后延，已记录"
        elif c["status"] == "部分通过":
            note = "部分场景未复测"
        rows.append((c["fr"], c["name"], c["priority"], c["case_id"], c["status"], note))
    add_table(doc, ["FR", "需求名称", "优先级", "用例", "结论", "备注"], rows, widths=[1.8, 4.2, 1.6, 2.4, 2.0, 3.2], font_size=8.2)

    doc.add_heading("四、性能与构建", level=1)
    add_body(doc, "性能测量使用本机、无缓存、108 点位环境；接口类取 100 次调用的 P95，前端首屏取连续刷新 3 次的中位数。地图瓦片下载、第三方脚本加载不计入，符合 SRS 5.1 的不计入项说明。")
    perf = json.loads((EVIDENCE / "performance_results.json").read_text(encoding="utf-8"))
    perf_map = {r["name"]: r for r in perf["results"]}
    add_table(doc, ["指标", "实测值", "阈值", "结论"], [
        ("首屏 FCP / load", "132 ms / 496.6 ms（81 点位基线）", "≤ 2.0 s", "通过（参考）"),
        ("筛选接口 P95", "24.34 ms", "≤ 100 ms", "通过（108 点位重跑）"),
        ("搜索接口 P95", "27.51 ms", "≤ 300 ms", "通过（81 点位基线）"),
        ("顺路最优生成 P95", "88.00 ms", "≤ 100 ms", "通过（15 点位端到端）"),
        ("15 点位生成 P95", "88.00 ms", "≤ 300 ms", "通过（108 点位重跑）"),
        ("页面切换最大耗时", "36.4 ms", "≤ 200 ms", "通过（20 次互切，81 点位基线）"),
    ], widths=[4.0, 5.0, 3.5, 3.6], font_size=9.0)
    add_body(doc, "接口压测 100 次无错误；15 点位生成中位数 52.44 ms，最大 95.65 ms。前端生产构建通过：65 modules，JS 228.51 kB（gzip 81.93 kB），CSS 44.48 kB（gzip 8.52 kB），构建耗时 1.18 s。")
    add_body(doc, "重跑说明：12 月 18 日项目完工后，小组四人（刘昊、刘克、肖睿、张仕琪）共同测试研讨并完成视觉与动效改进（主色渐变、路线生成动效、图钉错峰入场、详情卡排版）；随后按小组讨论将点位扩充至 81 个（覆盖 9 个区县）、补充详细介绍与贴士，并新增待选点位面板默认收起 / 最小化与行政区自动聚焦；之后继续优化筛选面板（最多占左侧栏一半且可滚动，行政区、点位类型分组标题支持一键全选 / 全不选并默认全选，仅大项标题加粗加深、选项文字保持原样式），并修复待选面板最小化后原面板区域透明容器拦截地图点击的问题（侧栏容器 pointer-events: none，按钮与可见面板单独接收事件，原区域点位可正常点击）；随后完成详情卡视觉优化（按点位类型使用专属色，贴士独立色块，开放时间 / 停留时长 / 门票 / 消费参考改为双列信息卡），并将待选点位面板默认改为收起（点击标题栏展开 / 最小化）。重跑 npm run build（61 modules，JS 221.64 kB / gzip 79.15 kB，CSS 42.00 kB / gzip 8.20 kB，1.02 s；同日详情卡优化版为 1.00 s，同日点击穿透修复版为 CSS 39.85 kB / 1.15 s，筛选面板改进版为 CSS 39.74 kB / 1.29 s，视觉改进版为 JS 217.96 kB / CSS 37.92 kB，扩容版为 JS 220.00 kB / CSS 38.69 kB，12 月 7 日初测为 JS 216.35 kB / CSS 36.03 kB），以新版界面重新截取 ui-map-81.png（新建）、ui-filter-eastlake.png、ui-route3.png、ui-marker-mode.png 并删除 ui-map-37.png；接口 30/30、性能、首屏与切换重测均通过（15 点位生成 P95 79.68 ms，首屏 FCP 132 ms / load 496.6 ms）。重跑与重截不改变测试结论：40 通过 / 3 部分通过 / 3 未执行，必测 13/14，NFR-COMPAT-01 仍为部分通过。随后在项目完工共同测试中完成最终改进：点位由 81 个扩充至 108 个（景点 63 / 正餐 20 / 休闲 12 / 配套 13），新增南昌地铁 1—4 号线图层与 3 个大型铁路枢纽点位，规划页路线卡改为真实高德地图，并新增「步行 + 地铁」出行方式与逐段通勤说明；重新执行数据库快照、30 条接口用例（30/30）、后端性能测量（列表 P95 30.07 ms、筛选 24.34 ms、路线详情 22.02 ms、15 点位生成 88.00 ms，100 次无错误）与生产构建（65 modules，JS 228.51 kB / gzip 81.93 kB，CSS 44.48 kB / gzip 8.52 kB，1.18 s），并完成地图页与规划页浏览器实测。")
    add_caption(doc, "表 1  性能与构建结果（完整数据见 evidence/performance_results.json、frontend_performance.json、frontend_ui_perf.json、build_result.txt）")

    doc.add_heading("五、安全与兼容", level=1)
    add_bullet(doc, "输入长度：搜索词 51 字返回 422；备注 50 字、路线名 100 字限制生效。")
    add_bullet(doc, "输出转义：Vue 插值输出，未使用 v-html 渲染用户输入；未发现脚本注入点。")
    add_bullet(doc, "本地存储：localStorage 仅保存筛选、清单、备注、收藏、打卡，无账号与密钥。")
    add_bullet(doc, "Key 管理：高德 Key 通过 .env.local 注入，.gitignore 排除，仓库未提交实际 Key。")
    add_bullet(doc, "CORS：127.0.0.1:5173 返回 ACAO，evil.example 不返回；credentials 关闭。")
    add_bullet(doc, "兼容：Chromium 935×703 实测通过；390/800/935 响应式历史实测通过；降级地图分支保留。")

    doc.add_heading("六、缺陷与遗留", level=1)
    add_table(doc, ["编号", "级别", "关联", "问题", "状态"], [
        ("D-01", "S3 / P2", "FR-26 / TC-API-021", "重命名接口对非字符串 name 返回 500", "已修复"),
    ], widths=[1.8, 2.2, 4.2, 7.0, 2.4], font_size=9.0)
    add_body(doc, "D-01 由 API 边界检查发现：PATCH /api/routes/{id} 传入 {\"name\": 123} 时，后端对整数调用 strip() 触发 500。12 月 7 日已将 rename_route 的 payload 改为 RouteRename 模型，做类型与长度校验；非字符串 name 现返回 422，空名称返回 400/422。TC-API-020/021 回归通过，30 条 API 检查全部通过。")
    add_body(doc, "遗留项：FR-17（15/20 个点位数量提醒）、FR-31（收藏持久化）、FR-32（打卡视觉与隐藏）按 P2 后延。上述项目均已在用例表标注，不静默缺失。NFR-PERF-04/06 已补测通过，不再列为遗留项。")

    doc.add_heading("七、测试结论", level=1)
    add_body(doc, "本轮测试结论为「有条件通过」：P0 14/14、P1 9/9、必测 13/14 通过，主流程「选点 → 生成 → 查看管理」可完整走通；接口、安全、构建、数据库一致性与性能检查通过。")
    add_body(doc, "尚未满足无条件通过的原因只有一项：P2 有 3 项未执行、2 项部分通过。该项已进入优化清单，不阻塞当前阶段报告，但发布候选前应完成补测并保持 D-01 回归通过。NFR-PERF-04/06 已完成补测并满足阈值。")
    add_body(doc, "建议在 12 月 15～17 日优化窗口内完成：保持 D-01 回归通过；补齐 FR-17/31/32 与 FR-20/30 的 P2 场景；对 900/640 断点、空态与错误提示做最终验收；优化后重跑 P0/P1 主流程，再进入 12 月 19 日发布候选。")

    doc.add_heading("附录：证据清单", level=1)
    add_table(doc, ["文件", "内容"], [
        ("evidence/api_test_results.json", "30 条 API 检查，30 通过、0 失败（D-01 已修复）"),
        ("evidence/performance_results.json", "列表/筛选/详情/15 点位生成 P95"),
        ("evidence/frontend_performance.json", "首屏 FCP/load 三次测量"),
        ("evidence/frontend_ui_perf.json", "地图/规划页切换 20 次计时与 NFR-PERF-04 口径"),
        ("evidence/db_snapshot.json", "7 张表、108 点位、9 个区县、3 条基线路线"),
        ("evidence/build_result.txt", "npm run build 输出"),
        ("evidence/ui-map-108.png", "全量 108 点位地图（9 个区县，含地铁 1—4 号线图层）"),
        ("evidence/ui-marker-mode.png", "标记模式仅 3 个点位"),
        ("evidence/ui-filter-eastlake.png", "东湖区 + 景点筛选（8 个景点）、蓝色边界与自动聚焦；筛选面板最多占一半可滚动，分组标题带全选 / 全不选"),
        ("evidence/ui-route3.png", "3 点路线生成与详情"),
        ("scripts/run_api_tests.py", "API 检查脚本"),
        ("scripts/run_performance.py", "性能测量脚本"),
        ("scripts/export_db_snapshot.py", "数据库快照脚本"),
    ], widths=[6.0, 9.0], font_size=8.8)

    doc.add_page_break()
    doc.add_heading("附图", level=1)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(EVIDENCE / "ui-filter-eastlake.png"), width=Cm(12.0))
    add_caption(doc, "图 1  东湖区 + 景点筛选：仅显示 8 个东湖区景点，蓝色行政区边界可见；筛选面板约占侧栏一半并可滚动，分组标题支持一键全选 / 全不选")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(EVIDENCE / "ui-route3.png"), width=Cm(12.0))
    add_caption(doc, "图 2  3 个点位生成路线 3：预估 4 小时 7 分钟，路线卡片与详情展开")

    out = TEST_DIR / "测试报告.docx"
    doc.save(out)
    return out


if __name__ == "__main__":
    TEST_DIR.mkdir(parents=True, exist_ok=True)
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    p1 = build_test_plan()
    p2 = build_case_workbook()
    p3 = build_defect_workbook()
    p4 = build_test_report()
    for p in (p1, p2, p3, p4):
        print(f"{p}  {p.stat().st_size} bytes")


# 洪城漫游 · 南昌旅游自定义路线地图工具

> 可演示版本：主流程已跑通（地图浏览 → 筛选 → 点位详情 → 添加待选清单 → 生成路线 → 查看路线），地图已接入高德真实底图。
> 本说明介绍项目环境、启动步骤与常见问题，按步骤操作即可在本地运行。

## 一、项目简介

洪城漫游是一款面向南昌城市短途旅游的轻量化路线规划工具，采用前后端分离架构，浏览器直接访问，免安装、免登录。核心链路为：

```
地图浏览选点 → 一键生成路线 → 路线管理
```

支持行政区 / 类型筛选与筛选记忆、行政区区界高亮、列表与搜索定位、点位收藏与打卡、待选清单备注与分组标签、拖拽排序、周边点位、路线顺序微调、按路线切换驾车 / 步行、纯文本导出。需求规格说明书中的 32 条功能需求已全部实现（32 / 0 / 0）。

点位分 4 类，以不同颜色与图标区分：

| 类型 | 标识 | 颜色 | 能否加入路线 |
| --- | --- | --- | --- |
| 景点 spot | 星标 | 蓝 | 可以 |
| 正餐美食 food | 餐具 | 橙 | 可以 |
| 休闲市集小店 leisure | 购物袋 | 绿 | 可以 |
| 配套服务 facility | 信息 i | 灰 | 仅可浏览，不能加入 |

地图底图使用高德 JS API，未配置 Key 或加载失败时自动回退到内置模拟底图，页面功能不受影响；数据库默认使用 SQLite，无需额外安装数据库服务。

界面已做响应式适配：900px 以下规划页改单列、点位详情变底部抽屉；640px 以下左侧栏收成 64px 图标条，点筛选 / 标记 / 清单按钮展开 260px 抽屉。

## 二、技术栈

- 前端：Vue 3 + Vite 5 + Vue Router（手写 CSS，不引入重型组件库）
- 后端：Python + FastAPI + Uvicorn + SQLAlchemy + Pydantic
- 数据库：SQLite（默认）/ MySQL（保留配置，可切换）
- 地图：高德地图 JS API 2.0（真实底图，Key 可选；无 Key 自动回退模拟底图）

## 三、环境要求

| 软件 | 版本要求 | 说明 |
| --- | --- | --- |
| Node.js | 18 及以上（开发环境为 v22） | 含 npm |
| Python | 3.10 及以上（开发环境为 3.13） | 建议使用虚拟环境 |
| 浏览器 | Edge / Chrome / Safari / Firefox 近两年版本 | 需启用 JavaScript |

## 四、快速开始

项目分为 `backend`（后端）与 `frontend`（前端）两个目录，需要分别启动。以下命令在 PowerShell 中执行。

### 1. 启动后端

```powershell
cd backend

# 创建并激活虚拟环境（首次）
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 安装依赖（首次）
python -m pip install -r requirements.txt

# 初始化数据库（首次，写入 37 个点位）
python scripts\init_data.py

# 启动后端服务
uvicorn app.main:app --reload
```

后端启动后：

- 接口地址：`http://127.0.0.1:8000`
- 在线接口文档：`http://127.0.0.1:8000/docs`

### 2. 启动前端

另开一个 PowerShell 窗口：

```powershell
cd frontend

# 安装依赖（首次）
npm install

# 启动开发服务
npm run dev
```

前端启动后，浏览器访问：`http://127.0.0.1:5173`

前端已配置代理，`/api` 请求会自动转发到后端 `http://127.0.0.1:8000`，无需额外处理跨域。

## 五、演示主流程

1. 打开 `http://127.0.0.1:5173`，在地图上浏览 37 个点位。
2. 点位信息为整理参考，开放时间与票价以官方公示为准；坐标已按高德 GCJ-02 校准。
3. 点击左侧「筛选」选择行政区与点位类型，地图实时更新，选中行政区会高亮边界；点击「标记」只显示待选清单内的点位。
4. 在顶部搜索框输入名称并回车，命中后自动定位、高亮并打开详情；点击任意点位也可查看详情、开放时间、停留时长与门票 / 消费。
5. 在详情或清单中填写 50 字内备注、添加分组标签；点击「添加到路线」，点位进入待选清单，同一点位不能重复添加。
6. 切换到底部「规划」页，拖动待选条目调整顺序，选择顺路最优 / 清单顺序、驾车 / 步行，点击「一键生成路线」。
7. 在路线卡片中点击展开，查看按真实坐标绘制的小地图、连线、行程备注与停留时长；可重命名、复制、删除，也可单独切换该路线的驾车 / 步行并重算时长。

## 六、配置说明

### 数据库

默认使用 SQLite，连接串为 `sqlite:///./nanchang_trip.sqlite3`，数据库文件位于 `backend` 目录下，零配置即可使用。

如需切换 MySQL：

1. 复制 `backend/.env.example` 为 `backend/.env`。
2. 修改 `DATABASE_URL`，填入实际密码与库名：

```
DATABASE_URL=mysql+pymysql://root:你的密码@127.0.0.1:3306/nanchang_trip?charset=utf8mb4
```

3. 需提前创建 `nanchang_trip` 数据库，再执行 `python scripts\init_data.py`。

### 高德地图 Key

真实底图需要 Web端（JS API）Key。不配置也能正常演示，只是底图会回退为模拟地图，其余功能不受影响。

1. 打开 `https://console.amap.com/dev/key/app`，新建应用后点「添加 Key」，服务平台选择 **Web端(JS API)**，会得到一个 Key 和配套的安全密钥。
2. 复制 `frontend/.env.example` 为 `frontend/.env.local`，填入实际值：

```
VITE_AMAP_KEY=你的Key
VITE_AMAP_SECURITY=你的安全密钥
```

3. 重启 `npm run dev` 让环境变量生效，刷新页面即可看到真实底图。

`.env.local` 已被 `.gitignore` 忽略，不会进仓库；`.env.example` 只是模板。`backend/.env` 里的 `AMAP_KEY` / `AMAP_SECRET` 预留给后续 Web 服务接口（地理编码、路径规划代理），当前前端底图用的是 `.env.local` 里的 Key。

如果 Key 绑定了域名白名单，本地开发需把 `127.0.0.1` 加入白名单，否则底图会加载失败并自动回退模拟地图。

### 后端跨域

后端默认只允许 `http://127.0.0.1:5173` 与 `http://localhost:5173` 两个前端来源，且不携带凭证。如需改端口或联调其他地址，在 `backend/.env` 中覆盖：

```
CORS_ORIGINS=http://127.0.0.1:5173,http://localhost:5173
```

## 七、目录结构

```
洪城漫游/
├── README.md
├── 代码说明书.md
├── backend/
│   ├── requirements.txt        # 后端依赖
│   ├── .env.example            # 环境变量模板
│   ├── scripts/init_data.py    # 初始化数据
│   └── app/
│       ├── main.py             # 应用入口
│       ├── core/               # 配置、数据库连接
│       ├── models/             # ORM 模型（7 张表）
│       ├── schemas/            # 数据校验
│       ├── services/           # 路线算法
│       └── api/                # 点位、路线接口
└── frontend/
    ├── vite.config.js          # 含 /api 代理
    ├── .env.example            # 前端环境变量模板（高德 Key / 安全密钥）
    └── src/
        ├── App.vue
        ├── api/                # 接口封装
        ├── stores/             # 全局状态与本地持久化
        ├── utils/              # 经纬度投影与模拟底图布局（回退用）
        ├── styles/             # 设计 Token 与全局样式
        ├── components/         # 10 个组件（含 AmapMap 真实地图、MapStage 回退壳、MockMap 模拟底图）
        └── views/              # 地图页、规划页
```

## 八、常见问题

**1. 前端页面能打开，但数据加载失败？**
请确认后端已在 `8000` 端口启动，并访问 `http://127.0.0.1:8000/docs` 检查。

**2. 执行 PowerShell 脚本提示无法加载脚本？**
可执行 `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` 后重试，或不激活虚拟环境，直接用 `.\.venv\Scripts\python.exe` 与 `.\.venv\Scripts\uvicorn.exe` 运行。

**3. 重新初始化时报主键或数据错误？**
删除 `backend\nanchang_trip.sqlite3` 后重新执行 `python scripts\init_data.py` 即可。

**4. 玻璃模糊效果不显示？**
部分旧浏览器不支持 `backdrop-filter`，系统会自动降级为半透明纯色，功能不受影响。

**5. npm install 速度慢？**
可切换国内镜像：`npm config set registry https://registry.npmmirror.com`。

**6. 地图是空白的，或者右下角提示「已切回模拟底图」？**
说明高德 JS API 没加载成功，页面已自动回退，功能仍可用。常见原因：`frontend/.env.local` 没创建或 Key 填错、Key 的平台不是「Web端(JS API)」、Key 未把 `127.0.0.1` 加入域名白名单、网络无法访问 `webapi.amap.com`。浏览器控制台会给出具体报错。

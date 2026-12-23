# pstack & mattpocock skills maps — 中文版

两张 skill 地图的中文复刻：单文件 HTML 版 + Vue 3 SPA 版（iframe 承载、双图标悬浮切换）。

## 文件结构

```
├── rea-analysis/                 # 逆向分析 + 单文件版装配（构建源）
│   ├── pstack-map-zh.html        # pstack skill 地图中文版（单文件，~1.8 MB）
│   ├── mattpocock/
│   │   └── mattpocock-map-zh.html  # Matt Pocock skills 地图中文版（单文件，~0.95 MB）
│   ├── REA-REPORT.md             # 逆向分析报告
│   ├── build-zh.py / build-zh-mt.py  # 装配脚本
│   └── zh/                       # 翻译 overlay JSON
└── pstack-spa/                   # Vue 3 + Vite SPA（双页面 + 悬浮切换器）
    ├── index.html / src/         # SPA 源码（App.vue + PageFrame 等）
    ├── public/pages/             # iframe 承载的地图页（净化版：无顶栏/搜索/筛选）
    └── dist/                     # 构建产物
```

## 单文件版

直接用浏览器打开即可，无需服务器、无外部依赖：

```bash
open rea-analysis/pstack-map-zh.html
open rea-analysis/mattpocock/mattpocock-map-zh.html
```

支持：搜索、按平台筛选（Claude Code / Codex / Cursor）、skill 详情对话框、同类 skill 对比（含术语释义）、SVG 地图缩放/画布模式、明暗主题。

## SPA 版（pstack-spa）

```bash
cd pstack-spa
npm install
npm run dev      # 开发服务器
npm run build    # 构建产物
```

- Vue 3 + Vite，两个地图页通过 iframe 承载、`v-show` 常驻（保留缩放/主题状态）
- 右下角双图标悬浮切换器切换 pstack ↔ mattpocock
- iframe 页面为净化版：移除原顶栏/footer/搜索框/筛选按钮，压缩标题区，聚焦地图本体
- 地图交互完整保留：手势缩放（滚轮/拖拽/捏合）、canvas 模式、skill 对话框、明暗主题

## 装配方法（复现）

中文版不是手工改 HTML，而是由装配脚本从英文原版 + 翻译 overlay JSON 生成：

```
英文原版单文件 HTML（page.html / mattpocock-map.html）
  + zh/ 目录翻译 overlay（struct / skills / glossary / compare / 节点副标题 / youType）
  ↓ build-zh.py / build-zh-mt.py
中文版单文件 HTML
```

替换点覆盖 5 层：
1. `window.SMCOMPARE=` — 对比数据（topic / rows / pick / best / glossary）
2. `var PACK=` — 包数据（meta / L / SN / stages / cats / any / skills / youType）
3. inline.js UI 常量（约 60 条）— 「Show all / When to use it / Overall …」及 aspect 归一化映射
4. HTML chrome — 标题 / 副标题 / 搜索 / 工具栏 / Best-practice order / footer
5. SVG 文本 — START / Stage N / 阶段名 / 分类名 / 节点副标题（按 data-id 逐行替换）/ gap 预折行 / aria-label / title

装配后有机械对齐断言与 Chrome headless + CDP 交互冒烟（对话框打开、对比渲染、搜索过滤、SVG 文本）双保险。

## 翻译边界约定

- skill 名、`/命令`、产品名（pstack、mattpocock、superpowers、impeccable、Stripe、Postgres、Opus、AGENTS.md 等）保留英文
- stage 名、分类名、自然语言描述译中文；`**` / `==` 强调标记与源逐串对齐
- 术语表 key 保留英文、定义中文；中文引号用「」

## 来源致谢

- 原版地图与数据来自 [pstack](https://github.com/) 与 [mattpocock/skills](https://github.com/mattpocock/skills)（v1.3.1, commit 49dd158）的公开 README / SKILL.md / plugin.json
- 本仓库仅是其中文呈现层，内容版权归各自原作者

# REA 逆向分析报告：pstack map

**目标**: https://erictechpro.github.io/super-board/pstack/
**分析日期**: 2026-12-22
**方法**: 静态资产获取 → 结构解析 → 脚本行为还原 → 数据模型提取

## 1. 总体架构

页面是 **单文件自包含 HTML**（1,881,950 字节），零外部依赖（无外链 JS/CSS/字体），全部资源内联：

| 组成部分 | 体积 | 说明 |
|---|---|---|
| HTML body | ~675 KB | header/hero/order/SVG 地图（42KB） |
| `<style>` | 26 KB | 完整 CSS，含亮/暗双主题 |
| `<script>` | 890 KB | 4 个 IIFE 模块 + 2 个全局数据包 |

**构建来源**: 注释表明页面由 `diagrams/pstack/gen.py` 生成——即官方本身就是"数据 JSON + 生成器 → 静态页"的架构。这验证了复刻策略：**重建数据层 + 复用渲染层是官方同构的做法**。

## 2. 模块还原（inline.js, 336 行）

### 模块 A: `SM` 共享对话框组件 (L2-80)
- `SM.Dialog(dlg, opts)` 生成 `<dialog>` 弹层：标题栏 + 滚动条状态 + 关闭按钮
- 轻量 Markdown 渲染 `md()`：`**bold**`、`==highlight==`、`` `code` ``、`[[id]]`（可点击 chip）
- 块类型系统：`p / ul / ol / when / flows / example / chips / note / node`
- `peek()` 生成折叠摘要文本；`preview()` 超过 3 项折叠 + "Show all N"
- "Expand all/Collapse all" 联动 details/more 元素
- 工具函数 `bullets()`（`a • b • c` 分割）、`story()`（`**Situation:** ... (1)... (2)...` 解析）

### 模块 B: 页面模型构建器 (L86-124)
- `PACK` → 对话框模型工厂：`skillModel(id)` / `stageModel(sid)` / `catModel(cid)` / `anyModel(gid)`
- `label(id)` 统一 id → 显示名
- `chipify()` 把文本中的 skill 名自动转成 `[[id]]` chips（按名称长度排序避免子串误匹配）
- 输出 `SMPAGE={model,label,afterFilter}` 与 `SMDATA={search,filt}`（搜索索引/平台过滤）

### 模块 C: 页面行为 (L126-205)
- 主题切换 `#sbtt`：`data-theme` ↔ localStorage `sb-theme`
- 搜索 `#q` + 平台过滤 `.seg button[data-f]`：非命中节点加 `.dim`（opacity .17）
- 过滤状态持久化 localStorage `sm-filter:<path>`；`#fpill` 显示"N greyed out · Show all"
- 对话框打开/关闭/焦点恢复/hash 直达（`#skill-<id>`）
- **比较模块**（SMCOMPARE 驱动）：节点 ≈ 徽标 → 对比表格（多 pack 列、strict ●●○ 圆点、🏆 Best 场景切换 tab、glossary 术语悬停定义、ⓘ 详情 tooltip、超过 5 行折叠）

### 模块 D: 画布模式 + 折叠 (L207-336)
- Canvas 按钮 `#cv-on`：平移/缩放/拖拽重组布局，状态存 localStorage `sm-canvas:<path>`
- 相机 `{cx,cy,k}`、`fit()` 自适应、`zoomAt()` 指数缩放（0.6-4）、滚轮 pinch
- 组折叠 chevron（每列右上角）：折叠时成员隐藏 + 高度收缩；`#cv-col` 全部折叠/展开
- `#cv-reset` 重置布局；布局算法处理组位移 + 边重绘 + trunk 隐藏

## 3. 数据模型（提取产物）

### PACK (130,830 字节 JSON → `pack.json`)
```
stages: 6 个（plan/design/build/test/deploy/maintain）
  字段: id, name, coverage(full/partial/none), principle(带标记), when[], gap, sources[]
cats: 9 个分类（stage 归属 + chain 顺序 + when + chainWhy）
skills: 60 个（plan 5 / design 3 / build 4 / test 6 / deploy 5 / anytime 37）
  字段: name, command(/how 或 null), trigger, platforms[], when[], whatItIs,
        howItWorks[], example{situation,youType,whatHappens,youGet},
        behindTheScenes[][], calls[], next[], sources[], kind(skill/principle),
        group, availability(cursor/claude/both)
any: 11 个 anytime 组（blurb + items）
order/skillStage/SN/L: 布局与文案常量
```

### SMCOMPARE (423,706 字节 JSON → `compare.json`)
```
pack: "pstack"
packs: 4 个 pack 元数据（pstack/mattpocock/impeccable/superpowers，含 logo base64）
groups: 11 组对比（每组: topic, members[], rows[{aspect,values,details}], pick,
        best{overall,why,cases[]}, glossary{178 术语}, sources）
aspects: When/Strict/Steps/Asks you?/Output/Calls/Best size/Edge/Speed/Reviewers/Cost/...
```

### 其他全局
- `SMLOGO`: pstack logo base64（对话框标题栏）
- `SMPLAT`: 3 平台 SVG 图标（claude-code/cursor/codex）

## 4. SVG 地图结构（42,445 字节）

- viewBox `0 0 2012 1280`；箭头 marker `#ah`
- **6 个阶段列**：x=16/346/676/1006/1336/1666，各 330×630；列间 1.5px 分隔线
- **anytime 带**：y=682-1264，两行布局（上行 6 组 y=744-946、下行 5 组 Principles y=958-1264）
- 节点规格：132×64 rx=8；名称 11px mono / 描述 10px sans 两行换行
- 长名节点有 font-size 覆盖（10.0/9.5/9.0/8.1/7.5px，15 处）
- START 徽标：40×13 rx=6.5 圆角，9 处（各链首节点），相对节点 x+88 y-7
- 箭头 14 条（链内连接）；strip 横线 y=70 贯穿全宽（阶段流动方向）
- gap 文本（italic 10.5px）：plan 4 行 / deploy 3 行 "Not covered..."
- emp 文本：maintain 空列 "No skills for this stage"
- 7 个阶段图标（sic）：compass/pen/wrench/flask/rocket/shield-check/infinity

## 5. 交互清单（复刻验收点）

1. 点任意节点/分类/阶段头 → 弹出详情对话框（分块折叠、chips 跳转、示例、流程 pill、来源链接）
2. 比较徽标 ≈ → 对比表（4 pack 列、strict 圆点、🏆 best 场景、glossary 悬停、行折叠）
3. 搜索框实时过滤（dim 不匹配项）
4. 平台过滤（All/Claude Code/Codex/Cursor）+ 灰出计数 pill
5. 主题切换（亮/暗，持久化）
6. Canvas 模式：平移/缩放/+/-/Fit/Reset layout/拖拽组、组折叠 chevron、全部折叠
7. Full screen / 展开模式（hero.exp）
8. hash 直达 `#skill-<id>`、键盘可达（tabindex/role/aria）
9. 状态持久化：主题、过滤、画布相机、折叠、位移

## 6. 复刻与汉化策略

1. **资产层**：复用原 CSS（26KB）与 4 个 JS 模块原样（行为等价）
2. **数据层**：提取 pack.json/compare.json → 新建翻译映射（字符串级替换，专有名词保留）
3. **SVG 层**：坐标全量提取（61 节点/20 组头/14 箭头/7 图标/9 START/7 gap/emp/16 分隔线）→ 重建时替换文本；中文文本宽度不同，保留两行 wrap 逻辑由重建脚本按文本长度生成
4. **翻译边界**（用户确认）：pstack、Cursor、Claude Code、Codex、skill 名、命令 `/how` 等保留英文；Plan/Design/Build/Test/Deploy/Maintain → 计划/设计/构建/测试/部署/维护；正文全部中文
5. UI chrome 文案（Search/Canvas/Full screen/Expand all 等）→ 由模块 JS 内的英文常量替换为中文

## 7. 风险与注意

- chipify 按英文名匹配 chips；中文文本中 skill 名仍是英文原名，匹配逻辑天然兼容
- 对话框内 `peek()`/`cut(70)` 按字符截断，中文更紧凑无碍
- SVG 文本行宽固定（330px 列宽），中文翻译需在重建时重排两行断行
- localStorage key 按 pathname 区分，本地打开互不冲突
- SMCOMPARE 中 superpowers pack 无 logo（原版如此，path=null）

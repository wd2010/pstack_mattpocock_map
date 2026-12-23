#!/usr/bin/env python3
"""装配中文版 pstack map 单文件 HTML。

输入: page.html (英文原版单文件) + zh/ 目录 overlay
输出: pstack-map-zh.html (中文版单文件)

替换点:
1. window.SMCOMPARE= JSON  (compare 数据: topic/rows.values/rows.details/pick/best/sources/glossary)
2. var PACK= JSON          (pack 数据: meta/L/SN/stages/cats/any/skills overlays)
3. inline.js 内 UI 常量    (Show all/Collapse all/When to use it/... 及 aspect 归一化映射)
4. HTML chrome             (title/h1/tagline/搜索 placeholder/seg aria/工具栏/Best-practice order/footer)
5. SVG 文本                (stn/stc/stt/cht/nn/nt/emp/gap + aria-label + title)
"""
import json, re, sys

BASE = '/Users/viki/WorkBuddy/2026-12-22-17-14-31/pstack-clone/rea-analysis'
SRC = BASE + '/page.html'
OUT = BASE + '/pstack-map-zh.html'

html = open(SRC, encoding='utf-8').read()
orig_len = len(html)

# ---------- 载入 overlay ----------
ov = {}
for f in ['skills-zh-1.json', 'skills-zh-2.json', 'skills-zh-3.json']:
    ov.update(json.load(open(f'{BASE}/zh/{f}', encoding='utf-8')))
sz = json.load(open(f'{BASE}/zh/struct-zh.json', encoding='utf-8'))
cmp_zh = {}
for f in ['cmp-zh-a.json', 'cmp-zh-b.json', 'cmp-zh-c.json']:
    cmp_zh.update(json.load(open(f'{BASE}/zh/{f}', encoding='utf-8')))
gloss_zh = json.load(open(f'{BASE}/zh/gloss-zh.json', encoding='utf-8'))
nt_zh = json.load(open(f'{BASE}/zh/nt-zh.json', encoding='utf-8'))
i18n = json.load(open(f'{BASE}/i18n-map.json', encoding='utf-8'))

ASPECT_ZH = i18n.get('aspects') or {
    'When': '何时使用', 'Strict': '严格度', 'Steps': '步骤', 'Asks you?': '是否询问你',
    'Output': '产出', 'Calls': '调用', 'Best size': '适用规模', 'Edge': '独到之处',
    'Speed': '速度', 'Reviewers': '审查者', 'Cost': '成本', 'Failing checks': '失败检查',
    'Touches': '改动范围'
}

def jdump(obj):
    """与原文件一致的 JSON 序列化（json.dump 默认样式: ", " 分隔）"""
    return json.dumps(obj, ensure_ascii=False)

# ---------- 1. SMCOMPARE ----------
dec = json.JSONDecoder()
m = re.search(r'window\.SMCOMPARE=', html)
p = m.end()
cmp_obj, cmp_end = dec.raw_decode(html[p:])
assert cmp_obj['pack'] == 'pstack'
# packs 名称不译（JS 逻辑用于 winner 匹配），pack.name 用于显示——保留英文 pack 名
# groups: key=skill id, value=[group]
new_groups = {}
for sid, gl in cmp_obj['groups'].items():
    g = gl[0]
    z = cmp_zh[g['id']]
    ng = dict(g)
    ng['topic'] = z['topic']
    # rows: aspect 名译中文, values/details 译中文
    new_rows = []
    for r in g['rows']:
        asp_en = r['aspect']
        nr = dict(r)
        nr['aspect'] = ASPECT_ZH.get(asp_en, asp_en)
        nr['values'] = z['values'][asp_en]
        det = r.get('details') or r.get('detail')
        if det:
            nr['details'] = z['details'][asp_en]
        new_rows.append(nr)
    ng['rows'] = new_rows
    ng['pick'] = z['pick']
    nb = dict(g['best'])
    nb['why'] = z['bestWhy']
    nb['cases'] = [{'case': c['case'], 'winner': c['winner'], 'why': c['why']} for c in z['cases']]
    ng['best'] = nb
    ng['sources'] = [{'label': s, 'url': o['url']} for s, o in zip(z['sources'], g['sources'])]
    # glossary: 术语 key 保留英文, 定义中文（gloss-zh 的 key = skill id，与 groups key 一致）
    gl_src = g.get('glossary') or {}
    sec = gloss_zh.get(sid)
    if sec is not None:
        missing = [k for k in gl_src if k not in sec]
        assert not missing, (sid, missing)
        ng['glossary'] = {k: sec[k] for k in gl_src}
    new_groups[sid] = [ng]
cmp_obj['groups'] = new_groups
html = html[:p] + jdump(cmp_obj) + html[p + cmp_end:]
print(f'[1/5] SMCOMPARE replaced: {len(new_groups)} groups')

# ---------- 2. PACK ----------
m = re.search(r'var PACK=', html)
p = m.end()
pack_obj, pack_end = dec.raw_decode(html[p:])
# meta
pack_obj['meta']['tagline'] = sz['meta']['tagline']
pack_obj['meta']['authors'] = sz['meta']['authors']
pack_obj['meta']['sources'] = [
    {'label': lbl, 'url': o['url']} for lbl, o in zip(sz['meta']['sources'], pack_obj['meta']['sources'])
]
# L / SN
for k, v in sz['L'].items():
    pack_obj['L'][k] = v
for k, v in sz['SN'].items():
    pack_obj['SN'][k] = v
# stages
for sid, st in pack_obj['stages'].items():
    z = sz['stages'][sid]
    st['name'] = sz['SN'][sid]
    st['principle'] = z['principle']
    st['when'] = z['when']
    if st.get('gap') and z.get('gap'):
        st['gap'] = z['gap']
    if st.get('sources'):
        st['sources'] = [{'label': s, 'url': o['url']} for s, o in zip(z['sources'], st['sources'])]
    if st.get('name'):
        pass
# cats
for cid, c in pack_obj['cats'].items():
    z = sz['cats'][cid]
    c['name'] = i18n['cats'][next(k for k, v in i18n['cats'].items() if True)] if False else c['name']
    # cat name 用 SVG cht 同款映射（i18n['cats'] key 是英文原名）
    c['name'] = c['name']  # 占位，下面统一替换
for cid, c in pack_obj['cats'].items():
    z = sz['cats'][cid]
    c['blurb'] = z.get('blurb', c['blurb'])
    c['principle'] = z.get('principle', c['principle'])
    c['when'] = z['when']
    c['chainWhy'] = z['chainWhy']
    if c.get('sources'):
        c['sources'] = [{'label': s, 'url': o['url']} for s, o in zip(z['sources'], c['sources'])]
# any
for aid, a in pack_obj['any'].items():
    z = sz['any'][aid]
    a['blurb'] = z['blurb']
# cat/any/stage 的 name 翻译映射
CAT_NAME = {en: zh for en, zh in {
    'Learn the code first': '先读懂代码', 'Plan a big or unattended job': '规划大型或无人值守任务',
    'Settle the code shape': '定下代码形态', 'Write it test-first': '测试先行编码',
    'Clean up the diff': '清理变更差异', 'Prove it on the real app': '在真实应用上验证',
    'Vet the change and the number': '审查变更与数据', 'Attack the diff': '攻击这份差异',
    'Get the PR merged': '让 PR 合入', 'Router': '路由器', 'Setup and help': '安装与求助',
    'Catch up and plain talk': '进度同步与大白话', 'Writing': '写作',
    'Improve pstack over time': '持续改进 pstack', 'Extras (Cursor only)': '附加功能（仅 Cursor）',
    'Principles: Keep it small': '原则：保持精简', 'Principles: Design the shape': '原则：设计形态',
    'Principles: Code structure & safety': '原则：代码结构与安全', 'Principles: Prove it': '原则：证明有效',
    'Principles: Work well with agents': '原则：与 agent 高效协作'}.items()}
ANY_NAME = {'Router': '路由器', 'Setup and help': '安装与求助', 'Catch up and plain talk': '进度同步与大白话',
            'Writing': '写作', 'Improve pstack over time': '持续改进 pstack',
            'Extras (Cursor only)': '附加功能（仅 Cursor）', 'Principles: Keep it small': '原则：保持精简',
            'Principles: Design the shape': '原则：设计形态', 'Principles: Code structure & safety': '原则：代码结构与安全',
            'Principles: Prove it': '原则：证明有效', 'Principles: Work well with agents': '原则：与 agent 高效协作'}
for cid, c in pack_obj['cats'].items():
    if c['name'] in CAT_NAME:
        c['name'] = CAT_NAME[c['name']]
for aid, a in pack_obj['any'].items():
    if a['name'] in ANY_NAME:
        a['name'] = ANY_NAME[a['name']]
# skills overlay
for sid, s in pack_obj['skills'].items():
    z = ov[sid]
    if z.get('trigger') is not None: s['trigger'] = z['trigger']
    if z.get('when') is not None: s['when'] = z['when']
    if z.get('whatItIs') is not None: s['whatItIs'] = z['whatItIs']
    if z.get('howItWorks') is not None: s['howItWorks'] = z['howItWorks']
    if z.get('example') is not None:
        e = s.get('example') or {}
        ze = z['example']
        s['example'] = {
            'situation': ze['situation'], 'youType': ze['youType'],
            'whatHappens': ze['whatHappens'], 'youGet': ze['youGet'],
        }
        # 保留原 example 中的额外字段
        for k in e:
            if k not in s['example']: s['example'][k] = e[k]
    if z.get('bts') is not None: s['behindTheScenes'] = z['bts']
    if z.get('next') is not None: s['next'] = z['next']
    if z.get('sources') is not None:
        s['sources'] = [{'label': lbl, 'url': o['url']} for lbl, o in zip(z['sources'], s['sources'])]
# youType 补充翻译（/命令 保留，命令后的自然语言译中文；纯命令保留原文）
yt_zh = json.load(open(f'{BASE}/zh/youType-zh.json', encoding='utf-8'))
for sid, v in yt_zh.items():
    ex = pack_obj['skills'][sid].get('example')
    assert ex is not None, sid
    old0 = ex['youType'].split()[0]
    new0 = v.split()[0]
    # 纯 /命令 前缀必须一致；非命令开头的整句直接替换
    assert (old0.startswith('/') and old0 == new0) or not old0.startswith('/'), (sid, ex['youType'], v)
    ex['youType'] = v
html = html[:p] + jdump(pack_obj) + html[p + pack_end:]
print(f'[2/5] PACK replaced: {len(pack_obj["skills"])} skills, '
      f'{len(pack_obj["cats"])} cats, {len(pack_obj["stages"])} stages')

# ---------- 3. inline.js UI 常量 ----------
JS_REPL = [
    # 对话框通用
    ("btn.setAttribute('aria-label','Close')", "btn.setAttribute('aria-label','关闭')"),
    ("'Show all '+n", "'显示全部 '+n"),
    ("'Show all '+tg.dataset.n", "'显示全部 '+tg.dataset.n"),
    ("'Show fewer'", "'收起'"),
    ("'Collapse all'", "'全部收起'"),
    ("'Expand all'", "'全部展开'"),
    # 注：' Example' 无独立出现，由 label:'Example' 与 note||'Example' 两条长模式覆盖
    ("note||'Example'", "note||'示例'"),
    ("note:'Example'", "note:'示例'"),
    ("v.length+(v.length===1?' step':' steps')", "v.length+' 步'"),
    ("v.length+(v.length===1?' item':' items')", "v.length+' 项'"),
    ("v.length+' situations'", "v.length+' 种情况'"),
    ("return 'calls '+n", "return '调用 '+n"),
    ("' (+'+(v.length-1)+' more)'", "'（另有 '+(v.length-1)+' 条）'"),
    # skillModel 标签
    ("label:'When to use it'", "label:'何时使用'"),
    ("label:'What it is'", "label:'这是什么'"),
    ("label:'How it works'", "label:'工作原理'"),
    ("label:'Example'", "label:'示例'"),
    ("label:'Behind the scenes'", "label:'幕后机制'"),
    ("label:'Calls these'", "label:'调用这些'"),
    ("label:'Next'", "label:'接下来'"),
    ("label:'Sources'", "label:'来源'"),
    ("['Situation',e.situation]", "['情境',e.situation]"),
    ("['You type',e.youType,'code']", "['你输入',e.youType,'code']"),
    # peek() 预览的标签匹配锚点须与已译数据一致
    ("x[0]==='You type'||x[0]==='You say'", "x[0]==='你输入'||x[0]==='你说'"),
    ("['What happens',e.whatHappens]", "['会发生什么',e.whatHappens]"),
    ("['You get',e.youGet]", "['你会得到',e.youGet]"),
    # stageModel
    ("'What this '+L.stage.toLowerCase()+' is for'", "'这个'+L.stage+'的用途'"),
    ("'No '+L.items+' for this '+L.stage.toLowerCase()+' in this pack yet.'", "'这个包的这个'+L.stage+'暂时还没有'+L.items+'。'"),
    ("'When X → this '+L.stage.toLowerCase()", "'什么情况 → 进入这个'+L.stage"),
    ("'What this pack leaves out'", "'这个包没覆盖的'"),
    ("'Categories here'", "'这里的分类'"),
    ("cs.length+(cs.length===1?' category':' categories')", "cs.length+' 个分类'"),
    ("L.stage.toUpperCase()+' '+(PACK.order.indexOf(sid)+1)", "'阶段 '+(PACK.order.indexOf(sid)+1)"),
    # catModel
    ("label:'The principle'", "label:'核心原则'"),
    ("label:'When X → pick Y'", "label:'什么情况 → 选哪个'"),
    ("label:'These run side by side'", "label:'这些并行运行'"),
    ("label:'The chain, in order'", "label:'链式顺序'"),
    ("c.parallel?'Why side by side':'Why this order'", "c.parallel?'为什么并行':'为什么是这个顺序'"),
    ("'CATEGORY'", "'分类'"),
    ("c.chain.length+' '+(c.chain.length===1?L.item:L.items)", "c.chain.length+' 个'+L.items"),
    # anyModel
    ("label:'What it is for'", "label:'用途'"),
    ("label:'In this group'", "label:'这一组里'"),
    ("g.items.length+' items'", "g.items.length+' 项'"),
    # filter pill
    ("pill.appendChild(document.createTextNode('Showing '+lbl+' skills · '+Object.keys(ids).length+' greyed out · '))",
     "pill.appendChild(document.createTextNode('显示 '+lbl+' skills · '+Object.keys(ids).length+' 个已置灰 · '))"),
    ("a.textContent='Show all'", "a.textContent='显示全部'"),
    # compare
    ("label:'Compare with similar skills'", "label:'与同类 skill 对比'"),
    ("gs.length+' comparisons'", "gs.length+' 组对比'"),
    ("'vs '+gs[0]", "'vs '+gs[0]"),
    ("el('span','cmplab','Which one\\'s best?')", "el('span','cmplab','哪个最合适？')"),
    ("el('th','cmpc','')", "el('th','cmpc','')"),
    ("({'Use when':'When','Strictness':'Strict','You get':'Output','Unique':'Edge'})[r.aspect]||r.aspect",
     "({'Use when':'何时使用','Strictness':'严格度','You get':'产出','Unique':'独到之处'})[r.aspect]||r.aspect"),
    ("dt.title='Strictness '+m.strict+' of 3'", "dt.title='严格度 '+m.strict+' / 3'"),
    ("el('button','cmpmore','Show '+extra.length+' more rows')", "el('button','cmpmore','展开其余 '+extra.length+' 行')"),
    ("o?'Show fewer rows':'Show '+extra.length+' more rows'", "o?'收起这些行':'展开其余 '+extra.length+' 行'"),
    ("el('p','cmphint','Tap or hover a cell with ⓘ for the detail. Dotted words have a definition.')",
     "el('p','cmphint','点按或悬停带 ⓘ 的单元格查看详情。虚线词有释义。')"),
    ("label:'Overall'", "label:'综合'"),
    ("el('span','bestb','🏆 Best')", "el('span','bestb','🏆 最优')"),
    ("o.label==='Overall'?'':' ('+o.label+')'", "o.label==='综合'?'':'（'+o.label+'）'"),
    ("sp.appendChild(document.createTextNode('Sources: '))", "sp.appendChild(document.createTextNode('来源：'))"),
    ("el('small',null,PK[m.pack].name+(cur?' (this)':''))", "el('small',null,PK[m.pack].name+(cur?'（本包）':''))"),
    # fullscreen / canvas
    ("fst.textContent=on?'Exit':'Full screen'", "fst.textContent=on?'退出全屏':'全屏'"),
    ("fsb.setAttribute('aria-label',on?'Exit full screen':'Full screen')", "fsb.setAttribute('aria-label',on?'退出全屏':'全屏')"),
    # 注：bcol.textContent 长模式已被上面 'Expand all'/'Collapse all' 短串先行覆盖，结果正确
    ("bcol.setAttribute('aria-label',a?'Expand all groups':'Collapse all groups')", "bcol.setAttribute('aria-label',a?'展开全部分组':'收起全部分组')"),
    ("(g.isCol?'Expand ':'Collapse ')+g.id", "(g.isCol?'展开 ':'收起 ')+g.id"),
    ("cn+(cn===1?' item':' items')", "cn+' 项'"),
    # 徽标 title 位于 b.innerHTML='…<circle…' 单引号串内，</title> 后无闭合引号，故按无引号子串匹配
    ("<title>Has a comparison with similar skills</title>", "<title>有同类 skill 对比</title>"),
    # badge title
]
count = 0
for old, new in JS_REPL:
    n = html.count(old)
    if n == 0:
        print(f'  !! JS string not found: {old[:60]!r}')
        continue
    html = html.replace(old, new)
    count += n
print(f'[3/5] JS UI constants replaced: {count} occurrences')

# ---------- 4. HTML chrome ----------
CHROME = [
    ('<title>pstack map</title>', '<title>pstack 地图</title>'),
    ('<h1>pstack map</h1>', '<h1>pstack 地图</h1>'),
    ('<span class="vpill">Cursor plugin 0.15.17 / pstack-claude port 0.9.82</span>',
     '<span class="vpill">Cursor 插件 0.15.17 / pstack-claude 移植版 0.9.82</span>'),
    ('<p class="sm-sub">if you want to go fast, go deep first. pstack helps you write less, but higher quality code. rigorous agent workflows you can parallelize with confidence.</p>',
     f'<p class="sm-sub">{sz["meta"]["tagline"]}</p>'),
    ('placeholder="Search" aria-label="Search"', 'placeholder="搜索" aria-label="搜索"'),
    ('aria-label="Show skills for"', 'aria-label="按平台筛选 skill"'),
    ('aria-label="All" title="All"', 'aria-label="全部" title="全部"'),
    ('<h2>Best-practice order</h2>', '<h2>最佳实践顺序</h2>'),
    ('aria-label="pstack map diagram"', 'aria-label="pstack 地图"'),
    # canvas toolbar
    ('aria-label="Zoom out"', 'aria-label="缩小"'),
    ('aria-label="Zoom in"', 'aria-label="放大"'),
    ('id="cv-fit">Fit</button>', 'id="cv-fit">适配</button>'),
    ('id="cv-reset">Reset layout</button>', 'id="cv-reset">重置布局</button>'),
    ('id="cv-col" aria-label="Collapse all groups">Collapse all</button>', 'id="cv-col" aria-label="收起全部分组">全部收起</button>'),
    ('title="Pan, zoom and rearrange the map">Canvas</button>', 'title="平移、缩放并重排地图">画布</button>'),
    ('id="fsb" aria-label="Full screen">', 'id="fsb" aria-label="全屏">'),
    ('id="fst">Full screen</span>', 'id="fst">全屏</span>'),
    ('<dialog id="pop" aria-label="Details"></dialog>', '<dialog id="pop" aria-label="详情"></dialog>'),
    # 顶部导航与主题按钮（round4 终检补充）
    ('aria-label="Toggle light or dark theme"', 'aria-label="切换明暗主题"'),
    ('<span class="nl">Theme</span>', '<span class="nl">主题</span>'),
    ('<span class="nl">Skill map</span>', '<span class="nl">Skill 地图</span>'),
    ('<span class="nl">Security audit<span class="hide-s"> map</span></span>',
     '<span class="nl">安全审计<span class="hide-s"> 地图</span></span>'),
    ('<span class="hide-s"> map</span>', '<span class="hide-s"> 地图</span>'),
]
count = 0
for old, new in CHROME:
    n = html.count(old)
    if n == 0:
        print(f'  !! chrome not found: {old[:60]!r}')
        continue
    html = html.replace(old, new)
    count += n
# sm-order 6 步
ORDER = [
    ('<b>Plan</b><small>pstack has no planning skill, on purpose (&quot;the',
     '<b>计划</b><small>pstack 刻意没有规划类 skill（&quot;最好的规格'),
    ('<b>Design</b><small>Settle the shape of the code before writing it</small>',
     '<b>设计</b><small>动笔之前先定下代码的形态</small>'),
    ('<b>Build</b><small>Make the smallest change the evidence justifie',
     '<b>构建</b><small>证据支持多小的改动，就做多小的改动'),
    ('<b>Test</b><small>&quot;It compiles&quot; is not evidence. Prove it on the',
     '<b>测试</b><small>&quot;能编译&quot;不算证据。要在真实'),
    ('<b>Deploy</b><small>pstack&#x27;s release step stops at the merge: open',
     '<b>部署</b><small>pstack 的发布步骤止步于合并：开放'),
    ('<b>Maintain</b><small>Not covered. pstack has no skills for watching</small>',
     '<b>维护</b><small>未覆盖。pstack 没有监控类 skill</small>'),
]
for old, new in ORDER:
    n = html.count(old)
    if n == 0:
        print(f'  !! order not found: {old[:60]!r}')
        continue
    html = html.replace(old, new)
    count += n
# footer
FOOT = [
    ('<footer class="sm-foot">Sources: ', '<footer class="sm-foot">来源：'),
    ('>pstack (Cursor plugin, official)</a>', '>pstack（Cursor 官方插件）</a>'),
    ('>pstack guide (10 chapters)</a>', '>pstack 指南（10 章）</a>'),
    ('>poteto-mode router and playbooks</a>', '>poteto-mode 路由器与 playbooks</a>'),
    ('>pstack-claude (unofficial Claude Code port)</a>', '>pstack-claude（非官方 Claude Code 移植版）</a>'),
    ('>pstack-claude reference</a>', '>pstack-claude 参考文档</a>'),
    ('>Flavio Copes, pstack</a>', '>Flavio Copes, pstack</a>'),
    ('>poteto on X: The Complete Guide to pstack Pt. 1</a>', '>poteto on X：pstack 完全指南 第 1 部分</a>'),
]
for old, new in FOOT:
    n = html.count(old)
    if n == 0:
        print(f'  !! footer not found: {old[:60]!r}')
        continue
    html = html.replace(old, new)
    count += n
print(f'[4/5] HTML chrome replaced: {count} occurrences')

# ---------- 5. SVG ----------
svg_start = html.find('<svg class="map"')
svg_end = html.find('</svg>', svg_start) + len('</svg>')
svg = html[svg_start:svg_end]
orig_svg = svg
n_svg = 0

def sub(pat, repl, s=svg, flags=0):
    global n_svg
    s2, n = re.subn(pat, repl, s, flags=flags)
    n_svg += n
    return s2

# stt: START → 起点
svg = svg.replace('>START</text>', '>' + i18n['START'] + '</text>')
# stc: Stage N → 阶段 N
svg = re.sub(r'<text class="stc"([^>]*)>Stage (\d)</text>',
             lambda m: f'<text class="stc"{m.group(1)}>阶段 {m.group(2)}</text>', svg)
# stn: Plan/Design/.../Anytime
STN = {'Plan': '计划', 'Design': '设计', 'Build': '构建', 'Test': '测试', 'Deploy': '部署',
       'Maintain': '维护', 'Anytime': '随时可用'}
def stn_repl(m):
    return f'<text class="stn"{m.group(1)}>{STN.get(m.group(2), m.group(2))}</text>'
svg = re.sub(r'<text class="stn"([^>]*)>([^<]+)</text>', stn_repl, svg)
# cht: cat/group 标题
CHT = {"Learn the code first": "先读懂代码", "Plan a big or unattended job": "规划大型或无人值守任务",
       "Settle the code shape": "定下代码形态", "Write it test-first": "测试先行编码",
       "Clean up the diff": "清理变更差异", "Prove it on the real app": "在真实应用上验证",
       "Vet the change and the number": "审查变更与数据", "Attack the diff": "攻击这份差异",
       "Get the PR merged": "让 PR 合入", "Router": "路由器", "Setup and help": "安装与求助",
       "Catch up and plain talk": "进度同步与大白话", "Writing": "写作",
       "Improve pstack over time": "持续改进 pstack", "Extras (Cursor only)": "附加功能（仅 Cursor）",
       "Principles: Keep it small": "原则：保持精简", "Principles: Design the shape": "原则：设计形态",
       "Principles: Code structure &amp; safety": "原则：代码结构与安全", "Principles: Prove it": "原则：证明有效",
       "Principles: Work well with agents": "原则：与 agent 高效协作"}
def cht_repl(m):
    t = m.group(2)
    return f'<text class="cht{m.group(1)}"{m.group(3)}>{CHT.get(t, t)}</text>'
svg = re.sub(r'<text class="cht([^" ]*)"([^>]*)>([^<]+)</text>',
             lambda m: f'<text class="cht{m.group(1)}"{m.group(2)}>{CHT.get(m.group(3), m.group(3))}</text>', svg)
# nn: 技能名保留英文不动
# nt: 节点副标题——按 data-id 节点块替换
def replace_node_nts(svg):
    out = []
    pos = 0
    pat = re.compile(r'<g class="nd ([^"]+)" data-id="([^"]+)"([^>]*)>(.*?)</g>', re.S)
    for m in pat.finditer(svg):
        nid = m.group(2)
        zh_lines = nt_zh.get(nid)
        inner = m.group(4)
        if zh_lines:
            lines = list(re.finditer(r'<text class="nt"[^>]*>([^<]*)</text>', inner))
            assert len(lines) == len(zh_lines), (nid, len(lines), len(zh_lines))
            new_inner = inner
            for lm, zl in zip(lines, zh_lines):
                old_t = lm.group(0)
                # 保持原 text 的属性
                head = old_t[:old_t.index('>') + 1]
                new_t = head + zl + '</text>'
                new_inner = new_inner.replace(old_t, new_t, 1)
            out.append((m.start(), m.end(), m.group(0).replace(inner, new_inner)))
    # 从后往前替换
    for s, e, new in reversed(out):
        svg_local = svg[:s] + new + svg[e:]
    return svg_local
# 简化实现：直接用回调
def node_repl(m):
    nid = m.group(2)
    zh_lines = nt_zh.get(nid)
    inner = m.group(4)
    if not zh_lines:
        return m.group(0)
    lines = list(re.finditer(r'<text class="nt"[^>]*>([^<]*)</text>', inner))
    if len(lines) != len(zh_lines):
        print(f'  !! nt line mismatch {nid}: {len(lines)} vs {len(zh_lines)}')
        return m.group(0)
    new_inner = inner
    for lm, zl in zip(lines, zh_lines):
        old_t = lm.group(0)
        head = old_t[:old_t.index('>') + 1]
        new_t = head + zl + '</text>'
        new_inner = new_inner.replace(old_t, new_t, 1)
    return m.group(0).replace(inner, new_inner, 1)
svg = re.sub(r'<g class="nd ([^"]+)" data-id="([^"]+)"([^>]*)>(.*?)</g>', node_repl, svg, flags=re.S)
# emp: No skills for this stage / in pstack map
svg = svg.replace('>No skills for this stage</text>', '>此阶段暂无 skill</text>')
svg = svg.replace('>in pstack map</text>', '>pstack 地图</text>')
# gap: 预折行替换
gap_map = {
    'Not covered: No requirements-gathering, interview or': i18n['gap'][0],
    'intent-file skill. The closest pieces are': i18n['gap'][1],
    'the read-only Investigation playbook, the': i18n['gap'][2],
    'restate-first prompt and the Multi-phase': i18n['gap'][3],
    'Not covered: No deploy, rollout, rollback or post-release': i18n['gapDeploy'][0],
    'monitoring skills. Babysit and Shipping end': i18n['gapDeploy'][1],
    'at the merge.': i18n['gapDeploy'][2],
}
for old, new in gap_map.items():
    if f'>{old}</text>' in svg:
        svg = svg.replace(f'>{old}</text>', f'>{new}</text>')
    else:
        print(f'  !! gap line not found: {old[:50]!r}')
# aria-label: stage/cat/any 头部
def aria_repl(m):
    gid, label = m.group(1), m.group(2)
    new = label
    if gid.startswith('stage:'):
        base = gid.split(':')[1]
        zh = STN.get(base.capitalize(), base)
        if base == 'anytime': zh = '随时可用'
        new = {'Plan': '计划', 'Design': '设计', 'Build': '构建', 'Test': '测试',
               'Deploy': '部署', 'Maintain': '维护'}.get(base.capitalize(), zh) + '（一个阶段，不是 skill）'
        if base == 'anytime':
            new = '随时可用（一个区带，不是 skill）'
    elif gid.startswith('cat:'):
        # 取该元素 title/cht 名
        pass
    elif gid.startswith('any:'):
        pass
    return f'aria-label="{new}"'
# 用统一回调处理全部 aria-label（含 nd 节点）
ARIA_NODE = {}  # 由 nt_zh 与 i18n triggers 生成
for nid, lines in nt_zh.items():
    full = ''.join(lines)
    ARIA_NODE[nid] = f'{nid}: {full}'
def aria_all(m):
    label = m.group(1)
    # node: "<id>: <trigger>"
    nm = re.match(r'^([a-z0-9-]+): (.+)$', label)
    if nm and nm.group(1) in ARIA_NODE:
        return f'aria-label="{ARIA_NODE[nm.group(1)]}"'
    # stage/cat/any 头部
    for en, zh in [('Plan (a stage, not a skill)', '计划（一个阶段，不是 skill）'),
                   ('Design (a stage, not a skill)', '设计（一个阶段，不是 skill）'),
                   ('Build (a stage, not a skill)', '构建（一个阶段，不是 skill）'),
                   ('Test (a stage, not a skill)', '测试（一个阶段，不是 skill）'),
                   ('Deploy (a stage, not a skill)', '部署（一个阶段，不是 skill）'),
                   ('Maintain (a stage, not a skill)', '维护（一个阶段，不是 skill）'),
                   ('Anytime (a band, not a skill)', '随时可用（一个区带，不是 skill）'),
                   ('Learn the code first (a category)', '先读懂代码（一个分类）'),
                   ('Plan a big or unattended job (a category)', '规划大型或无人值守任务（一个分类）'),
                   ('Settle the code shape (a category)', '定下代码形态（一个分类）'),
                   ('Write it test-first (a category)', '测试先行编码（一个分类）'),
                   ('Clean up the diff (a category)', '清理变更差异（一个分类）'),
                   ('Prove it on the real app (a category)', '在真实应用上验证（一个分类）'),
                   ('Vet the change and the number (a category)', '审查变更与数据（一个分类）'),
                   ('Attack the diff (a category)', '攻击这份差异（一个分类）'),
                   ('Get the PR merged (a category)', '让 PR 合入（一个分类）'),
                   ('Router (a group)', '路由器（一个分组）'),
                   ('Setup and help (a group)', '安装与求助（一个分组）'),
                   ('Catch up and plain talk (a group)', '进度同步与大白话（一个分组）'),
                   ('Writing (a group)', '写作（一个分组）'),
                   ('Improve pstack over time (a group)', '持续改进 pstack（一个分组）'),
                   ('Extras (Cursor only) (a group)', '附加功能（仅 Cursor）（一个分组）'),
                   ('Principles: Keep it small (a group)', '原则：保持精简（一个分组）'),
                   ('Principles: Design the shape (a group)', '原则：设计形态（一个分组）'),
                   ('Principles: Code structure &amp; safety (a group)', '原则：代码结构与安全（一个分组）'),
                   ('Principles: Prove it (a group)', '原则：证明有效（一个分组）'),
                   ('Principles: Work well with agents (a group)', '原则：与 agent 高效协作（一个分组）')]:
        if label == en:
            return f'aria-label="{zh}"'
    return m.group(0)
svg = re.sub(r'aria-label="([^"]+)"', aria_all, svg)
# title 元素: Category: X. Tap for details. / Group: X
def title_repl(m):
    t = m.group(1)
    cm = re.match(r'^Category: (.+)\. Tap for details\.$', t)
    if cm:
        return f'<title>分类：{CHT.get(cm.group(1), cm.group(1))}。点按查看详情。</title>'
    gm = re.match(r'^Group: (.+)$', t)
    if gm:
        return f'<title>分组：{CHT.get(gm.group(1), gm.group(1))}</title>'
    return m.group(0)
svg = re.sub(r'<title>([^<]+)</title>', title_repl, svg)

html = html[:svg_start] + svg + html[svg_end:]
print(f'[5/5] SVG replaced: stt/stc/stn/cht/nt/emp/gap/aria/title done')

open(OUT, 'w', encoding='utf-8').write(html)
print(f'\nDone. Output: {OUT} ({len(html)} chars, original {orig_len})')

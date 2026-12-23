#!/usr/bin/env python3
"""装配中文版 mattpocock skills map 单文件 HTML（蓝本: build-zh.py）。

输入: mattpocock/mattpocock-map.html (英文原版单文件) + mattpocock/zh/ 目录 overlay
输出: mattpocock/mattpocock-map-zh.html (中文版单文件)

替换点:
1. window.SMCOMPARE= JSON  (compare 数据: topic/rows.values/rows.details/pick/best/sources/glossary)
2. var PACK= JSON          (pack 数据: meta/L/SN/stages/cats/any/skills overlays + youType)
3. inline.js 内 UI 常量    (Show all/Collapse all/When to use it/... 及 aspect 归一化映射)
4. HTML chrome             (title/h1/vpill/tagline/搜索/工具栏/Best-practice order/footer)
5. SVG 文本                (stt/stc/stn/cht/nt/gap + aria-label + title)
"""
import json, re

BASE = '/Users/viki/WorkBuddy/2026-12-22-17-14-31/pstack-clone/rea-analysis'
SRC = BASE + '/mattpocock/mattpocock-map.html'
OUT = BASE + '/mattpocock/mattpocock-map-zh.html'

html = open(SRC, encoding='utf-8').read()
orig_len = len(html)

# ---------- 载入 overlay ----------
ov = {}
for f in ['skills-zh-1.json', 'skills-zh-2.json', 'skills-zh-3.json']:
    ov.update(json.load(open(f'{BASE}/mattpocock/zh/{f}', encoding='utf-8')))
sz = json.load(open(f'{BASE}/mattpocock/zh/struct-zh.json', encoding='utf-8'))
cmp_zh = {}
for f in ['cmp-zh-a.json', 'cmp-zh-b.json', 'cmp-zh-c.json']:
    cmp_zh.update(json.load(open(f'{BASE}/mattpocock/zh/{f}', encoding='utf-8')))
gloss_zh = json.load(open(f'{BASE}/mattpocock/zh/gloss-zh.json', encoding='utf-8'))
nt_zh = json.load(open(f'{BASE}/mattpocock/zh/nt-zh.json', encoding='utf-8'))

ASPECT_ZH = {
    'When': '何时使用', 'Strict': '严格度', 'Steps': '步骤', 'Asks you?': '是否询问你',
    'Output': '产出', 'Calls': '调用', 'Best size': '适用规模', 'Edge': '独到之处',
    'Speed': '速度', 'Reviewers': '审查者', 'Cost': '成本', 'Touches': '改动范围'
}

def jdump(obj):
    """与原文件一致的 JSON 序列化"""
    return json.dumps(obj, ensure_ascii=False)

# ---------- 1. SMCOMPARE ----------
dec = json.JSONDecoder()
m = re.search(r'window\.SMCOMPARE=', html)
p = m.end()
cmp_obj, cmp_end = dec.raw_decode(html[p:])
assert cmp_obj['pack'] == 'mattpocock'
new_groups = {}
for sid, gl in cmp_obj['groups'].items():
    g = gl[0]
    z = cmp_zh[sid]
    ng = dict(g)
    ng['topic'] = z['topic']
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
assert pack_obj['meta']['id'] == 'mattpocock'
# meta
pack_obj['meta']['tagline'] = sz['meta']['tagline']
pack_obj['meta']['authors'] = sz['meta']['authors']
pack_obj['meta']['countNote'] = sz['meta']['countNote']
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
# cats
CAT_NAME = {
    'Get answers you lack': '补齐你缺的答案',
    'Sharpen the idea into tickets': '把想法磨成工单',
    'Chart a huge foggy job': '为大雾般的大活画航线',
    'Try it with throwaway code': '用一次性代码试想法',
    'Pick the words and the shape': '定词汇与形态',
    'Build one piece': '构建单个部件',
    'Build the whole spec': '构建整份规格',
    'Fix a hard bug': '修一个难缠的 bug',
    'Check the change': '检查这次变更',
    'Open the pull request': '发起 pull request',
    'Do the human-only steps': '做只有人能做的步骤',
    'Sort new issues': '整理新 issue',
    'Look back and tidy up': '回望与收拾',
}
for cid, c in pack_obj['cats'].items():
    z = sz['cats'][cid]
    c['name'] = CAT_NAME[c['name']]
    c['blurb'] = z['blurb']
    c['principle'] = z['principle']
    c['when'] = z['when']
    c['chainWhy'] = z['chainWhy']
    if c.get('sources'):
        c['sources'] = [{'label': s, 'url': o['url']} for s, o in zip(z['sources'], c['sources'])]
# any
ANY_NAME = {
    'Router': '路由器',
    'Set up once': '一次装好',
    'Interview and re-explain': '盘问与复述',
    'Learn and write': '学习与写作',
}
for aid, a in pack_obj['any'].items():
    z = sz['any'][aid]
    a['name'] = ANY_NAME[a['name']]
    a['blurb'] = z['blurb']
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
        for k in e:
            if k not in s['example']: s['example'][k] = e[k]
    if z.get('bts') is not None: s['behindTheScenes'] = z['bts']
    if z.get('next') is not None: s['next'] = z['next']
    if z.get('sources') is not None:
        s['sources'] = [{'label': lbl, 'url': o['url']} for lbl, o in zip(z['sources'], s['sources'])]
# youType 补充翻译（/命令 保留，命令后的自然语言译中文；纯命令保留原文）
yt_zh = json.load(open(f'{BASE}/mattpocock/zh/youType-zh.json', encoding='utf-8'))
for sid, v in yt_zh.items():
    ex = pack_obj['skills'][sid].get('example')
    assert ex is not None, sid
    old0 = ex['youType'].split()[0]
    new0 = v.split()[0]
    assert (old0.startswith('/') and old0 == new0) or not old0.startswith('/'), (sid, ex['youType'], v)
    ex['youType'] = v
html = html[:p] + jdump(pack_obj) + html[p + pack_end:]
print(f'[2/5] PACK replaced: {len(pack_obj["skills"])} skills, '
      f'{len(pack_obj["cats"])} cats, {len(pack_obj["stages"])} stages')

# ---------- 3. inline.js UI 常量（与 build-zh.py 相同组件） ----------
JS_REPL = [
    ("btn.setAttribute('aria-label','Close')", "btn.setAttribute('aria-label','关闭')"),
    ("'Show all '+n", "'显示全部 '+n"),
    ("'Show all '+tg.dataset.n", "'显示全部 '+tg.dataset.n"),
    ("'Show fewer'", "'收起'"),
    ("'Collapse all'", "'全部收起'"),
    ("'Expand all'", "'全部展开'"),
    ("note||'Example'", "note||'示例'"),
    ("note:'Example'", "note:'示例'"),
    ("v.length+(v.length===1?' step':' steps')", "v.length+' 步'"),
    ("v.length+(v.length===1?' item':' items')", "v.length+' 项'"),
    ("v.length+' situations'", "v.length+' 种情况'"),
    ("return 'calls '+n", "return '调用 '+n"),
    ("' (+'+(v.length-1)+' more)'", "'（另有 '+(v.length-1)+' 条）'"),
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
    ("x[0]==='You type'||x[0]==='You say'", "x[0]==='你输入'||x[0]==='你说'"),
    ("['What happens',e.whatHappens]", "['会发生什么',e.whatHappens]"),
    ("['You get',e.youGet]", "['你会得到',e.youGet]"),
    ("'What this '+L.stage.toLowerCase()+' is for'", "'这个'+L.stage+'的用途'"),
    ("'No '+L.items+' for this '+L.stage.toLowerCase()+' in this pack yet.'", "'这个包的这个'+L.stage+'暂时还没有'+L.items+'。'"),
    ("'When X → this '+L.stage.toLowerCase()", "'什么情况 → 进入这个'+L.stage"),
    ("'What this pack leaves out'", "'这个包没覆盖的'"),
    ("'Categories here'", "'这里的分类'"),
    ("cs.length+(cs.length===1?' category':' categories')", "cs.length+' 个分类'"),
    ("L.stage.toUpperCase()+' '+(PACK.order.indexOf(sid)+1)", "'阶段 '+(PACK.order.indexOf(sid)+1)"),
    ("label:'The principle'", "label:'核心原则'"),
    ("label:'When X → pick Y'", "label:'什么情况 → 选哪个'"),
    ("label:'These run side by side'", "label:'这些并行运行'"),
    ("label:'The chain, in order'", "label:'链式顺序'"),
    ("c.parallel?'Why side by side':'Why this order'", "c.parallel?'为什么并行':'为什么是这个顺序'"),
    ("'CATEGORY'", "'分类'"),
    ("c.chain.length+' '+(c.chain.length===1?L.item:L.items)", "c.chain.length+' 个'+L.items"),
    ("label:'What it is for'", "label:'用途'"),
    ("label:'In this group'", "label:'这一组里'"),
    ("g.items.length+' items'", "g.items.length+' 项'"),
    ("pill.appendChild(document.createTextNode('Showing '+lbl+' skills · '+Object.keys(ids).length+' greyed out · '))",
     "pill.appendChild(document.createTextNode('显示 '+lbl+' skills · '+Object.keys(ids).length+' 个已置灰 · '))"),
    ("a.textContent='Show all'", "a.textContent='显示全部'"),
    ("label:'Compare with similar skills'", "label:'与同类 skill 对比'"),
    ("gs.length+' comparisons'", "gs.length+' 组对比'"),
    ("'vs '+gs[0]", "'vs '+gs[0]"),
    ("el('span','cmplab','Which one\\'s best?')", "el('span','cmplab','哪个最合适？')"),
    ("({'Use when':'When','Strictness':'Strict','You get':'Output','Unique':'Edge'})[r.aspect]||r.aspect",
     "({'Use when':'何时使用','Strictness':'严格度','You get':'产出','Unique':'Edge'})[r.aspect]||r.aspect"),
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
    ("fst.textContent=on?'Exit':'Full screen'", "fst.textContent=on?'退出全屏':'全屏'"),
    ("fsb.setAttribute('aria-label',on?'Exit full screen':'Full screen')", "fsb.setAttribute('aria-label',on?'退出全屏':'全屏')"),
    ("bcol.setAttribute('aria-label',a?'Expand all groups':'Collapse all groups')", "bcol.setAttribute('aria-label',a?'展开全部分组':'收起全部分组')"),
    ("(g.isCol?'Expand ':'Collapse ')+g.id", "(g.isCol?'展开 ':'收起 ')+g.id"),
    ("cn+(cn===1?' item':' items')", "cn+' 项'"),
    ("<title>Has a comparison with similar skills</title>", "<title>有同类 skill 对比</title>"),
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
    ('<title>Matt Pocock skills map</title>', '<title>Matt Pocock skills 地图</title>'),
    ('<h1>Matt Pocock skills map</h1>', '<h1>Matt Pocock skills 地图</h1>'),
    ('<span class="vpill">mattpocock-skills v1.3.1 (plugin.json), commit 49dd158</span>',
     '<span class="vpill">mattpocock-skills v1.3.1 (plugin.json)，commit 49dd158</span>'),
    ('placeholder="Search" aria-label="Search"', 'placeholder="搜索" aria-label="搜索"'),
    ('aria-label="Show skills for"', 'aria-label="按平台筛选 skill"'),
    ('aria-label="All" title="All"', 'aria-label="全部" title="全部"'),
    ('<h2>Best-practice order</h2>', '<h2>最佳实践顺序</h2>'),
    ('aria-label="Matt Pocock skills map diagram"', 'aria-label="Matt Pocock skills 地图"'),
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
    # 顶部导航与主题按钮
    ('aria-label="Toggle light or dark theme"', 'aria-label="切换明暗主题"'),
    ('<span class="nl">Theme</span>', '<span class="nl">主题</span>'),
    ('<span class="nl">Skill map</span>', '<span class="nl">Skill 地图</span>'),
    ('<span class="nl">GitHub</span>', '<span class="nl">GitHub</span>'),
]
count = 0
for old, new in CHROME:
    n = html.count(old)
    if n == 0:
        print(f'  !! chrome not found: {old[:60]!r}')
        continue
    html = html.replace(old, new)
    count += n
# sm-order 6 步（源 HTML small 文本本身即被截断，按实测截断形式匹配）
ORDER = [
    ('<b>Plan</b><small>Matt&#x27;s pack is built for this stage. The rule:</small>',
     '<b>计划</b><small>Matt 的包就是为这个阶段设计的。规则：</small>'),
    ('<b>Design</b><small>Settle the shape before building: answer quest</small>',
     '<b>设计</b><small>动工之前先定形态：先答问题</small>'),
    ('<b>Build</b><small>Build in small test-first steps. Tests come fi</small>',
     '<b>构建</b><small>小步构建，测试先行。</small>'),
    ('<b>Test</b><small>Testing itself happens inside Build (/tdd). Th</small>',
     '<b>测试</b><small>测试本身发生在构建（/tdd）里。</small>'),
    ('<b>Deploy</b><small>Get the change out: a clear pull request, and </small>',
     '<b>部署</b><small>把变更发出去：一份清楚的 pull request</small>'),
    ('<b>Maintain</b><small>Keep it healthy: sort new issues, learn from s</small>',
     '<b>维护</b><small>让它保持健康：整理新 issue，持续复盘</small>'),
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
    ('>mattpocock/skills (GitHub)</a>', '>mattpocock/skills（GitHub）</a>'),
    ('>README (overview and reference)</a>', '>README（总览与参考）</a>'),
    ('>ask-matt SKILL.md (router and flows)</a>', '>ask-matt SKILL.md（路由器与主流程）</a>'),
    ('>plugin.json manifest (27 skills)</a>', '>plugin.json 清单（27 个 skills）</a>'),
    ('>Docs pages</a>', '>Docs 文档页</a>'),
    ('>Gary Chen: 1.3 update breakdown (YouTube, zh-TW)</a>', '>Gary Chen：1.3 更新解读（YouTube，繁体中文）</a>'),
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
n_svg = 0

# stt: START → 起点
svg = svg.replace('>START</text>', '>起点</text>')
n_svg += svg.count('>起点</text>')
# stc: Stage N → 阶段 N
svg, n_stc = re.subn(r'<text class="stc"([^>]*)>Stage (\d)</text>',
                     lambda m: f'<text class="stc"{m.group(1)}>阶段 {m.group(2)}</text>', svg)
n_svg += n_stc
# stn: Plan/Design/Build/Test/Deploy/Maintain/Anytime
STN = {'Plan': '计划', 'Design': '设计', 'Build': '构建', 'Test': '测试', 'Deploy': '部署',
       'Maintain': '维护', 'Anytime': '随时可用'}
def stn_repl(m):
    return f'<text class="stn"{m.group(1)}>{STN.get(m.group(2), m.group(2))}</text>'
svg, n_stn = re.subn(r'<text class="stn"([^>]*)>([^<]+)</text>', stn_repl, svg)
n_svg += n_stn
# cht: cat/group 标题
CHT = {
    'Get answers you lack': '补齐你缺的答案',
    'Sharpen the idea into tickets': '把想法磨成工单',
    'Chart a huge foggy job': '为大雾般的大活画航线',
    'Try it with throwaway code': '用一次性代码试想法',
    'Pick the words and the shape': '定词汇与形态',
    'Build one piece': '构建单个部件',
    'Build the whole spec': '构建整份规格',
    'Fix a hard bug': '修一个难缠的 bug',
    'Check the change': '检查这次变更',
    'Open the pull request': '发起 pull request',
    'Do the human-only steps': '做只有人能做的步骤',
    'Sort new issues': '整理新 issue',
    'Look back and tidy up': '回望与收拾',
    'Router': '路由器',
    'Set up once': '一次装好',
    'Interview and re-explain': '盘问与复述',
    'Learn and write': '学习与写作',
}
def cht_repl(m):
    return f'<text class="cht{m.group(1)}"{m.group(2)}>{CHT.get(m.group(3), m.group(3))}</text>'
svg, n_cht = re.subn(r'<text class="cht([^" ]*)"([^>]*)>([^<]+)</text>', cht_repl, svg)
n_svg += n_cht
# nt: 节点副标题——按 data-id 节点块替换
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
svg, n_nd = re.subn(r'<g class="nd ([^"]+)" data-id="([^"]+)"([^>]*)>(.*?)</g>', node_repl, svg, flags=re.S)
n_svg += n_nd
# gap: 预折行替换（按实测 8 行）
gap_map = {
    'Not covered: No separate QA, e2e or browser-testing': '未覆盖：没有独立的 QA、e2e 或浏览器测试',
    'skill. Tests live in /tdd (Build). The': '类 skill。测试住在 /tdd（构建阶段），',
    'review is /code-review.': '审查则靠 /code-review。',
    'Not covered: No CI/CD, release, or rollout skill. /pr and': '未覆盖：没有 CI/CD、发布或上线类 skill。/pr 和',
    '/wizard are the only shipping helpers.': '/wizard 是仅有的两个发布帮手。',
    'Not covered: No monitoring, logs, metrics or incident': '未覆盖：没有监控、日志、指标或事故响应类',
    'skill. Maintenance is about issues, agent': 'skill。维护指的是 issue、agent 环境',
    'setup and code shape.': '的搭建与代码形态。',
}
for old, new in gap_map.items():
    if f'>{old}</text>' in svg:
        svg = svg.replace(f'>{old}</text>', f'>{new}</text>')
        n_svg += 1
    else:
        print(f'  !! gap line not found: {old[:50]!r}')
# aria-label: 统一回调（含节点、stage/cat/any 头部、diagram）
ARIA_NODE = {}
for nid, lines in nt_zh.items():
    full = ''.join(lines)
    ARIA_NODE[nid] = f'{nid}: {full}'
ARIA_HEAD = {}
for en, zh in STN.items():
    if en == 'Anytime':
        ARIA_HEAD['Anytime (a band, not a skill)'] = '随时可用（一个区带，不是 skill）'
    else:
        ARIA_HEAD[f'{en} (a stage, not a skill)'] = f'{zh}（一个阶段，不是 skill）'
for en, zh in CHT.items():
    suffix = '（一个分组）' if en in ('Router', 'Set up once', 'Interview and re-explain', 'Learn and write') else '（一个分类）'
    ARIA_HEAD[f'{en} (a {"group" if suffix == "（一个分组）" else "category"})'] = f'{zh}{suffix}'
def aria_all(m):
    label = m.group(1)
    nm = re.match(r'^([a-z0-9-]+): (.+)$', label)
    if nm and nm.group(1) in ARIA_NODE:
        return f'aria-label="{ARIA_NODE[nm.group(1)]}"'
    if label == 'Matt Pocock skills map diagram':
        return 'aria-label="Matt Pocock skills 地图"'
    if label in ARIA_HEAD:
        return f'aria-label="{ARIA_HEAD[label]}"'
    return m.group(0)
svg, n_aria = re.subn(r'aria-label="([^"]+)"', aria_all, svg)
n_svg += n_aria
# title 元素: Category: X. Tap for details. / Group: X / 节点名(保留)
def title_repl(m):
    t = m.group(1)
    cm = re.match(r'^Category: (.+)\. Tap for details\.$', t)
    if cm:
        return f'<title>分类：{CHT.get(cm.group(1), cm.group(1))}。点按查看详情。</title>'
    gm = re.match(r'^Group: (.+)$', t)
    if gm:
        return f'<title>分组：{CHT.get(gm.group(1), gm.group(1))}</title>'
    return m.group(0)
svg, n_title = re.subn(r'<title>([^<]+)</title>', title_repl, svg)
n_svg += n_title

html = html[:svg_start] + svg + html[svg_end:]
print(f'[5/5] SVG replaced: stt/stc:{n_stc} stn:{n_stn} cht:{n_cht} nd:{n_nd} aria:{n_aria} title:{n_title}')

open(OUT, 'w', encoding='utf-8').write(html)
print(f'\nDone. Output: {OUT} ({len(html)} chars, original {orig_len})')

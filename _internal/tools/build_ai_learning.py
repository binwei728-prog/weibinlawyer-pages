# -*- coding: utf-8 -*-
"""
法律AI学习中心 L1 专区页面生成器（2026-12-09 返修版）
内容唯一来源：ai-learning/data/courses.json
用法：python _internal/tools/build_ai_learning.py
新增或替换教程只需改 courses.json，然后重跑本脚本。
"""
import io, json, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ZONE = os.path.join(ROOT, 'ai-learning')
DATA = os.path.join(ZONE, 'data', 'courses.json')
BASE = 'https://weibinlawyer.com'
LASTVER = '2026-12-09'
CSSVER = '20261209-l1-wb1'

with io.open(DATA, encoding='utf-8') as f:
    D = json.load(f)

META = D['meta']
COURSES = D['courses']
REFS = D.get('references', [])
TOOLS = D['tools']
FAQ = D['faq']
DISCLAIMER = D['disclaimer']
SAFETY = D.get('safetyNote', '')
QUICK = D.get('quickstart', {})


def esc(s):
    return html.escape(s or '', quote=True)


def nav():
    items = [
        ('../index.html', '首页', ''),
        ('../practices.html', '业务领域', ''),
        ('../articles/index.html', '专业文章', ''),
        ('../cases/index.html', '亲办案例', ''),
        ('index.html', 'AI入门', 'active'),
        ('../media-interviews.html', '媒体采访', ''),
        ('../about-wei-bin.html', '关于', ''),
        ('../index.html#contact', '联系', ''),
    ]
    out = ['<nav class="ail-nav" aria-label="主导航">']
    for href, text, flag in items:
        cur = ' aria-current="page"' if flag else ''
        out.append('<a href="%s"%s>%s</a>' % (href, cur, text))
    out.append('</nav>')
    return ''.join(out)


def header():
    return ('<header class="site-header ail-header">'
            '<a class="brand" href="../index.html" aria-label="卫斌律师首页">'
            '<span class="brand-mark">卫</span><span class="brand-text">卫斌律师</span></a>'
            + nav() + '</header>')


def footer():
    return ('<footer class="ail-footer"><p>© 2026 卫斌律师 · 法律AI学习中心（L1 基础扫盲）。'
            '本站教程仅为第三方公开资源索引，不构成法律意见。</p>'
            '<p><a href="index.html">返回专区首页</a> · <a href="../index.html">返回官网首页</a></p></footer>')


def breadcrumb(items):
    """items: list of (name, path). path='' -> BASE+'/' 首页；None -> 末项无 item。
    Codex P2：非末项必须具备正确绝对 URL。"""
    els = []
    n = len(items)
    for i, (name, path) in enumerate(items):
        last = (i == n - 1)
        obj = '{"@type":"ListItem","position":%d,"name":"%s"' % (i + 1, esc(name))
        if not last:
            url = BASE + '/' if path in ('', None) else (BASE + '/' + path if not path.startswith('http') else path)
            obj += ',"item":"%s"' % url
        obj += '}'
        els.append(obj)
    return ('{"@context":"https://schema.org","@type":"BreadcrumbList",'
            '"itemListElement":[' + ','.join(els) + ']}')


def head(title, desc, url_path, extra_ld):
    return (
        '<!doctype html>\n<html lang="zh-CN">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%s</title>\n'
        '<meta name="description" content="%s">\n'
        '<meta name="author" content="卫斌律师">\n'
        '<link rel="canonical" href="%s%s">\n'
        '<meta property="og:type" content="website">\n'
        '<meta property="og:title" content="%s">\n'
        '<meta property="og:description" content="%s">\n'
        '<meta property="og:url" content="%s%s">\n'
        '<link rel="stylesheet" href="../styles.css?v=20261202-unified2">\n'
        '<link rel="stylesheet" href="assets/ai-learning.css?v=%s">\n'
        '<script type="application/ld+json">%s</script>\n'
        '</head>\n<body class="ail-body">\n'
        % (esc(title), esc(desc), BASE, url_path, esc(title), esc(desc), BASE, url_path, CSSVER, extra_ld)
    )


def res_card(r, idx):
    """单个教程资源卡片；必学/选学由 tier 标注，时间码可核。"""
    typ = r.get('type', 'article')
    badge = {'video': '视频教程', 'official': '官方资料', 'article': '图文教程'}.get(typ, '教程')
    tier = r.get('tier', '选学')
    tier_cls = 'ail-tier-required' if tier == '必学' else 'ail-tier-optional'
    rows = ['<article class="ail-res %s">' % tier_cls]
    rows.append('<div class="ail-res-top"><span class="ail-badge ail-badge-%s">%s</span>'
                '<span class="ail-tier %s">%s</span><span class="ail-res-no">资源 %02d</span></div>'
                % (typ, badge, tier_cls, tier, idx))
    rows.append('<h3 class="ail-res-title">%s</h3>' % esc(r['title']))
    meta = []
    if r.get('source'):
        meta.append(esc(r['source']))
    if r.get('author'):
        meta.append(esc(r['author']))
    if r.get('duration'):
        meta.append(esc(r['duration']))
    if r.get('published'):
        meta.append('发布 ' + esc(r['published']))
    rows.append('<p class="ail-res-meta">%s</p>' % ' · '.join(meta))
    if r.get('timecode'):
        rows.append('<p class="ail-timecode"><strong>学习定位：</strong>%s</p>' % esc(r['timecode']))
    rows.append('<dl class="ail-res-dl">')
    rows.append('<dt>推荐理由</dt><dd>%s</dd>' % esc(r.get('why', '')))
    rows.append('<dt>学习目标</dt><dd>%s</dd>' % esc(r.get('goal', '')))
    rows.append('</dl>')
    if typ == 'video' and r.get('bvid'):
        bvid = esc(r['bvid'])
        page = 2 if r.get('bvid') == 'BV1173jzNELG' else 1
        rows.append('<div class="ail-video" data-bvid="%s" data-page="%d">'
                    '<button type="button" class="ail-play" onclick="ailPlay(this)">▶ 在本页播放</button>'
                    '<span class="ail-video-hint">由哔哩哔哩提供；若不播放请用下方原始链接</span>'
                    '</div>' % (bvid, page))
    rows.append('<div class="ail-res-actions">'
                '<a class="ail-btn-outline" href="%s" target="_blank" rel="noopener noreferrer">打开原始链接 ↗</a>'
                '</div>' % esc(r['url']))
    if r.get('verified'):
        rows.append('<p class="ail-verified">核验：%s</p>' % esc(r['verified']))
    rows.append('</article>')
    return '\n'.join(rows)


PLAY_SCRIPT = """
<script>
function ailPlay(btn){
  var box=btn.parentNode; if(box.querySelector('iframe')) return;
  var bvid=box.getAttribute('data-bvid'), page=box.getAttribute('data-page')||'1';
  var f=document.createElement('iframe');
  f.setAttribute('src','https://player.bilibili.com/player.html?bvid='+encodeURIComponent(bvid)+'&page='+encodeURIComponent(page)+'&high_quality=1&danmaku=0');
  f.setAttribute('scrolling','no'); f.setAttribute('border','0'); f.setAttribute('frameborder','no');
  f.setAttribute('framespacing','0'); f.setAttribute('allowfullscreen','true');
  f.setAttribute('title','哔哩哔哩视频播放器');
  box.appendChild(f); btn.style.display='none';
  var h=box.querySelector('.ail-video-hint'); if(h) h.style.display='none';
}
</script>
</body></html>
"""


def build_quickstart():
    """WorkBuddy 三步跟练主线：每步一个动作，三步图文，可复制指令 + 核对点。"""
    if not QUICK:
        return ''
    timing = QUICK.get('timing', {})
    parts = []
    parts.append('<section class="ail-section ail-quick" id="quickstart"><div class="ail-section-head">'
                 '<p class="eyebrow">Follow Along · 3 Steps</p><h2>%s</h2><p>%s</p></div>'
                 % (esc(QUICK.get('headline', '第一次用 WorkBuddy，跟着做一件小事')),
                    esc(QUICK.get('intro', ''))))
    # 用时分开：下载安装 vs 登录后首任务
    parts.append('<div class="ail-time-split"><span><strong>① %s</strong></span>'
                 '<span><strong>② %s</strong></span></div>'
                 % (esc(timing.get('install', '')), esc(timing.get('firstTask', ''))))
    parts.append('<ol class="ail-steps">')

    for st in QUICK.get('steps', []):
        parts.append('<li class="ail-step"><div class="ail-step-head">'
                     '<span class="ail-step-no">%s</span>'
                     '<div><h3>%s</h3><p class="ail-step-goal">%s</p></div>'
                     '<span class="ail-step-time">%s</span></div>'
                     % (esc(st['no']), esc(st['title']), esc(st['goal']), esc(st.get('time', ''))))

        # 第 1 步：Windows / Mac 三步图文，官方入口唯一
        if st['no'] == '01':
            plats = QUICK.get('platforms', {})
            parts.append('<div class="ail-plat-grid">')
            for key, label in (('windows', 'Windows'), ('mac', 'Mac')):
                items = plats.get(key, [])
                parts.append('<div class="ail-plat"><h4>%s（三步）</h4><ol>' % label)
                for it in items:
                    parts.append('<li>%s</li>' % esc(it))
                parts.append('</ol></div>')
            parts.append('</div>')
            parts.append('<p class="ail-step-links">唯一下载入口：<a href="%s" target="_blank" rel="noopener noreferrer">WorkBuddy 国内官网 ↗</a> ｜ '
                         '<a href="%s" target="_blank" rel="noopener noreferrer">安装图文参考（腾讯云开发者社区） ↗</a> ｜ '
                         '<a href="%s" target="_blank" rel="noopener noreferrer">官方「开启你的第一个任务」 ↗</a></p>'
                         % (esc(QUICK.get('officialUrl', '')), esc(QUICK.get('referenceUrl', '')),
                            esc(QUICK.get('docsUrl', ''))))

        # 第 2 步：两条可复制指令
        if st.get('prompts'):
            for pr in st['prompts']:
                parts.append('<p class="ail-copy-label">%s</p><pre class="ail-copy">%s</pre>'
                             % (esc(pr['label']), esc(pr['text'])))

        # 第 3 步：虚构材料 + 可复制指令
        if st.get('material'):
            parts.append('<p class="ail-copy-label">%s</p><pre class="ail-copy">%s</pre>'
                         % (esc(st.get('materialTitle', '虚构材料（练习样本）')), esc(st['material'])))
        if st.get('instruction'):
            parts.append('<p class="ail-copy-label">可复制指令（整段复制发送）</p>'
                         '<pre class="ail-copy">%s</pre>' % esc(st['instruction']))

        parts.append('<p class="ail-verify"><strong>看到什么算完成：</strong>%s</p>' % esc(st.get('verify', '')))
        parts.append('</li>')
    parts.append('</ol>')
    parts.append('<p class="ail-video-note">%s</p>' % esc(QUICK.get('videoNote', '')))
    parts.append('</section>')
    return '\n'.join(parts)


def build_index():
    title = '法律AI学习中心 · 第一次用 WorkBuddy｜卫斌律师'
    desc = ('面向零基础律师的法律AI学习中心：WorkBuddy 八课跟练——从下载安装登录、发第一条消息，'
            '到生成第一份文件与复核收尾。每课只做一个动作，配可复制指令与验收标准；教程为公开可核验资源索引，不构成法律意见。')
    url = '/ai-learning/'
    ld_items = []
    for c in COURSES:
        ld_items.append('{"@type":"ListItem","position":%d,"name":"%s","url":"%s/ai-learning/%s.html"}' % (
            int(c['id']), esc(c['title']), BASE, c['slug']))
    ld = ('{"@context":"https://schema.org","@graph":['
          '{"@type":"CollectionPage","@id":"%s%s#page","name":"%s","description":"%s","inLanguage":"zh-CN","url":"%s%s","dateModified":"%s"},'
          '{"@type":"ItemList","name":"L1 AI零基础入门学习路线","numberOfItems":%d,"itemListElement":[%s]},'
          '%s]}' % (BASE, url, esc(META['zone']), esc(desc), BASE, url, LASTVER,
                    len(COURSES), ','.join(ld_items), breadcrumb([('首页', ''), ('AI入门', None)])))
    parts = [head(title, desc, url, ld), header(), '<main class="ail-main">']

    # Hero：首屏即见三步跟练主线
    qh = QUICK.get('headline', '第一次用 WorkBuddy，跟着做一件小事')
    qtiming = QUICK.get('timing', {})
    parts.append('<section class="ail-hero"><p class="eyebrow">%s</p>'
                 '<h1>%s</h1><p class="ail-lede">%s</p>'
                 '<div class="ail-hero-meta"><span>面向：%s</span><span>%s</span><span>%s</span></div>'
                 '<a class="ail-btn" href="#quickstart">从第一步开始 →</a>'
                 '</section>' % (
                     esc(META['level']), esc(qh), esc(QUICK.get('intro', '')),
                     esc(META['audience']),
                     esc(qtiming.get('install', '')), esc(qtiming.get('firstTask', ''))))
    parts.append('<p class="ail-safety">%s</p>' % esc(SAFETY))
    parts.append('<p class="ail-disclaimer">%s</p>' % esc(DISCLAIMER))

    # WorkBuddy 三步跟练主线（新口径：本节取代豆包版选材与练习）
    parts.append(build_quickstart())

    # 八课完整课程（WorkBuddy 零基础主线）
    parts.append('<section class="ail-section" id="catalog"><div class="ail-section-head">'
                 '<p class="eyebrow">8 Lessons</p><h2>WorkBuddy 零基础八课</h2>'
                 '<p>每课只做一个动作：点哪里、复制哪句话、做完看什么，都写在页面上。按 01→08 顺序做，八课合计约 45 分钟，可分次完成；只想先试一下，用上面的三步跟练即可。</p></div>')
    parts.append('<ol class="ail-catalog">')
    for c in COURSES:
        # 学习成果取第一条目标的精简表述
        outcome = c['goals'][0] if c.get('goals') else c['subtitle']
        parts.append('<li class="ail-catalog-item"><a href="%s.html">'
                     '<span class="ail-catalog-no">%s</span>'
                     '<span class="ail-catalog-body"><strong>%s</strong>'
                     '<span class="ail-catalog-outcome">学习成果：%s</span>'
                     '<span class="ail-catalog-meta">建议 %s · 必学 %s 分钟 · 精选 %d 项</span></span>'
                     '<span class="ail-catalog-go">进入 →</span></a></li>'
                     % (c['slug'], esc(c['id']), esc(c['title']), esc(outcome),
                        esc(c['duration']), c.get('mustMin', 0), len(c['resources'])))
    parts.append('</ol></section>')

    # 延伸阅读：专区原有四页，不占八课课次，URL 保持不变
    if REFS:
        parts.append('<section class="ail-section" id="reference"><div class="ail-section-head">'
                     '<p class="eyebrow">Further Reading</p><h2>延伸阅读</h2>'
                     '<p>以下四页为专区原有内容，不占八课课次，旧链接继续可用。想补背景知识时按需翻看，不影响完成八课。</p></div>')
        parts.append('<ul class="ail-catalog">')
        for r in REFS:
            outcome = r['goals'][0] if r.get('goals') else r['subtitle']
            parts.append('<li class="ail-catalog-item"><a href="%s.html">'
                         '<span class="ail-catalog-no">阅</span>'
                         '<span class="ail-catalog-body"><strong>%s</strong>'
                         '<span class="ail-catalog-outcome">%s</span>'
                         '<span class="ail-catalog-meta">建议 %s · 精选 %d 项</span></span>'
                         '<span class="ail-catalog-go">进入 →</span></a></li>'
                         % (r['slug'], esc(r['title']), esc(outcome),
                            esc(r['duration']), len(r['resources'])))
        parts.append('</ul></section>')

    # 工具导航：手机端改为可展开纵向卡片（Codex P1）
    parts.append('<section class="ail-section" id="tools"><div class="ail-section-head">'
                 '<p class="eyebrow">Tool Directory</p><h2>常用AI工具导航</h2>'
                 '<p>只列官方入口与官方帮助中心。点击工具名展开适用条件与核验备注；地区可用性与价格以各产品官网最新说明为准。</p></div>')
    parts.append('<div class="ail-tool-list">')
    for t in TOOLS:
        helpcell = ('<a href="%s" target="_blank" rel="noopener noreferrer">官方帮助中心 ↗</a>' % esc(t['help'])) if t.get('help') else '官方帮助：以产品官网为准'
        parts.append('<details class="ail-tool"><summary>%s<span class="ail-tool-vendor">%s</span></summary>'
                     '<div class="ail-tool-body"><p><strong>基本定位：</strong>%s</p>'
                     '<p><strong>官方入口：</strong><a href="%s" target="_blank" rel="noopener noreferrer">%s ↗</a> ｜ %s</p>'
                     '<p class="ail-tool-region"><strong>地区与核验：</strong>%s<br><span>%s</span></p></div></details>'
                     % (esc(t['name']), esc(t['vendor']), esc(t['position']),
                        esc(t['entry']), esc(t['name']), helpcell,
                        esc(t['region']), esc(t['entryVerified'])))
    parts.append('</div>')
    parts.append('<p class="ail-note">%s</p>' % esc(D['toolsNote']))
    parts.append('</section>')

    # FAQ
    parts.append('<section class="ail-section" id="faq"><div class="ail-section-head">'
                 '<p class="eyebrow">FAQ</p><h2>常见问题</h2></div><div class="ail-faq">')
    for q in FAQ:
        parts.append('<details><summary>%s</summary><p>%s</p></details>' % (esc(q['q']), esc(q['a'])))
    parts.append('</div></section>')

    parts.append('</main>' + footer() + PLAY_SCRIPT)
    write('index.html', ''.join(parts))


def build_course(c, i, reference=False):
    prev_c = None if reference else (COURSES[i - 1] if i > 0 else None)
    next_c = None if reference else (COURSES[i + 1] if i < len(COURSES) - 1 else None)
    url = '/ai-learning/%s.html' % c['slug']
    title = '%s · %s｜法律AI学习中心 L1｜卫斌律师' % (c['title'], META['zone'])
    desc = '%s。%s 必学约 %s 分钟，其余为选学。' % (
        c['subtitle'], c['intro'][:80], c.get('mustMin', 0))
    ld = ('{"@context":"https://schema.org","@graph":['
          '{"@type":"LearningResource","@id":"%s%s#course","name":"%s","description":"%s",'
          '"inLanguage":"zh-CN","url":"%s%s","educationalLevel":"入门","isAccessibleForFree":true,'
          '"dateModified":"%s","learningResourceType":"教程索引","publisher":{"@type":"Organization","name":"卫斌律师个人网站"}},'
          '%s]}' % (BASE, url, esc(c['title']), esc(desc), BASE, url, LASTVER,
                    breadcrumb([('首页', ''), ('AI入门', 'ai-learning/'), (c['title'], None)])))
    parts = [head(title, desc, url, ld), header(), '<main class="ail-main">']

    parts.append('<nav class="ail-crumb" aria-label="面包屑">'
                 '<a href="../index.html">首页</a> › <a href="index.html">AI入门</a> › <span>%s</span></nav>'
                 % esc(c['title']))
    eyebrow = '延伸阅读' if reference else ('第 %s 课 / 共 %d 课' % (esc(c['id']), len(COURSES)))
    parts.append('<section class="ail-hero ail-hero-course">'
                 '<p class="eyebrow">%s</p>'
                 '<h1>%s</h1><p class="ail-lede">%s</p>'
                 '<p class="ail-course-intro">%s</p>'
                 '<div class="ail-hero-meta"><span>建议时长 %s</span><span>必学 %s 分钟</span>'
                 '<span>精选 %d 项</span><span>核验 %s</span></div>'
                 '</section>' % (eyebrow, esc(c['title']), esc(c['subtitle']),
                                 esc(c['intro']), esc(c['duration']), c.get('mustMin', 0),
                                 len(c['resources']), LASTVER))
    parts.append('<p class="ail-safety">%s</p>' % esc(c.get('safetyNote', SAFETY)))
    parts.append('<p class="ail-disclaimer">%s</p>' % esc(DISCLAIMER))

    # 学习目标
    parts.append('<section class="ail-section" id="goals"><div class="ail-section-head">'
                 '<p class="eyebrow">Objectives</p><h2>本课学习目标</h2></div><ul class="ail-goals">')
    for g in c['goals']:
        parts.append('<li>%s</li>' % esc(g))
    parts.append('</ul></section>')

    # 分平台三步操作（八课重建：点哪里 → 做完看什么）
    if c.get('platformSteps'):
        ps = c['platformSteps']
        parts.append('<section class="ail-section" id="install"><div class="ail-section-head">'
                     '<p class="eyebrow">Step by Step</p><h2>点哪里：分系统三步做完</h2>'
                     '<p>看自己电脑是 Windows 还是 Mac，只做对应那一栏，从上往下三步。</p></div>')
        parts.append('<div class="ail-plat-grid">')
        for key, label in (('windows', 'Windows'), ('mac', 'Mac')):
            steps = ps.get(key) or []
            if not steps:
                continue
            parts.append('<div class="ail-plat"><h4>%s（三步）</h4><ol>' % label)
            for s in steps:
                parts.append('<li>%s</li>' % esc(s))
            parts.append('</ol></div>')
        parts.append('</div>')
        if c.get('checkpoint'):
            parts.append('<p class="ail-verify"><strong>做完看什么：</strong>%s</p>' % esc(c['checkpoint']))
        if c.get('note'):
            parts.append('<p class="ail-note">%s</p>' % esc(c['note']))
        parts.append('</section>')

    # 单条动作块（八课重建：点哪里 → 复制这句话 → 做完看什么）
    if c.get('task'):
        t = c['task']
        parts.append('<section class="ail-section" id="doit"><div class="ail-section-head">'
                     '<p class="eyebrow">Do It</p><h2>点哪里</h2>'
                     '<p>%s</p></div>' % esc(t.get('where', '')))
        for pr in t.get('prompts', []):
            parts.append('<p class="ail-copy-label">%s</p><pre class="ail-copy">%s</pre>'
                         % (esc(pr['label']), esc(pr['text'])))
        if t.get('checkpoint'):
            parts.append('<p class="ail-verify"><strong>做完看什么：</strong>%s</p>' % esc(t['checkpoint']))
        if t.get('note'):
            parts.append('<p class="ail-note">%s</p>' % esc(t['note']))
        parts.append('</section>')

    # 必学 + 小练习（Codex P1）
    req = [r for r in c['resources'] if r.get('tier') == '必学']
    parts.append('<section class="ail-section" id="must"><div class="ail-section-head">'
                 '<p class="eyebrow">Must Learn</p><h2>必学（约 %s 分钟）</h2>'
                 '<p>先完成本区块，再按需看选学资源。</p></div>' % c.get('mustMin', 0))
    for j, r in enumerate(req, 1):
        parts.append(res_card(r, j))
    parts.append('<div class="ail-practice"><h3>本课小练习</h3><p>%s</p>'
                 '<p class="ail-practice-note">练习材料：%s</p></div>' % (
                     esc(c.get('practice', '')), esc(SAFETY)))
    parts.append('</section>')

    # 第6课实操：虚构合同 + 可复制指令 + 核验示例（Codex P1）
    if c.get('material'):
        m = c['material']
        parts.append('<section class="ail-section" id="material"><div class="ail-section-head">'
                     '<p class="eyebrow">Hands-on</p><h2>%s</h2></div>' % esc(m['title']))
        parts.append('<div class="ail-material"><h3>虚构合同片段</h3><pre class="ail-copy">%s</pre>'
                     '<h3>可复制指令</h3><pre class="ail-copy">%s</pre>'
                     '<h3>核验示例</h3><p>%s</p></div>' % (
                         esc(m['text']), esc(m['prompt']), esc(m['verification'])))
        parts.append('</section>')

    # 核心要点（第4/6课在上传步骤旁链第7课）
    link7 = ('<p class="ail-inline-note">涉及上传材料时，先读 <a href="safety-boundaries.html">'
             '第 07 课《信息安全与使用边界》</a>：课程练习仅用公开资料或虚构样本，'
             '实际办案材料按适用规则及律所要求另行评估。</p>')
    parts.append('<section class="ail-section" id="points"><div class="ail-section-head">'
                 '<p class="eyebrow">Key Points</p><h2>核心要点</h2></div>')
    if c['id'] in ('04', '06'):
        parts.append(link7)
    parts.append('<div class="ail-points">')
    for k in c['keyPoints']:
        parts.append('<article><h3>%s</h3><p>%s</p></article>' % (esc(k['h']), esc(k['p'])))
    parts.append('</div></section>')

    # 选学资源（折叠）
    opt = [r for r in c['resources'] if r.get('tier') != '必学']
    if opt:
        parts.append('<section class="ail-section" id="optional"><div class="ail-section-head">'
                     '<p class="eyebrow">Optional</p><h2>选学资源（%d 项）</h2>'
                     '<p>长视频已标注可核时间码，按需观看，不影响完成本课。</p></div>' % len(opt))
        for j, r in enumerate(opt, len(req) + 1):
            parts.append(res_card(r, j))
        parts.append('</section>')

    # 上下课导航
    if reference:
        parts.append('<nav class="ail-pager" aria-label="返回目录">'
                     '<a class="ail-pager-prev" href="index.html#reference">'
                     '<span>← 返回</span><strong>延伸阅读目录</strong></a></nav>')
    else:
        parts.append('<nav class="ail-pager" aria-label="课程翻页">')
        if prev_c:
            parts.append('<a class="ail-pager-prev" href="%s.html"><span>← 上一课</span><strong>%s %s</strong></a>'
                         % (prev_c['slug'], esc(prev_c['id']), esc(prev_c['title'])))
        else:
            parts.append('<span class="ail-pager-prev ail-pager-disabled"><span>← 上一课</span><strong>已是第一课</strong></span>')
        if next_c:
            parts.append('<a class="ail-pager-next" href="%s.html"><span>下一课 →</span><strong>%s %s</strong></a>'
                         % (next_c['slug'], esc(next_c['id']), esc(next_c['title'])))
        else:
            parts.append('<span class="ail-pager-next ail-pager-disabled"><span>下一课 →</span><strong>已是最后一课</strong></span>')
        parts.append('</nav>')
    parts.append('</main>' + footer() + PLAY_SCRIPT)
    write(c['slug'] + '.html', ''.join(parts))


def write(name, content):
    p = os.path.join(ZONE, name)
    with io.open(p, 'w', encoding='utf-8', newline='') as f:
        f.write(content)
    print('written:', name, len(content.encode('utf-8')), 'bytes')


build_index()
for i, c in enumerate(COURSES):
    build_course(c, i)
for c in REFS:
    build_course(c, 0, reference=True)
nres = sum(len(c['resources']) for c in COURSES)
uniq = set(r['url'] for c in COURSES for r in c['resources'])
print('done. courses=%d resource_entries=%d unique_urls=%d tools=%d' % (
    len(COURSES), nres, len(uniq), len(TOOLS)))

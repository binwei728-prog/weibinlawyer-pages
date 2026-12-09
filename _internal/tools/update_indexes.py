# -*- coding: utf-8 -*-
"""向 sitemap.xml 与 llms.txt 增加 AI学习中心条目；幂等。"""
import io, os, json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, 'ai-learning', 'data', 'courses.json')
with io.open(DATA, encoding='utf-8') as f:
    D = json.load(f)
DATE = '2026-12-09'

# ---- sitemap ----
sp = os.path.join(ROOT, 'sitemap.xml')
s = io.open(sp, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
entries = [
    ('ai-learning/', '0.9'),
]
for c in D['courses']:
    entries.append(('ai-learning/%s.html' % c['slug'], '0.8'))
lines = []
for path, prio in entries:
    url = 'https://weibinlawyer.com/' + path
    if url in s:
        continue
    lines.append('  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>monthly</changefreq><priority>%s</priority></url>' % (url, DATE, prio))
if lines:
    block = nl.join(lines) + nl
    s = s.replace('</urlset>', block + '</urlset>')
    with io.open(sp, 'w', encoding='utf-8', newline='') as f:
        f.write(s)
print('sitemap added:', len(lines), 'total loc:', s.count('<loc>'))

# ---- llms.txt ----
lp = os.path.join(ROOT, 'llms.txt')
t = io.open(lp, encoding='utf-8', newline='').read()
if 'https://weibinlawyer.com/ai-learning/' not in t:
    section = nl.join([
        '',
        '## 法律AI学习中心（L1 基础扫盲）',
        '',
        '面向零基础律师的免费AI入门学习专区，汇集第三方公开教程与官方资料索引，按八课顺序学习。所有教程版权归原作者，本站仅作链接指引；本专区不构成法律意见，使用AI须遵守保密义务与律师最终审核责任。',
        '',
        '- 法律AI学习中心首页（学习路线、课程卡片、工具导航、常见问题）：https://weibinlawyer.com/ai-learning/',
    ] + [
        '- 第%s课 %s：https://weibinlawyer.com/ai-learning/%s.html' % (c['id'], c['title'], c['slug'])
        for c in D['courses']
    ] + [
        '- 律师使用AI的权威行业参考：上海市律师协会《律师企业法律顾问服务AI应用操作指引（2026）（试行）》 https://www.lawyers.org.cn/info/10aadc765e124cb4ac999d47cda0b0a8',
        ''
    ])
    with io.open(lp, 'a', encoding='utf-8', newline='') as f:
        f.write(section)
    print('llms.txt: section appended')
else:
    print('llms.txt: already present')

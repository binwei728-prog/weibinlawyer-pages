# -*- coding: utf-8 -*-
"""
全站主导航注入「AI入门」入口。
- 仅处理发布页（排除以 _ 或 . 开头的目录/文件）
- 保留每个文件原有行尾（LF/CRLF）
- 幂等：已含 ai-learning 链接的页面跳过
- --write 才落盘；默认 dry-run
"""
import os, io, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WRITE = '--write' in sys.argv
NAV_RE = re.compile(r'(<nav(?:\s[^>]*)?>)(.*?)(</nav>)', re.S)
HREF_RE = re.compile(r'ai-learning/')

changed, skipped, templates = [], [], []

def prefix_for(rel):
    depth = rel.count('/')
    return '../' * depth

def process(rel, force_more=False):
    p = os.path.join(ROOT, rel.replace('/', os.sep))
    raw = io.open(p, 'r', encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    if HREF_RE.search(raw):
        skipped.append((rel, 'already'))
        return
    prefix = prefix_for(rel)
    link = '<a href="%sai-learning/">AI入门</a>' % prefix
    text = raw
    def repl(m):
        body = m.group(2)
        # 插到「联系」之前（若存在），否则插到末尾
        mm = re.search(r'<a href="[^"]*(?:#contact|#media-contact)"[^>]*>[^<]*联系[^<]*</a>', body)
        if mm:
            body2 = body[:mm.start()] + link + body[mm.start():]
        else:
            body2 = body + link
        return m.group(1) + body2 + m.group(3)
    # 只注入「主导航」和无 aria-label 的普通导航；跳过面包屑、更多栏目等
    def repl_main(m):
        open_tag = m.group(1)
        label = re.search(r'aria-label="([^"]+)"', open_tag)
        lab = label.group(1) if label else ''
        if lab in ('更多栏目', '面包屑', '课程翻页'):
            return m.group(0)
        if 'class="ail-nav"' in open_tag:
            return m.group(0)
        return repl(m)
    new = NAV_RE.sub(repl_main, text)
    if new == raw:
        skipped.append((rel, 'no-nav'))
        return
    if WRITE:
        # 保留原行尾：替换过程未引入跨行文本，直接按读到的字符写回
        with io.open(p, 'w', encoding='utf-8', newline='') as f:
            f.write(new)
    changed.append((rel, 'more+main' if force_more else 'main'))

for dp, dn, fns in os.walk(ROOT):
    dn[:] = [d for d in dn if not d.startswith(('_', '.')) and d != 'node_modules']
    for fn in fns:
        if not fn.endswith('.html') or fn.startswith('_'):
            continue
        p = os.path.join(dp, fn)
        rel = os.path.relpath(p, ROOT).replace(os.sep, '/')
        if rel.startswith('ai-learning/'):
            continue  # 专区页自带导航，不重复注入
        process(rel, force_more=(rel == 'index.html'))

print('MODE:', 'WRITE' if WRITE else 'DRY-RUN')
print('changed:', len(changed))
for c in changed[:100]:
    print('  +', c[0], c[1])
print('skipped:', len(skipped))
for s in skipped[:30]:
    print('  -', s[0], s[1])

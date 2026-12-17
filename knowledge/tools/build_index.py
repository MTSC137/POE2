"""Build grep-friendly index files from the raw dumps in knowledge/data/raw/.

Usage:  python -I knowledge/tools/build_index.py A:/poe2/knowledge

Outputs (knowledge/data/):
  skill-gems.tsv     name, weapons/category, tags, gem level, requires, description, stats
  support-gems.tsv   name, tags, description, stats
  passive-keystones.md / passive-notables.tsv / ascendancies.md
"""
import json
import math
import os
import re
import sys

KB = sys.argv[1]
RAW = os.path.join(KB, 'data', 'raw')
OUT = os.path.join(KB, 'data')


def load(name):
    p = os.path.join(RAW, name)
    return json.load(open(p, encoding='utf8')) if os.path.exists(p) else None


def clean(s):
    return re.sub(r'\s+', ' ', s).replace('\t', ' ').strip()


# ---------- categories (weapon / skill type membership) ----------
cat_map = {}
cats = load('mobalytics-categories.json')
if cats:
    items = cats['items'] if 'items' in cats else cats
    total = None
    sk = load('mobalytics-skill-gems.json')
    if sk:
        total = len(sk['items'])
    for c, slugs in items.items():
        # A category page that returns the whole list means the filter did not apply: skip it.
        if total and len(slugs) >= total - 5:
            continue
        for s in slugs:
            cat_map.setdefault(s, []).append(c)


def split_gem(lines, support=False):
    name = lines[0]
    i = 1
    tags = []
    while i < len(lines) and not re.search(r'Level$|Requires$', lines[i]) and len(lines[i]) < 25 and not re.search(r'[.%]', lines[i]):
        tags.append(lines[i])
        i += 1
    level = req = ''
    meta = []
    while i < len(lines) and (re.search(r'Level$|Requires$|Cast Time$|Chance$|Range$|Reservation$|^Spirit', lines[i])):
        l = lines[i]
        if l.endswith('Requires'):
            req = l[:-len('Requires')]
        elif re.match(r'^\(?[\d\-]+\)?Level$', l):
            level = l[:-len('Level')]
        else:
            meta.append(l)
        i += 1
    desc = lines[i] if i < len(lines) else ''
    stats = lines[i + 1:]
    tags = [t for t in tags if t != 'Support'] if support else tags
    return name, tags, level, req, meta, desc, stats


# ---------- skill gems ----------
sk = load('mobalytics-skill-gems.json')
if sk:
    rows = ['name\tcategory\ttags\tgem_level\trequires\tmeta\tdescription\tstats']
    for it in sk['items']:
        name, tags, level, req, meta, desc, stats = split_gem(it['lines'])
        rows.append('\t'.join(clean(x) for x in [
            name, ','.join(cat_map.get(it['slug'], [])), ','.join(tags), level, req,
            '; '.join(meta), desc, ' | '.join(stats)]))
    open(os.path.join(OUT, 'skill-gems.tsv'), 'w', encoding='utf8', newline='\n').write('\n'.join(rows) + '\n')
    print('skill-gems.tsv', len(rows) - 1)

# ---------- support gems ----------
sp = load('mobalytics-support-gems.json')
if sp:
    rows = ['name\ttags\tdescription\tstats']
    for it in sp['items']:
        name, tags, level, req, meta, desc, stats = split_gem(it['lines'], support=True)
        rows.append('\t'.join(clean(x) for x in [name, ','.join(tags), desc, ' | '.join(stats)]))
    open(os.path.join(OUT, 'support-gems.tsv'), 'w', encoding='utf8', newline='\n').write('\n'.join(rows) + '\n')
    print('support-gems.tsv', len(rows) - 1)

# ---------- passive tree ----------
tree = load('ggg-passive-tree.json')
if tree:
    # Start areas are shared by two classes (classStartIndex pairs).
    cls_names = [c['name'] for c in tree['classes']]
    starts = []
    for s in tree['starts']:
        names = [cls_names[i] for i in s['classStartIndex'] if i < len(cls_names)]
        starts.append(('/'.join(names), s['x'], s['y']))

    def nearest(x, y):
        best = min(starts, key=lambda s: math.hypot(s[1] - x, s[2] - y))
        d = math.hypot(best[1] - x, best[2] - y)
        return best[0], int(d)

    def st(n):
        return clean(' / '.join(n.get('stats') or []).replace('\n', ' / '))

    def strip_links(s):
        return re.sub(r'\[([^|\]]+)\|([^\]]+)\]', r'\2', s).replace('[', '').replace(']', '')

    ks = [n for n in tree['nodes'] if n['type'] == 'keystone']
    md = ['# Keystones (passive tree, GGG data)', '',
          'พื้นที่ = class start ที่ใกล้ที่สุด (ระยะ = หน่วยพิกัดของ tree, ยิ่งน้อยยิ่งใกล้)', '']
    for n in sorted(ks, key=lambda n: n['name']):
        area, d = nearest(n['x'], n['y'])
        md.append(f"- **{n['name']}** — {strip_links(st(n))}  _(ใกล้ {area}, ~{d})_")
    open(os.path.join(OUT, 'passive-keystones.md'), 'w', encoding='utf8', newline='\n').write('\n'.join(md) + '\n')

    rows = ['name\tnear_class\tdistance\tstats']
    for n in sorted([n for n in tree['nodes'] if n['type'] == 'notable' and not n.get('asc')], key=lambda n: n['name']):
        area, d = nearest(n['x'], n['y'])
        rows.append('\t'.join([n['name'], area, str(d), strip_links(st(n))]))
    open(os.path.join(OUT, 'passive-notables.tsv'), 'w', encoding='utf8', newline='\n').write('\n'.join(rows) + '\n')

    md = ['# Ascendancies (passive tree, GGG data)', '']
    by = {}
    for n in tree['nodes']:
        if n.get('asc') and n['type'] in ('notable', 'small', 'keystone') and (n.get('stats')):
            by.setdefault(n['asc'], []).append(n)
    for c in tree['classes']:
        for a in c['asc']:
            if not a['name']:
                continue
            md.append(f"## {c['name']} → {a['name']}")
            if a.get('flavour'):
                md.append(f"_{clean(a['flavour'])}_")
            md.append('')
            for n in sorted(by.get(a['name'], []), key=lambda n: (n['type'] != 'notable', n['name'])):
                tag = 'Notable' if n['type'] == 'notable' else 'small'
                md.append(f"- **{n['name']}** ({tag}) — {strip_links(st(n))}")
            md.append('')
    open(os.path.join(OUT, 'ascendancies.md'), 'w', encoding='utf8', newline='\n').write('\n'.join(md) + '\n')
    print('passive files written; keystones', len(ks))

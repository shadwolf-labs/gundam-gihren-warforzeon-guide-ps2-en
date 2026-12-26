"""Whole script -> script/GihrenKS_script.xlsx (where used, Japanese, English). python -X utf8 tools/workbook.py. Not for git (game text)."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools'))
import build
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
P = lambda *a: os.path.join(R, *a); W = Workbook(); W.remove(W.active)
def sheet(name, head, widths, rows):
    s = W.create_sheet(name); s.append(head); n = 0; none = 0
    for r in rows:
        s.append([re.sub(r'[\x00-\x08\x0b-\x1f]', '', str(x)) for x in r]); n += 1; none += not str(r[-1]).strip()
    for c in s[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='404060')
    for i, w in enumerate(widths): s.column_dimensions['ABCDEFG'[i]].width = w
    for row in s.iter_rows(min_row=2):
        for c in row: c.alignment = Alignment(wrap_text=True, vertical='top'); c.data_type = 's'
    s.freeze_panes = 'A2'; s.auto_filter.ref = s.dimensions; print('%-22s %5d rows, %d without English' % (name, n, none))
def program():
    en = build.english(); un = lambda s: s.replace('\\n', '\n').replace('\\r', '')
    for l in open(P('script', 'jp', 'ovl.tsv'), encoding='utf-8'):
        a, _, _, name, t = l.rstrip('\n').split('\t'); yield a, un(t), un(en.get('@' + a, en.get(t, '')))
def heard(n):
    p = P('work', 'asr', 'large-v3', n + '.json')
    return json.load(open(p, encoding='utf-8'))['segments'] if os.path.exists(p) else []
def subtitles():
    for n, L in json.load(open(P('script', 'subs', 'movies.json'), encoding='utf-8')).items():
        S = heard(n); done = set()
        for a, b, t in L:
            j = [(i, s['text'].strip()) for i, s in enumerate(S) if i not in done and s['start'] < b and s['end'] > a + .3] if t[0] != '#' else []; done |= {i for i, _ in j}
            yield n, a, b, ' '.join(x for _, x in j), re.sub(r'^#(@[^|]*\|)?', '', t, flags=re.M)
sheet('Program text', ['Address', 'Japanese', 'English'], [12, 60, 80], program())
sheet('Table names', ['Table', 'Japanese', 'English'], [16, 40, 50], ((l.rstrip('\n').split('\t') + ['', ''])[:3] for l in open(P('script', 'tables.tsv'), encoding='utf-8')))
sheet('Names', ['Japanese', 'English'], [40, 50], (l.rstrip('\n').split('\t')[:2] for l in open(P('script', 'names.tsv'), encoding='utf-8') if l.count('\t')))
sheet('Movie subtitles', ['Movie', 'From (s)', 'To (s)', 'Japanese as heard by the speech program (MOV00-45; may hold errors)', 'English'], [10, 10, 10, 70, 80], subtitles())
W.save(P('script', 'GihrenKS_script.xlsx'))

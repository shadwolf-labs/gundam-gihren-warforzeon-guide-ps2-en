"""Names of weapons, people, areas, arms and development plans inside the ready-made save data (files 0048-005A = Special Data) and the scenario start data
(026B-027A, 027E-0280, 0296-0297). Fixed-record tables lying one after the other in a flat memory image: replaced in place, sizes unchanged.
script/tables.tsv (the main game's): kind <tab> Japanese as stored, mostly half-width kana <tab> English. python -X utf8 tools/tables.py = report."""
import collections, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHAPE = {'unit': (100, 20), 'type': (100, 15), 'arm': (40, 21), 'man': (66, 15), 'area': (273, 29), 'plan': (50, 35)}   # record size, field length with the ending zero
FILES = list(range(0x48, 0x5B)) + list(range(0x26B, 0x27B)) + [0x27E, 0x27F, 0x280, 0x296, 0x297]
def table():
    T = collections.defaultdict(dict)
    for l in open(os.path.join(ROOT, 'script', 'tables.tsv'), encoding='utf-8'): k, a, b = l.rstrip('\n').split('\t'); T[k][a.encode('cp932')] = b.encode('ascii')
    return T
def build(raw):
    """raw(number) -> bytes. Returns {file: bytes}, {(kind, text)} without English, {file: {kind: records changed}}"""
    T = table(); out = {}; miss = set(); stat = {}
    for n in FILES:
        d = raw(n); x = bytearray(d); st = stat[n] = {}
        for k, (z, L) in SHAPE.items():
            hit = [m.start() for s in T[k] if len(s) > 4 for m in re.finditer(re.escape(s) + b'\0', d)]
            if not hit: continue
            r = collections.Counter(h % z for h in hit).most_common(1)[0][0]; H = [h for h in hit if h % z == r]; st[k] = 0
            for p in range(min(H), max(H) + z, z):
                s = d[p:p + L].split(b'\0')[0]; e = T[k].get(s)
                if e is None:
                    if any(c > 127 for c in s): miss.add((k, s.decode('cp932', 'replace')))
                    continue
                assert len(e) < L and not any(d[p + len(s):p + L]), (hex(n), k, hex(p), s, d[p:p + L]); x[p:p + L] = e.ljust(L, b'\0'); st[k] += 1
        out[n] = bytes(x)
    return out, miss, stat
if __name__ == '__main__':
    raw = lambda n: open(os.path.join(ROOT, 'work', 'raw', '%04x.bin' % n), 'rb').read()
    out, miss, stat = build(raw); c = collections.Counter(); at = {}
    g = collections.defaultdict(list)
    for n, s in stat.items(): g[str(s)].append('%x' % n)
    for s, v in g.items(): print(s, v)
    print('no English:', sorted(miss))
    for n, x in out.items():
        for q in re.finditer(rb'(?:[\x20-\x7e\n]|[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\xa6-\xdf]){3,}(?=\0)', x):
            try: t = q[0].decode('cp932')
            except UnicodeDecodeError: continue
            if len(re.findall('[\u3041-\u30fa]', t)) >= 2 or len(re.findall('[\uff71-\uff9d]', t)) > 4: c[t] += 1; at[t] = '%x:%x' % (n, q.start())
    print('still Japanese:', len(c), [(t, k, at[t]) for t, k in c.most_common(70)])

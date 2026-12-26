"""Whole build: script/en/texts.json {address in the overlay: English} -> test_j.iso, rebuilt in place. python -X utf8 tools/build.py [check]   (check = no disc)
In the English, \\n = line break; the signs ○ × etc. stay the game's own. script/jp/ovl.tsv (from your own disc, tools/ovl.py) gives the addresses."""
import json, os, pickle, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(R, 'tools')]
import extra, latin, nameentry, ovl, pics, savetitle, struct, subs, tables
RAW = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read()
CODE = re.compile(r'%[0-9*]*(?:\.\d+)?[a-zA-Z]')
WIDE = (0x138FAC, bytes(4))   # CORD_HankakuToZenkaku: leave ASCII alone (was: bne v1, a2)
CODEROOM = 0x400   # start of the extra room: our own program parts, then texts
def english(): return json.load(open(os.path.join(R, 'script', 'en', 'texts.json'), encoding='utf-8'))
def main(check):
    en = english(); warn = []; new = {}; miss = 0; un = lambda s: s.replace('\\n', '\n').replace('\\r', '\r').replace('\\\\', '\\')
    for l in open(os.path.join(R, 'script', 'jp', 'ovl.tsv'), encoding='utf-8'):
        a, _, _, name, t = l.rstrip('\n').split('\t'); e = en.get(a)
        if e is None: miss += 1; continue
        if sorted(CODE.findall(t)) != sorted(CODE.findall(e)): warn.append((a, 'codes differ', t, e)); continue
        new[int(a, 16)] = un(e).encode('cp932')
    o, bad, moved, left, seg = ovl.apply(new, [(extra.ORG + CODEROOM, extra.SUBS - extra.ORG - CODEROOM)])
    r = nameentry.routine(extra.ORG, latin.widths()).ljust(0x100, b'\0'); assert len(r) == 0x100; r += savetitle.routine(extra.ORG + 0x100); assert len(r) <= CODEROOM; seg = r.ljust(CODEROOM, b'\0') + seg; o = bytearray(o); nameentry.apply(o, extra.ORG); savetitle.apply(o, extra.ORG + 0x100); warn += [('%x' % a, 'too long: %d of %d' % (n, r), x.decode('cp932')) for a, n, r, x in bad]
    print('strings', len(new), 'moved', moved, 'free bytes left', left, 'untranslated', miss, 'extra room used', len(seg))
    T, m, _ = tables.build(RAW); warn += [('table',) + x for x in sorted(m)]
    fonts, tabs = latin.build([RAW(2), RAW(3)])
    P, Q, sub, w = subs.build(tabs[2]); warn += w; seg = seg.ljust(extra.SUBS - extra.ORG, b'\0') + sub; print('movie subtitles', len(sub), 'bytes')
    for a, x in P: assert o[a - 0x280000 + 3] == 0x0C; struct.pack_into('<I', o, a - 0x280000, x)
    now, cs = subs.message(); assert len(cs) <= 0x38; o[0x28DC30 - 0x280000:0x28DC30 - 0x280000 + len(cs)] = cs
    for a, was, w in now: assert struct.unpack_from('<I', o, a - 0x280000)[0] == was, hex(a); struct.pack_into('<I', o, a - 0x280000, w)
    # All Voices compares the first 2,048 bytes of the main game disc's file index with the Japanese one; 16 bytes are the same in our English disc too (its program name is still checked)
    for a, w in ((0x293F00, 0x28C30800), (0x2944EC, 0x28E30800)): assert struct.unpack_from('<I', o, a - 0x280000)[0] == w; struct.pack_into('<I', o, a - 0x280000, w - 0x800 + 16)
    with open(os.path.join(R, 'work', 'warn.txt'), 'w', encoding='utf-8') as f: f.write(''.join('\t'.join(map(str, x)) + '\n' for x in warn))
    print(len(warn), 'warnings in work/warn.txt')
    if check: return
    import disc
    F = {1: bytes(o), 2: fonts[0], 3: fonts[1], **T, **pics.build()}; pickle.dump(F, open(os.path.join(R, 'work', 'built.pkl'), 'wb'))
    disc.write(files=F, elf=latin.patches(tabs) + [WIDE] + Q + extra.start(), plain=(1,), raw=extra.raw(seg)); print('test_j.iso written,', len(F), 'files')
if __name__ == '__main__': main('check' in sys.argv)

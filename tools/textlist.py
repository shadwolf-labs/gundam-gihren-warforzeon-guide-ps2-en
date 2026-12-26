"""Finds every Japanese string in the overlay (MKD file 0001) -> script/ovl_addr.tsv (address, room, may it move, symbol). Then: tools/ovl.py writes script/jp/ovl.tsv.
A string starts at a symbol, at a place a pointer aims at, or after a NUL inside a table of texts; kana, kanji, full-width signs and line breaks only."""
import bisect, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ovl
JP = re.compile('[\u3041-\u3096\u30a1-\u30fa\u4e00-\u9fff]')
OK = re.compile('[\u3000-\u30ff\u4e00-\u9fff\uff01-\uff5e\u2010-\u266f\u00a7-\u00f7\u0391-\u0451 -~\n\r\uffe5\uffe3]+')
def main():
    d, D, ref = ovl.info(); A = [x[0] for x in D]; out = []
    for m in re.finditer(rb'[^\0]{2,}', d[ovl.DATA - ovl.BASE:ovl.END - ovl.BASE]):
        for k in range(min(4, len(m[0]) - 1)):   # up to 3 bytes of other data may stand right before a text (flags, message numbers)
            t = None
            try: t = m[0][k:].decode('cp932')
            except UnicodeDecodeError: continue
            if k < 1 or m[0][k - 1] < 32 or m[0][k - 1] == 255:
                if (k < 1 or len(t) > 1) and JP.search(t) and OK.fullmatch(t): break
        else: continue
        a = ovl.DATA + m.start() + k
        i = bisect.bisect_right(A, a) - 1; v, z, n = D[i]
        if not JP.search(t) or not OK.fullmatch(t) or not (a == v or a in ref or a < v + z): continue
        kana = len(re.findall('[\u3041-\u30fa]', t)); two = len(re.findall('[^ -~\n]', t))
        if a not in ref and a != v and (z < 0x200 or two < 2): continue
        if len(t) * 2 != len(m[0]) - k and two < 3 and not kana: continue
        r, mv, _ = ovl.room(a); out.append('%x\t%d\t%d\t%s\n' % (a, r, mv, n))
    out += ['2fc2d8\t8\t1\tcounter\n', '2fc2e0\t10\t1\tcounter\n']   # "%0d名", "%0d部隊": too short for the rules above
    out += ['%x\t24\t0\tgunlist\n' % a for a in (0x2D9038, 0x2D9050, 0x2D9068)]   # army names in the save list and save titles
    open(os.path.join(ovl.R, 'script', 'ovl_addr.tsv'), 'w', encoding='utf-8', newline='\n').writelines(out); print(len(out), 'strings')
main()

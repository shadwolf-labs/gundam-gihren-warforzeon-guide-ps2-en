"""Subtitles over the movies, printed by the game's own font routine while the untouched movie plays (the main game's subs.py with this program's addresses).
Our code + times + texts lie in the extra memory (tools/extra.py) at ORG. Hooks (each a replaced jal): 0x28D8E0 PS2_MovieSetMovie -> open (which movie, picture 0);
0x132200 + 0x132288 GSYS_SetTransMovie (main program) -> count (one more picture shown); 0x28D8F4 PS2_MovieIsEnd -> tick (print the line of this picture).
Lines: script/subs/movies.json {"MOV00": [[start s, end s, "English"], ...]}, made by tools/subtime.py."""
import json, os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(HERE, 'ps2')]
from mipsasm import assemble
import extra
ORG, LIMIT = extra.SUBS, extra.ORG + extra.SIZE
FPS, N = 30000 / 1001, 86
BLOCK, BW = '\u25a0', 22   # the font's black square and its step (it leaves a thin gap, so chosen-place boxes are laid in four overlapping layers)
BOTTOM, MAXW, STEP = 404, 540, 24       # y of the lowest line (screen 640 x 448), widest line, line distance
ASM = """
open:   lw v0, 0(a0)
        lui v1, %hi(state)
        addiu v1, v1, %lo(state)
        sw v0, 0(v1)
        j 0x12ebb0
        sw zero, 4(v1)
count:  addiu sp, sp, -16
        sd ra, 0(sp)
        jal 0x13c380
        nop
        andi v1, v0, 0xff
        addiu a0, zero, 1
        bne v1, a0, cend
        nop
        lui a0, %hi(state)
        addiu a0, a0, %lo(state)
        lw v1, 4(a0)
        addiu v1, v1, 1
        sw v1, 4(a0)
cend:   ld ra, 0(sp)
        jr ra
        addiu sp, sp, 16
tick:   addiu sp, sp, -64
        sd ra, 0(sp)
        sd s0, 8(sp)
        sd s1, 16(sp)
        sd s2, 24(sp)
        sd s3, 32(sp)
        lui s0, %hi(state)
        addiu s0, s0, %lo(state)
        lw s1, 4(s0)
        lw v0, 0(s0)
        lui v1, %hi(0x2f8000)
        addiu v1, v1, %lo(0x2f8000)
        subu v0, v0, v1
        addiu v1, zero, 32
        divu v0, v1
        mflo v0
        sltiu v1, v0, 86
        beq v1, zero, tend
        sll v0, v0, 2
        lui v1, %hi(table)
        addiu v1, v1, %lo(table)
        addu v1, v1, v0
        lw s2, 0(v1)
        beq s2, zero, tend
        nop
next:   lhu v0, 0(s2)
        sltu v1, s1, v0
        bne v1, zero, tend
        lhu v0, 2(s2)
        sltu v1, s1, v0
        bne v1, zero, found
        nop
        b next
        addiu s2, s2, 16
found:  jal 0x1371e0
        nop
        jal 0x137340
        addiu a0, zero, 2
        jal line
        addiu s0, s2, 4
        jal line
        addiu s0, s2, 10
        lhu v0, 0(s2)
        addiu s2, s2, 16
        lhu v1, 0(s2)
        beq v0, v1, found
        nop
tend:   ld ra, 0(sp)
        ld s0, 8(sp)
        ld s1, 16(sp)
        ld s2, 24(sp)
        ld s3, 32(sp)
        addiu sp, sp, 64
        j 0x12f120
        nop
line:   addiu sp, sp, -32
        sd ra, 0(sp)
        sd s1, 8(sp)
        lhu v0, 0(s0)
        beq v0, zero, lend
        lui s1, %hi(pass)
        addiu s1, s1, %lo(pass)
lpass:  lhu v0, 0(s0)
        srl v0, v0, 14
        beq v0, zero, draw
        lbu a0, 2(s1)
        addiu v1, zero, 2
        beq v0, v1, box
        lbu v1, 3(s1)
        beq v1, zero, nextp
        nop
        b draw
        nop
box:    lb v1, 0(s1)
        addiu v0, zero, -2
        bne v1, v0, nextp
        nop
draw:
        addu a1, a0, zero
        jal 0x137460
        addu a2, a0, zero
        lb v0, 0(s1)
        lb v1, 1(s1)
        lhu a0, 0(s0)
        andi a0, a0, 0x3fff
        lhu a1, 2(s0)
        addu a0, a0, v0
        jal 0x137510
        addu a1, a1, v1
        lhu a0, 4(s0)
        lui v0, %hi(texts)
        addiu v0, v0, %lo(texts)
        sll a0, a0, 1
        jal 0x138350
        addu a0, a0, v0
nextp:  lbu v0, 3(s1)
        beq v0, zero, lpass
        addiu s1, s1, 4
lend:   ld ra, 0(sp)
        ld s1, 8(sp)
        jr ra
        addiu sp, sp, 32
reveal: lui at, 0x200
        lbu v0, -0x7c81(at)
        beq v0, zero, rdone
        addu a0, a3, zero
        addiu t0, zero, 4
        addu t1, zero, zero
rnext:  lbu v0, 0(a0)
        beq v0, zero, rcmp
        addiu a0, a0, 1
        addiu at, zero, 10
        bne v0, at, rchar
        sltiu at, v0, 0x80
        addiu t0, t0, -1
        beq t0, zero, rcmp
        nop
rchar:  bne at, zero, rnext
        addiu t1, t1, 1
        b rnext
        addiu a0, a0, 1
rcmp:   slt at, v1, t1
        beq at, zero, rdone
        nop
        addu v1, t1, zero
rdone:  sh v1, 0x42(s0)
        jr ra
        addu a0, v1, zero
        .align 4
state:  .word 0x2f8000, 0
pass:   .byte -2, 0, 0, 0
        .byte 2, 0, 0, 0
        .byte 0, -2, 0, 0
        .byte 0, 2, 0, 0
        .byte -1, -1, 0, 0
        .byte 1, 1, 0, 0
        .byte 0, 0, 0xf0, 1
"""
# Voiced messages (All Voices, from the main game's disc), as in the main game's subs.py. reveal: the first four lines at once when the voice starts, longer
# ones scroll on in time with the voice. charsize (MESSAGE_chk_charsize 0x28DC30): the original skipped ASCII, so English text appeared only at the end.
CHARSIZE = """
        lbu v1, 0(a0)
        beq v1, zero, czero
        addu v0, zero, zero
        srl v0, v1, 7
        addiu v0, v0, 1
czero:  jr ra
        nop
"""
def message():
    lab = assemble(ASM, origin=ORG, extern={'table': ORG, 'texts': ORG}, ee=True)[1]
    return [(0x28DD80, 0xA6030042, 0x0C000000 | lab['reveal'] >> 2), (0x28DD84, 0x86040042, 0), (0x28DE1C, 0x24630001, 0x24630004), (0x28DAAC, 0x00041843, 0x00041883), (0x28DAC4, 0x00031840, 0),
            (0x28DAD4, 0x00041880, 0x00041840), (0x28DAD8, 0x00641821, 0), (0x28DAE8, 0x00041880, 0x00041840), (0x28DAEC, 0x00641821, 0), (0x28DB00, 0x00041880, 0x00041840), (0x28DB04, 0x00641821, 0)], assemble(CHARSIZE, origin=0x28DC30, ee=True)[0]
def width(s, tab): return sum(tab[ord(c) - 32][1] for c in s)
def two(t, tab):
    """best split into one or two lines"""
    if '\n' in t: return t.split('\n')
    if width(t, tab) <= MAXW: return [t]
    w = t.split(' '); c = [(' '.join(w[:i]), ' '.join(w[i:])) for i in range(1, len(w))]
    return list(min(c, key=lambda p: max(width(p[0], tab), width(p[1], tab)) + (0 if width(p[0], tab) <= width(p[1], tab) else 15)))
def build(tab):
    """-> (overlay patches [(address, word)], main program patches [(address, bytes)], segment bytes, warnings)"""
    p = os.path.join(ROOT, 'script', 'subs', 'movies.json'); M = json.load(open(p, encoding='utf-8')); warn = []
    texts = bytearray(b'\0\0'); at = {}; cues = bytearray(); table = [0] * N
    def put(s):
        if s not in at:
            if len(texts) & 1: texts.append(0)
            at[s] = len(texts) // 2; texts.extend(s.replace('%', '%%').encode('cp932') + b'\0')
        return at[s]
    for i in range(N):
        n = 'MOV%02d' % i
        if not M.get(n): continue
        table[i] = len(cues) + 1; last = 0
        for a, b, t in M[n]:
            if t[:2] == '#@':   # lines in chosen places, each on a black box: '#@x,y,box width|English', x = c: centred; several at once: one a line; box width 0 = no box
                fa, fb = max(last, round(a * FPS)), round(b * FPS); last = fb; assert fb > fa, t
                for q in t.split('\n'):
                    pos, q = q[2:].split('|'); x, y, bw = pos.split(','); w = width(q, tab); k = -(-max(w + 16, int(bw)) // BW)
                    bx = 320 - k * BW // 2 if x == 'c' else int(x); tx = 320 - w // 2 if x == 'c' else bx + 8
                    if bw == '0': cues += struct.pack('<2H6H', fa, fb, 320 - w // 2, int(y), put(q), 0, 0, 0); continue
                    if bx < 24 or bx + k * BW > 616: warn.append(('subs', n, '%.1f' % a, 'box too wide', q))
                    y = int(y); K = put(BLOCK * k)
                    for dy in (-5, 2): cues += struct.pack('<2H6H', fa, fb, 0x8000 | bx, y + dy, K, 0x8000 | bx + 11, y + dy, K)
                    cues += struct.pack('<2H6H', fa, fb, 0x4000 | tx, y, put(q), 0, 0, 0)   # flags in x: 0x8000 = box (one black pass), 0x4000 = letters without outline: the game draws only some 3,500 signs per picture
                continue
            box = t[:1] == '#'; t = t.lstrip('#'); L = two(t, tab); fa, fb = max(last, round(a * FPS)), round(b * FPS); last = fb
            if len(L) > 2 or max(width(x, tab) for x in L) > MAXW + 30: warn.append(('subs', n, '%.1f' % a, 'too wide', t))
            if fb <= fa: warn.append(('subs', n, '%.1f' % a, 'no time', t)); continue
            y = [BOTTOM - STEP * (len(L) - 1 - k) for k in range(len(L))]; r = [(320 - width(x, tab) // 2, yy, put(x)) for x, yy in zip(L, y)] + [(0, 0, 0)]
            if box: assert len(L) == 1, t; k = -(-(width(L[0], tab) + 16) // BW); r = [(0x8000 | 320 - k * BW // 2, r[0][1], put(BLOCK * k)), r[0]]   # '#' = on a black box (one line)
            cues += struct.pack('<2H6H', fa, fb, *r[0], *r[1])
        cues += struct.pack('<8H', 0xFFFF, 0xFFFF, 0, 0, 0, 0, 0, 0)
    code, lab = assemble(ASM, origin=ORG, extern={'table': ORG, 'texts': ORG}, ee=True)
    T = (ORG + len(code) + 15) & ~15; C = (T + 4 * N + 15) & ~15; X = C + len(cues)
    code, lab = assemble(ASM, origin=ORG, extern={'table': T, 'texts': X}, ee=True)
    open(os.path.join(ROOT, 'work', 'state_addr.txt'), 'w').write('%x' % lab['state'])   # for poke tests: + 4 = picture number
    seg = (code.ljust(T - ORG, b'\0') + struct.pack('<%dI' % N, *[v and C + v - 1 for v in table])).ljust(C - ORG, b'\0') + bytes(cues) + bytes(texts)
    assert ORG + len(seg) <= LIMIT and len(texts) < 131072, len(seg)
    J = lambda l: 0x0C000000 | lab[l] >> 2
    return [(0x28D8E0, J('open')), (0x28D8F4, J('tick'))], [(a, struct.pack('<I', J('count'))) for a in (0x132200, 0x132288)], seg, warn

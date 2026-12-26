"""Save titles for the console's own memory card screen (icon.sys): it shows double-width letters only, so the finished title at 0x2FE640 is widened (33 letters at most,
first line 17). Hooked on the copy of the icon's name, which comes right after the title in all three save routines. Same idea as `wide` in the main game's tools/subs.py."""
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ps2'))
from mipsasm import assemble
WIDE = ''.join({"'": '\u2019', '"': '\u201d', '-': '\uff0d', '~': '\uff5e', '\\': '\uff3c', ' ': '\u3000'}.get(chr(c), chr(c + 0xFEE0)) for c in range(32, 127)).encode('cp932')
ASM = """
wide:   addiu sp, sp, -112
        sd ra, 96(sp)
        jal STRCPY
        nop
        lui a0, 0x30
        addiu a0, a0, -0x19c0
        addu a1, sp, zero
        addiu a2, sp, 66
        lui a3, %hi(widetab)
        addiu a3, a3, %lo(widetab)
wnext:  lbu v0, 0(a0)
        beq v0, zero, wback
        sltiu v1, v0, 0x80
        bne v1, zero, wone
        addiu v0, v0, -32
        lbu v0, 0(a0)
        lbu v1, 1(a0)
        b wput
        addiu a0, a0, 2
wone:   sll v0, v0, 1
        addu v0, v0, a3
        lbu v1, 1(v0)
        lbu v0, 0(v0)
        addiu a0, a0, 1
wput:   sb v0, 0(a1)
        sb v1, 1(a1)
        addiu a1, a1, 2
        bne a1, a2, wnext
        nop
wback:  sb zero, 0(a1)
        lui a0, 0x30
        addiu a0, a0, -0x19c0
        addu a1, sp, zero
wcopy:  lbu v0, 0(a1)
        sb v0, 0(a0)
        addiu a0, a0, 1
        bne v0, zero, wcopy
        addiu a1, a1, 1
        ld ra, 96(sp)
        jr ra
        addiu sp, sp, 112
widetab:
"""
def routine(origin): return bytes(assemble(ASM, origin=origin, extern=dict(STRCPY=0x1244A8), ee=True)[0]) + WIDE
def apply(o, at):
    for a, was, now in [(p, 0x0C04912A, 0x0C000000 | at >> 2) for p in (0x28877C, 0x2892CC, 0x289A24)] + [(p, 0x24020020, 0x24020022) for p in (0x2886F8, 0x289248, 0x2899A0)]:
        v = struct.unpack_from('<I', o, a - 0x280000)[0]; assert v == was, (hex(a), hex(v)); struct.pack_into('<I', o, a - 0x280000, now)

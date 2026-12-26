"""Name entry (character maker) with A-Z a-z: one byte a letter as in the English main game (which loads these characters), at most 7 as before.
Changes in SOH_NameMain / SOH_NameCursor / SOH_NameOpen of the overlay, and a small routine in the extra room that puts each letter in the middle of its box."""
import os, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ps2'))
from mipsasm import assemble
GRID = "ABCDEFGHIJKLMNOPQRSTUVWXYZ.-'!abcdefghijklmnopqrstuvwxyz?&, "   # 6 rows of 10; the last cell shows END, its value is never typed
# (address, was, now)
CODE = [
    (0x2AAC90, 0xA0430000, 0), (0x2AAC98, 0x24420002, 0x24420001), (0x2AACD0, 0x2862000E, 0x28620007), (0x2AACDC, 0x2462FFFE, 0x2462FFFF),   # a letter typed
    (0x2AAD14, 0x24060081, 0x24060020), (0x2AAD34, 0xA0440000, 0), (0x2AAD40, 0x24420002, 0x24420001), (0x2AAD78, 0x2862000E, 0x28620007), (0x2AAD84, 0x2462FFFE, 0x2462FFFF),   # space
    (0x2AADD4, 0x2462FFFE, 0x2462FFFF), (0x2AAE2C, 0x90830DA4, 0x90830DA3), (0x2AAE30, 0x24A20002, 0x24A20001), (0x2AAE44, 0xA0820DA3, 0), (0x2AAE48, 0x24840002, 0x24840001),   # delete
    (0x2AAEA8, 0x2442FFFE, 0x2442FFFF), (0x2AAEE4, 0x2442FFFE, 0x2442FFFF), (0x2AAF28, 0x2442FFFE, 0x2442FFFF),   # length, cursor left
    (0x2AAF64, 0x24620002, 0x24620001), (0x2AAF68, 0x2841000E, 0x28410007), (0x2AAF84, 0x24420002, 0x24420001), (0x2AAFC4, 0x24620002, 0x24620001), (0x2AAFC8, 0x2841000E, 0x28410007), (0x2AAFE4, 0x24420002, 0x24420001),   # cursor right
    (0x2AB308, 0x2903000E, 0x29030007), (0x2AB314, 0x2503FFFE, 0x2503FFFF),   # opening the screen with a name
    (0x2A9DB0, 0x24640029, 0x2464002D), (0x2A9E7C, 0x24840002, 0x24840001),   # letters in the middle of their cells; filled boxes counted one byte a letter
    (0x2AA118, 0x00073080, 0x24060016), (0x2AA11C, 0x00C73021, 0x00E63818), (0x2AA120, 0x00063040, 0), (0x2AA124, 0x00C73821, 0)]   # cursor = 22 dots a letter (li a2, 22; mult a3, a3, a2)
ASM = """
draw:   addiu sp, sp, -32
        sd ra, 0(sp)
        sd s0, 8(sp)
        move s0, zero
next:   lui v1, 0x30
        addu v1, v1, s0
        lbu v0, 0xc32(v1)
        beq v0, zero, done
        addiu v1, v0, -0x20
        sw v0, 16(sp)
        sll v1, v1, 1
        lui a0, %hi(widths)
        addu a0, a0, v1
        lhu a0, %lo(widths)(a0)
        srl a0, a0, 11
        addiu a1, zero, 22
        subu a0, a1, a0
        srl a0, a0, 1
        sll v1, s0, 4
        addu a0, a0, v1
        sll v1, s0, 2
        addu a0, a0, v1
        sll v1, s0, 1
        addu a0, a0, v1
        addiu a0, a0, 0x36
        jal HOME
        addiu a1, zero, 0x76
        jal PRINT
        addiu a0, sp, 16
        addiu s0, s0, 1
        slti v0, s0, 14
        bne v0, zero, next
        nop
done:   ld ra, 0(sp)
        ld s0, 8(sp)
        jr ra
        addiu sp, sp, 32
"""
def routine(origin, widths):
    """widths = address of the type 2 letter table in the main program (latin.widths)"""
    return bytes(assemble(ASM.replace('%lo(widths)(a0)', '%d(a0)' % ((widths & 0xFFFF ^ 0x8000) - 0x8000)), origin=origin, extern=dict(widths=widths, HOME=0x137510, PRINT=0x138350), ee=True)[0])
def apply(o, routine_at):
    """o = the overlay as a bytearray"""
    for a, was, now in CODE + [(0x2A9D28, 0x0C04E0D4, 0x0C000000 | routine_at >> 2)]:
        v = struct.unpack_from('<I', o, a - 0x280000)[0]; assert v == was, (hex(a), hex(v)); struct.pack_into('<I', o, a - 0x280000, now)
    assert len(GRID) == 60; o[0x2EF5E0 - 0x280000:0x2EF5E0 - 0x280000 + 120] = b''.join(c.encode() + b'\0' for c in GRID)
    o[0x2EF6E8 - 0x280000:0x2EF6E8 - 0x280000 + 6] = b'\x20\x20\x20\0\0\0'   # a name of nothing but spaces is refused

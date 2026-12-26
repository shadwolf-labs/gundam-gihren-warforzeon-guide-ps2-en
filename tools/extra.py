"""Extra memory at 0x310000-0x370000: first 64 KB our routines and texts, the rest the movie subtitles (between the overlay's end 0x301780 and the game's memory pool 0x400000; always zero in the original).
The console loads it with the program: the unused program header 5 (heap, size 0) points to it, its bytes lie over the ELF file's debug data."""
import struct
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "ps2"))
from mipsasm import assemble
ORG, SIZE, SUBS, FILE_OFF, PHDR = 0x310000, 0x60000, 0x320000, 0x7E900, 0x34 + 32 * 5
# The program's first loop clears 0x152D80-0x1FA0000: the same 11 instructions, but skipping our block
CLEAR = """
        lui v0, 0x15
        lui v1, 0x1fa
        addiu v0, v0, 0x2d80
        lui a0, 0x31
clr:    sq zero, 0(v0)
        addiu v0, v0, 16
        bne v0, a0, skip
        nop
        lui v0, 0x37
skip:   bne v0, v1, clr
        nop
"""
def start():
    b = bytes(assemble(CLEAR, origin=0x10011C, ee=True)[0]); assert len(b) == 44; return [(0x10011C, b)]
def raw(seg): return [(FILE_OFF, seg), (PHDR, struct.pack('<8I', 1, FILE_OFF, ORG, ORG, len(seg), (len(seg) + 127) & ~127, 7, 0x10))]

"""Which game this project is (Zeon Dokuritsu Sensouki - Kouryaku Shireisho, Bandai, SLPS-25212): the one place that names the original disc."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISO_NAME = "Kidou Senshi Gundam - Gihren no Yabou - Zeon Dokuritsu Sensouki - Kouryaku Shireisho (Japan).iso"   # CRC32 28428F7B, 2048-byte sectors
ORIGINAL = os.path.join(ROOT, ISO_NAME)
TEST = os.path.join(ROOT, "test_j.iso")    # the one test disc, rebuilt in place
BOOT = "SLPS_252.12"


def local_path(name, root=ROOT):
    return os.path.join(root, "work", "disc", *name.split("/"))

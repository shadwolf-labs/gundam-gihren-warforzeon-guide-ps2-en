"""English pictures of this disc. python tools/pics.py draws previews in work/pic_en; build() gives {file: new raw data}.
4-bit sheets are brightness maps (0-15); each cell (= pattern) with Japanese is cleared and its English drawn in the same place."""
import os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools'))
import mrg, ptns
RAW = lambda n: open(os.path.join(R, 'work', 'raw', '%04x.bin' % n), 'rb').read()
F = lambda n, s: ImageFont.truetype('C:/Windows/Fonts/%s.ttf' % n, s)
def cells(d, b):
    """{pattern: (place in d, [u, v, w, h, dx, dy] in 1/16 pixel)}"""
    g = d[b + 10]; p = b + 8 + ((3 + g + (sum(d[b + 11:b + 11 + g]) if d[b + 8] else 0) + 3) & ~3); t = p + 12
    return {i: (t + struct.unpack_from('<H', d, t + 2 * i)[0] + 2, list(struct.unpack_from('<4H2h', d, t + struct.unpack_from('<H', d, t + 2 * i)[0] + 2))) for i in range(d[b + 9])}
def words(text, font, h, w, least=0.5):
    """text as a mask, letters at height h (pixels of a capital), squeezed to width w"""
    S = 6; f = F(font, 100); c = f.getbbox('H'); f = F(font, max(8, round(100 * h * S / (c[3] - c[1])))); L = []
    for t in text.split('\n'):
        a = f.getbbox(t); c = f.getbbox('Hg'); im = Image.new('L', (a[2] - a[0] + 4 * S, c[3] - c[1] + 2 * S), 0); ImageDraw.Draw(im).text((2 * S - a[0], S - c[1]), t, 255, font=f)
        tw = im.width / S
        if tw > w: assert w / tw >= least, (text, 'squeezed to %.2f' % (w / tw)); tw = w
        L.append(im.resize((max(1, int(tw)), max(1, round(im.height / S))), Image.LANCZOS))
    return L
def place(W, H, L, gap=2, align='c', x0=1, y=None):
    m = Image.new('L', (W, H), 0); th = sum(i.height for i in L) + gap * (len(L) - 1); y = (H - th) // 2 if y is None else y
    for i in L: m.paste(i, ((W - i.width) // 2 if align == 'c' else x0, y)); y += i.height + gap
    return m
def ramp(m): return np.clip(np.round(np.asarray(m).astype(float) / 17), 0, 15).astype(np.uint8)
def grow(m, r): return m.filter(ImageFilter.MaxFilter(2 * r + 1))
def put(d, b, s, x):
    """picture x (TX...) into slot s of the PTNS at b (which must be the last picture of that PTNS)"""
    size = struct.unpack_from('<I', d, b + 4)[0]; y = ptns.enc0(x) if s[2] else x; assert all(q[1] <= s[1] for q in ptns.slots(d, b))
    y += bytes(-len(y) % 16); n = s[1] - b + len(y); p = d[b:b + 4] + struct.pack('<I', n) + d[b + 8:s[1]] + y; return p, size
def load(d, b):
    s = ptns.slots(d, b)[0]; x = bytearray(ptns.dec0(d, s[1]) if s[2] else d[s[1]:b + struct.unpack_from('<I', d, b + 4)[0]]); bits, w, h = struct.unpack_from('<HHH', x, 8)
    return s, x, bits, ptns.pixels(bytes(x), (0, bits, w, h)).copy()
def save(d, b, s, x, bits, px):
    if bits == 4: q = px.reshape(-1, 2); body = (q[:, 0] | q[:, 1] << 4).astype(np.uint8).tobytes()
    else: body = px.astype(np.uint8).tobytes()
    x[16:16 + len(body)] = body; return put(d, b, s, bytes(x))
def text(W, H, t, font, cap, align='c', x0=1, y=None, gap=2, least=.5): return np.asarray(place(W, H, words(t, font, cap, W - x0 - 1, least), gap, align, x0, y)).astype(float) / 255
def right(m):
    """push a line to the right edge of its box"""
    c = np.nonzero(m.max(0) > .1)[0]; return np.roll(m, m.shape[1] - 1 - int(c[-1]), 1)
def on(px, u, v, m, bg, ink):
    """text mask m over an even background bg, in the shade ink"""
    h, w = m.shape; px[v:v + h, u:u + w] = np.round(bg + (ink - bg) * m).astype(px.dtype)
def halo(m, r, blur, k): return np.clip(np.asarray(grow(Image.fromarray((m * 255).astype(np.uint8)), r).filter(ImageFilter.GaussianBlur(blur))) / 255. * k, 0, 1)
def metal(m, lo=12.6, parts=None):
    """title letters: 0-8 = black glow, 9-15 = dark grey to white, a little darker towards the foot of each line"""
    H = m.shape[0]; g = np.full(H, 15.)
    for a, z in parts or [(0, H)]: g[a:z] = np.interp(np.arange(z - a), [0, (z - a) * .45, z - a], [15, 15, lo])
    return np.where(m > .12, 8 + (g[:, None] - 8) * m, halo(m, 1, 2.6, 1.3) * 8).round().astype(np.uint8)
def title():
    """0005 first member: logo, name of this disc, credit + copyright"""
    d = member(5, 0); s, x, bits, px = load(d, 0); old = px.copy(); C = cells(d, 0); d = bytearray(d); px[0:230] = 0
    m = np.zeros((135, 455))
    for t, y, h, w in (("MOBILE SUIT GUNDAM  GIHREN'S AMBITION", 7, 12, 400), ('WAR FOR ZEON', 31, 40, 435), ('INDEPENDENCE', 83, 40, 435)):
        i = np.asarray(words(t, 'timesbd', h, w)[0]) / 255.; u = (455 - i.shape[1]) // 2; m[y:y + i.shape[0], u:u + i.shape[1]] = np.maximum(m[y:y + i.shape[0], u:u + i.shape[1]], i[:135 - y])
    px[0:135, 0:455] = metal(m, parts=[(0, 24), (30, 76), (82, 128), (128, 135)])
    px[135:185, 0:400] = metal(np.pad(text(380, 50, 'STRATEGY INSTRUCTIONS', 'timesbd', 26), ((0, 0), (10, 10))))
    m = text(479, 17, 'Translation by shadwolf-labs', 'arialbd', 9); px[188:205, 0:479] = metal(m, 15); px[205:226, 0:479] = old[209:230, 0:479]
    for i, k in {1: [0, 135, 400, 50, -65, 12], 2: [0, 188, 479, 38, 0, -17]}.items(): struct.pack_into('<4H2h', d, C[i][0], *[q * 16 for q in k])
    return save(bytes(d), 0, s, x, bits, px)
MENU = {1: 'Special Data', 2: 'Original Campaign Ver. 2', 3: 'Custom Character Entry', 4: 'Timeline', 5: 'All Voices', 6: 'Graphic Gallery', 7: 'Bonus Movies', 8: 'Gundam Puzzle'}
def box(d, b, i): return [k // 16 for k in cells(d, b)[i][1][:4]]
def menu():
    d = bytearray(RAW(8)); struct.pack_into('<H', d, cells(d, 0)[7][0] + 4, 152 * 16); d = bytes(d); s, x, bits, px = load(d, 0)   # the free place beside entry 7
    for i, t in MENU.items(): u, v, w, h = box(d, 0, i); px[v:v + h, u:u + w] = ramp((text(w, h, t, 'georgiab', 15, 'l', 10) * 255))
    return save(d, 0, s, x, bits, px)
def check():
    d = RAW(0x2C); s, x, bits, px = load(d, 0); on(px, 14, 44, text(370, 40, 'Checking the disc...', 'arial', 14), int(np.bincount(px[100:120, 20:380].ravel()).argmax()), 0); return save(d, 0, s, x, bits, px)
def rank():
    d = RAW(0x27B); s, x, bits, px = load(d, 0); u, v, w, h = box(d, 0, 21); px[v:v + h, u:u + w] = ramp(text(w, h, 'RANK', 'arialbd', 9, x0=0) * 255); return save(d, 0, s, x, bits, px)
def pz_title():
    d = member(0x298, 0); s, x, bits, px = load(d, 0); u, v = 421, 159; bg = int(np.bincount(px[v + 25:v + 100, u + 90:u + 200].ravel()).argmax())
    on(px, 446, 159, text(70, 21, 'Controls', 'arialbd', 9), 0, 15)
    for t, y in (('Grab / place', 191), ('Put back', 211), ('Rotate', 231), ('Help', 250)): on(px, 506, y - 9, text(112, 18, t, 'arial', 10, 'l', 2), bg, 15)
    return save(d, 0, s, x, bits, px)
STAGE = ['White Base', 'Zaku II', 'GM', 'Adzam', 'Big Zam', 'Magellan', 'Gundam', 'Elmeth', 'Mystery Gundam']
def pz_big():
    d = member(0x298, 3); s, x, bits, px = load(d, 0)
    for i, t in enumerate(STAGE):
        u, v, w, h = box(d, 0, i); g = h - 48; m = text(w, g, t, 'georgiab', 42, x0=0, least=.6); y = np.nonzero(m.max(1) > .5)[0]; r = np.interp(np.arange(g), [y[0], y[0] + 14, y[-1]], [15, 14, 4])
        px[v + 48:v + h, u:u + w] = np.where(m > .5, r[:, None], 0).round()
    return save(d, 0, s, x, bits, px)
def pz_small():
    d = member(0x298, 4); s, x, bits, px = load(d, 0)
    for i, t in enumerate(STAGE): u, v, w, h = box(d, 0, 20 + i); px[v + 25:v + h, u:u + w - 3] = ramp(right(text(w - 3, h - 25, t, 'arialbd', 13)) * 255)
    return save(d, 0, s, x, bits, px)
def pz_menu():
    d = member(0x298, 5); s, x, bits, px = load(d, 0); T = {0: 'Show Picture', 1: 'How to Play', 3: 'Resume'}
    for k, y in ((0, 30), (1, 72), (3, 155)): on(px, 18, y - 16, text(236, 32, T[k], 'arial', 14), 15, 0)
    for i, k in ((2, 0), (3, 1), (5, 3)): u, v, w, h = box(d, 0, i); on(px, u, v, text(w, h, T[k], 'arial', 14), 15, 0)
    on(px, 272 + 20, 44, text(356, 32, 'Give up?', 'arial', 14), int(np.bincount(px[80:120, 300:600].ravel()).argmax()), 0)
    for i, t in zip([8, 9, 10, 11, 12, 13, 14, 15, 16], STAGE):
        u, v, w, h = box(d, 0, i); a = px[v:v + h, u:u + w].copy(); c = np.nonzero(a.max(0))[0]; k = next(q for q, z in zip(c, c[1:]) if z - q > 20); st = a[:, c[0]:k + 1]
        m = words(t, 'georgiab', 25, 285)[0]; m = np.asarray(m) / 255.; n = np.zeros((h, m.shape[1] + 6)); y = np.nonzero(st.max(1))[0][0]; f = np.nonzero(m.max(1) > .5)[0][0]; e = min(h - y, m.shape[0] - f); n[y:y + e, 2:2 + m.shape[1]] = m[f:f + e]
        g = n > .5; sh = np.zeros_like(g)
        for q in (1, 2): sh |= np.roll(np.roll(g, q, 0), q, 1)
        ed = np.asarray(grow(Image.fromarray((g * 255).astype(np.uint8)), 1)) > 0
        nm = np.where(g, 1, np.where(sh, 15, np.where(ed, 7, 0))); new = np.zeros((h, w), np.uint8); L = st.shape[1] + 40 + nm.shape[1]; o = (w - L) // 2; new[:, o:o + st.shape[1]] = st; new[:, o + st.shape[1] + 40:o + L] = nm; px[v:v + h, u:u + w] = new
    u, v, w, h = box(d, 0, 17); B = px[v:v + h, u:u + w]; m = text(56, 22, 'Back', 'arialbd', 11); q = np.repeat(np.median(np.concatenate([B[8:30, 5:9], B[8:30, 57:61]], 1), 1)[:, None], 56, 1); lt = np.roll(np.roll(m, 1, 0), 1, 1); q = q + (15 - q) * lt * .8; B[8:30, 6:62] = (q + (1 - q) * m).round()
    return save(d, 0, s, x, bits, px)
def pz_help():
    d = member(0x298, 8); s, x, bits, px = load(d, 0); f = 'arial'; bg = 233
    on(px, 90, 8, text(330, 25, 'Gundam Puzzle: How to Play', 'arialbd', 13), 84, 255)
    on(px, 10, 44, text(498, 46, 'Move the pieces and put them in their right places at the top left.\nFill in the whole picture before the time runs out.', f, 11, gap=5), bg, 17)
    for i, (a, b) in enumerate((('button', 'Grab / place'), ('button', 'Put back'), ('R1 button', 'Rotate right'), ('L1 button', 'Rotate left'), ('Directional buttons', 'Move'), ('+ directional', 'Move fast'), ('START button', 'Help'))):
        y = [123, 142, 160, 178, 197, 215, 234][i]; u = 48 if i in (0, 1, 5) else 30; on(px, u, y - 9, text(166 - u, 18, a, f, 10, 'l', 2), bg, 17); on(px, 166, y - 10, text(114, 20, b, f, 10, 'l', 3), bg, 17)
    a = px[121:130, 434:492]; m = right(text(58, 9, 'White Base', 'arialbd', 6, x0=0)); g = np.repeat(np.sort(a, 1)[:, -12:].mean(1)[:, None], 58, 1); px[121:130, 434:492] = (g * (1 - m) + 3 * m).round()
    on(px, 10, 264, text(498, 50, 'Note: grab the frame around the pieces to select an area\nand move many pieces at once.', f, 11, gap=5), bg, 17)
    on(px, 246, 324, text(60, 34, 'OK', f, 14, 'l', 4), int(np.bincount(px[325:355, 20:200].ravel()).argmax()), 17); return save(d, 0, s, x, bits, px)
def menu_logo():
    """0006, the main menu's background: the dark logo at the lower left"""
    d = RAW(6); s, x, bits, px = load(d, 0); P = ptns.pal(d, 0)[0][:, :3].astype(float); im = P[px]; u, v, w, h = 26, 348, 284, 88; a = im.copy(); H = im.shape[0]
    e = np.asarray(Image.fromarray(im.round().astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(float); r = e[v:v + h, u:u + w]; yy, xx = np.mgrid[0:h, 0:w]; L, T = e[v:v + h, u - 1][:, None], e[v - 1, u:u + w][None]; Rr, Bo = e[v:v + h, u + w][:, None], e[v + h, u:u + w][None]
    fx, fy = (xx / (w - 1))[..., None], (yy / (h - 1))[..., None]; dl, dr, dt, db = [1 / (k + 1.) ** 2 for k in (xx, w - 1 - xx, yy, h - 1 - yy)]; tot = (dl + dr + dt + db)[..., None]; bg = (L * dl[..., None] + Rr * dr[..., None] + T * dt[..., None] + Bo * db[..., None]) / tot
    m = np.zeros((h, w))
    for t, y, c, ww in (("MOBILE SUIT GUNDAM  GIHREN'S AMBITION", 5, 8, 262), ('WAR FOR ZEON', 21, 24, 262), ('INDEPENDENCE', 52, 24, 262)): i = np.asarray(words(t, 'timesbd', c, ww)[0]) / 255.; k = (w - i.shape[1]) // 2; m[y:y + i.shape[0], k:k + i.shape[1]] = np.maximum(m[y:y + i.shape[0], k:k + i.shape[1]], i)
    g = (halo(m, 1, 2.5, 1.1) * .8)[..., None]; q = bg * (1 - g) + np.array([52, 48, 48]) * g; q = q * (1 - m[..., None]) + bg * .45 * m[..., None]
    q += (np.random.RandomState(1).rand(h, w, 1) - .5) * 5; f = q.reshape(-1, 1, 3); px[v:v + h, u:u + w] = np.concatenate([((f[k:k + 4096] - P[None]) ** 2).sum(2).argmin(1) for k in range(0, len(f), 4096)]).reshape(h, w)
    return save(d, 0, s, x, bits, px)
def member(n, i): d = RAW(n); o = mrg.split(d)[1] + [len(d)]; b = o[i]; return d[b:b + struct.unpack_from('<I', d, b + 4)[0]]
JOBS = {5: {0: title}, 6: menu_logo, 8: menu, 0x2C: check, 0x27B: rank, 0x298: {0: pz_title, 3: pz_big, 4: pz_small, 5: pz_menu, 8: pz_help}}
def build():
    """{file: whole new raw data}"""
    import script
    return {n: script.apply(RAW(n), {(i, 'raw'): f()[0] for i, f in j.items()}) if isinstance(j, dict) else j()[0] for n, j in JOBS.items()}
if __name__ == '__main__':
    o = os.path.join(R, 'work', 'pic_en'); os.makedirs(o, exist_ok=True)
    for n, j in JOBS.items():
        for i, f in (j.items() if isinstance(j, dict) else [(0, j)]):
            p, size = f(); s = ptns.slots(p, 0)[0]; _, _, bits, px = load(p, 0); im = ptns.picture(p, 0, s)[0] if n == 6 else Image.fromarray((px * (17 if bits == 4 else 1)).astype(np.uint8)); im.convert('RGB').save(os.path.join(o, '%04x_%d.png' % (n, i))); print('%04x %d %s: %d -> %d bytes' % (n, i, im.size, size, len(p)))

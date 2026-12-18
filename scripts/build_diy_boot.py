from pathlib import Path
import struct, zlib, hashlib

ROOT = Path(__file__).resolve().parent.parent
FW_DIR = ROOT / 'LCR-P1_Firmware_v1.2.0' / 'LCR-P1 Firmware v1.2.0' / 'Firmware File'
pl_src_path = FW_DIR / 'APP_LCR-P1-PL_V1.2.0_261111.bin'
diy_dst_path = FW_DIR / 'APP_LCR-P1-PL_DIY_V1.2.0_261111.bin'
preview_out = ROOT / 'boot_diy_preview.png'

BASE = 0x08001800
orig_pl = pl_src_path.read_bytes()
buf = bytearray(orig_pl)

# ============================================================
# 1. Build 96x18 two-color pixel art (Left 48x18 Magenta, Right 48x18 Cyan)
# ============================================================
W, H = 96, 18
canvas = [['.' for _ in range(W)] for _ in range(H)]

def blit(x0, y0, art, ch):
    for dy, line in enumerate(art):
        for dx, c in enumerate(line):
            if c == '#':
                canvas[y0 + dy][x0 + dx] = ch

D = [
    "########..",
    "#########.",
    "###....###",
    "###....###",
    "###....###",
    "###....###",
    "###....###",
    "###....###",
    "###....###",
    "###....###",
    "#########.",
    "########..",
]
I = [
    "######",
    "######",
    "..##..",
    "..##..",
    "..##..",
    "..##..",
    "..##..",
    "..##..",
    "..##..",
    "..##..",
    "######",
    "######",
]
Y = [
    "###....###",
    "###....###",
    "###....###",
    ".###..###.",
    "..######..",
    "...####...",
    "....##....",
    "....##....",
    "....##....",
    "....##....",
    "....##....",
    "....##....",
]
L = [
    "###......",
    "###......",
    "###......",
    "###......",
    "###......",
    "###......",
    "###......",
    "###......",
    "###......",
    "###......",
    "#########",
    "#########",
]
A = [
    "...####...",
    "..######..",
    ".###..###.",
    "###....###",
    "###....###",
    "##########",
    "##########",
    "###....###",
    "###....###",
    "###....###",
    "###....###",
    "###....###",
]
B = [
    "########..",
    "#########.",
    "###....###",
    "###....###",
    "###....###",
    "########..",
    "########..",
    "###....###",
    "###....###",
    "###....###",
    "#########.",
    "########..",
]

blit(1,  3, D, 'M')
blit(13, 3, I, 'M')
blit(21, 3, Y, 'M')
blit(62, 3, L, 'C')
blit(73, 3, A, 'C')
blit(85, 3, B, 'C')

iron_m = [
    "...........###",
    "..........####",
    ".........#####",
    "........#####.",
    ".......#####..",
    "......#####...",
    ".....#####....",
    "....####......",
    "...###........",
    "..##..........",
]
blit(34, 7, iron_m, 'M')

iron_c = [
    "........#...",
    "......#...#.",
    "......##....",
    "....####..#.",
    "...###......",
    "..###..#....",
    ".###........",
    "###.........",
    "##..........",
]
blit(48, 0, iron_c, 'C')

for y in range(H):
    assert set(canvas[y][:48]) <= {'.', 'M'}
    assert set(canvas[y][48:]) <= {'.', 'C'}

def encode_1bit_bmp(x_start, width, height, fg_char):
    out = bytearray(struct.pack('<BBHH', 0x00, 0x01, width, height))
    bpr = (width + 7) // 8
    for y in range(height):
        for bx in range(bpr):
            byte = 0
            for bit in range(8):
                px = bx * 8 + bit
                is_fg = (px < width) and (canvas[y][x_start + px] == fg_char)
                if not is_fg:
                    byte |= (1 << (7 - bit))
            out.append(byte)
    return bytes(out)

bmp_left  = encode_1bit_bmp(0,  48, 18, 'M')
bmp_right = encode_1bit_bmp(48, 48, 18, 'C')
assert len(bmp_left) == 114 and len(bmp_right) == 114

# ============================================================
# 2. Relocate Omega glyph to index 0 of Chinese table (0x0DCC2)
#    and set table count at 0x04540 from 58 (0x203A) -> 1 (0x2001)
# ============================================================
omega_glyph = orig_pl[0x0E01C:0x0E01C + 26]
assert omega_glyph[:2] == b'\xc5\xb7', 'Omega glyph mismatch!'
assert struct.unpack_from('<H', orig_pl, 0x04540)[0] == 0x203A, 'Expected MOVS R0, #58 at 0x04540'

struct.pack_into('<H', buf, 0x04540, 0x2001)
buf[0x0DCC2:0x0DCC2 + 26] = omega_glyph
buf[0x0DCDC:0x0E2A6] = b'\x00' * (0x0E2A6 - 0x0DCDC)

# ============================================================
# 3. Tiny Thumb-1 Assembler for Cortex-M0
# ============================================================
class ThumbAsm:
    def __init__(self, base_off):
        self.base_off = base_off
        self.code = bytearray()
        self.labels = {}
        self.fixups = []
        self.pool = []

    def pc(self): return self.base_off + len(self.code)
    def label(self, name): self.labels[name] = self.pc()
    def emit16(self, hw): self.code.extend(struct.pack('<H', hw & 0xFFFF))
    def push(self, regs, lr=False): self.emit16(0xB400 | (0x0100 if lr else 0) | sum(1 << r for r in regs))
    def pop(self, regs, pc=False): self.emit16(0xBC00 | (0x0100 if pc else 0) | sum(1 << r for r in regs))
    def sub_sp(self, n): self.emit16(0xB080 | (n // 4))
    def add_sp(self, n): self.emit16(0xB000 | (n // 4))
    def movs_i(self, rd, imm8): self.emit16(0x2000 | (rd << 8) | imm8)
    def mov_r(self, rd, rm): self.emit16(0x4600 | ((rd & 8) << 4) | (rm << 3) | (rd & 7))
    def adds_i3(self, rd, rn, imm3): self.emit16(0x1C00 | (imm3 << 6) | (rn << 3) | rd)
    def lsrs_i(self, rd, rm, imm5): self.emit16(0x0800 | ((imm5 & 31) << 6) | (rm << 3) | rd)
    def lsls_i(self, rd, rm, imm5): self.emit16(0x0000 | (imm5 << 6) | (rm << 3) | rd)
    def cmp_i(self, rn, imm8): self.emit16(0x2800 | (rn << 8) | imm8)
    def str_sp(self, rt, off): self.emit16(0x9000 | (rt << 8) | (off // 4))
    def ldrh_r(self, rt, rn, rm): self.emit16(0x5A00 | (rm << 6) | (rn << 3) | rt)

    def ldr_lit(self, rt, val_u32):
        name = f'_lit_{val_u32:08X}'
        if not any(lbl == name for _, lbl in self.pool):
            self.pool.append((val_u32, name))
        self.fixups.append((len(self.code), 'ldr_pc', (rt, name)))
        self.emit16(0x4800 | (rt << 8))

    def adr(self, rd, lbl):
        self.fixups.append((len(self.code), 'adr', (rd, lbl)))
        self.emit16(0xA000 | (rd << 8))

    def bl(self, target_off):
        self.fixups.append((len(self.code), 'bl', target_off))
        self.emit16(0xF000); self.emit16(0xF800)

    def bcc(self, cond, lbl):
        self.fixups.append((len(self.code), 'bcc', (cond, lbl)))
        self.emit16(0xD000 | (cond << 8))

    def align4(self):
        while (self.base_off + len(self.code)) % 4 != 0: self.code.append(0)

    def emit_pool(self):
        self.align4()
        for val, lbl in self.pool:
            self.label(lbl); self.code.extend(struct.pack('<I', val))

    def emit_data(self, lbl, data_bytes):
        self.align4(); self.label(lbl); self.code.extend(data_bytes)

    def finalize(self):
        for off, kind, arg in self.fixups:
            pc = self.base_off + off
            if kind == 'bl':
                tgt = self.labels[arg] if isinstance(arg, str) else arg
                diff = tgt - (pc + 4)
                S = (diff >> 24) & 1; I1 = (diff >> 23) & 1; I2 = (diff >> 22) & 1
                J1 = (~(I1 ^ S)) & 1; J2 = (~(I2 ^ S)) & 1
                hw1 = 0xF000 | (S << 10) | ((diff >> 12) & 0x3FF)
                hw2 = 0xD000 | (J1 << 13) | (1 << 12) | (J2 << 11) | ((diff >> 1) & 0x7FF)
                struct.pack_into('<HH', self.code, off, hw1, hw2)
            elif kind in ('ldr_pc', 'adr'):
                rt, lbl = arg
                diff = self.labels[lbl] - ((pc + 4) & ~3)
                assert 0 <= diff <= 1020 and diff % 4 == 0
                base_op = 0x4800 if kind == 'ldr_pc' else 0xA000
                struct.pack_into('<H', self.code, off, base_op | (rt << 8) | (diff // 4))
            elif kind == 'bcc':
                cond, lbl = arg
                diff = self.labels[lbl] - (pc + 4)
                struct.pack_into('<H', self.code, off, 0xD000 | (cond << 8) | ((diff // 2) & 0xFF))
        return bytes(self.code)

# ============================================================
# 4. Assemble boot_anim @ 0x0DCE0
# ============================================================
FN_BMP, FN_FILL, FN_STR, FN_DLY = 0x03E80, 0x03F40, 0x048C0, 0x08978

asm = ThumbAsm(0x0DCE0)
asm.push([4, 5, 6, 7], lr=True)
asm.sub_sp(12)
asm.movs_i(4, 0)
asm.ldr_lit(5, 0x0000F80F)
asm.ldr_lit(6, 0x000007FF)

def emit_logo_step(col_l, col_r, dly):
    asm.movs_i(0, 1); asm.str_sp(0, 4); asm.str_sp(4, 0)
    asm.adr(0, 'bmp_left'); asm.movs_i(1, 16); asm.movs_i(2, 14)
    if col_l == 'R5': asm.mov_r(3, 5)
    else: asm.ldr_lit(3, col_l)
    asm.bl(FN_BMP)
    asm.adr(0, 'bmp_right'); asm.movs_i(1, 64); asm.movs_i(2, 14)
    if col_r == 'R6': asm.mov_r(3, 6)
    else: asm.ldr_lit(3, col_r)
    asm.bl(FN_BMP)
    asm.movs_i(0, dly); asm.bl(FN_DLY)

emit_logo_step(0x00004004, 0x00000208, 60)
emit_logo_step(0x0000980A, 0x000004D3, 60)
emit_logo_step('R5',       'R6',       80)

def emit_fill(x1, y1, x2, y2, col_reg):
    asm.str_sp(col_reg, 0)
    asm.movs_i(0, x1); asm.movs_i(1, y1); asm.movs_i(2, x2); asm.movs_i(3, y2)
    asm.bl(FN_FILL)

emit_fill(16, 42, 20, 46, 5); emit_fill(17, 43, 19, 45, 4)
emit_fill(20, 43, 41, 45, 5); emit_fill(28, 45, 30, 48, 5)
emit_fill(87, 43, 108, 45, 6); emit_fill(108, 42, 112, 46, 6)
emit_fill(109, 43, 111, 45, 4); emit_fill(98, 45, 100, 48, 6)

asm.str_sp(4, 0); asm.movs_i(0, 12); asm.str_sp(0, 4); asm.str_sp(4, 8)
def emit_str(x, y, lbl, col_reg):
    asm.movs_i(0, x); asm.movs_i(1, y); asm.adr(2, lbl); asm.mov_r(3, col_reg); asm.bl(FN_STR)

asm.ldr_lit(7, 0x0000FFFF)
emit_str(46, 38, 'str_lcr', 6)
asm.movs_i(0, 80); asm.bl(FN_DLY)
emit_str(16, 58, 'str_d1', 6); emit_str(40, 58, 'str_ver', 7); emit_str(88, 58, 'str_d2', 6)
emit_str(28, 104, 'str_diy', 7)

emit_fill(12, 77, 116, 89, 7); emit_fill(13, 78, 115, 88, 4)

asm.movs_i(5, 0); asm.movs_i(6, 15); asm.adr(7, 'grad_tbl')
asm.label('bar_loop')
asm.lsrs_i(0, 5, 2); asm.lsls_i(0, 0, 1); asm.ldrh_r(0, 7, 0); asm.str_sp(0, 0)
asm.mov_r(0, 6); asm.movs_i(1, 80); asm.adds_i3(2, 6, 4); asm.movs_i(3, 86); asm.bl(FN_FILL)
asm.movs_i(0, 35); asm.bl(FN_DLY)
asm.adds_i3(6, 6, 5); asm.adds_i3(5, 5, 1); asm.cmp_i(5, 20); asm.bcc(11, 'bar_loop')

asm.movs_i(0, 200); asm.bl(FN_DLY); asm.movs_i(0, 150); asm.bl(FN_DLY)
emit_fill(0, 0, 128, 128, 4)
asm.add_sp(12); asm.pop([4, 5, 6, 7], pc=True)

asm.emit_pool()
asm.emit_data('grad_tbl', struct.pack('<5H', 0xF80F, 0xC017, 0x781F, 0x25FF, 0x07FF))
asm.emit_data('str_lcr',  b'LCR-P1\x00')
asm.emit_data('str_d1',   b'--- \x00')
asm.emit_data('str_ver',  b'PL 1.2.0\x00')
asm.emit_data('str_d2',   b' ---\x00')
asm.emit_data('str_diy',  b'Warsztat DIY\x00')
asm.emit_data('bmp_left',  bmp_left)
asm.emit_data('bmp_right', bmp_right)

blob = asm.finalize()
end_off = 0x0DCE0 + len(blob)
assert end_off <= 0x0E2A6
buf[0x0DCE0:end_off] = blob

tramp = ThumbAsm(0x0C684)
tramp.push([3], lr=True); tramp.bl(0x0DCE0); tramp.pop([3], pc=True)
buf[0x0C684:0x0C68C] = tramp.finalize()
buf[0x0C68C:0x0C710] = b'\x00' * (0x0C710 - 0x0C68C)

assert len(buf) == len(orig_pl) == 59324
diy_dst_path.write_bytes(buf)
print(f'Wrote {diy_dst_path} ({len(buf)} B, SHA256={hashlib.sha256(buf).hexdigest()})')

# ============================================================
# 5. Thumb-1 CPU Emulator verification + 128x128 PNG snapshot
# ============================================================
rom = diy_dst_path.read_bytes()
def rgb565_to_888(c):
    c &= 0xFFFF
    return (((c >> 11) & 31) * 255 // 31, ((c >> 5) & 63) * 255 // 63, (c & 31) * 255 // 31)

fb = [[(0, 0, 0) for _ in range(128)] for _ in range(128)]
snap = None; total_ms = 0
R = [0] * 16; SP_INIT = 0x20001800; LR_RET = 0x0800FFFF
R[13], R[14], R[15] = SP_INIT, LR_RET, BASE + 0x0C684
R[4], R[5], R[6], R[7] = 0xAAAA4444, 0xAAAA5555, 0xAAAA6666, 0xAAAA7777
stack = {}; flags = {'N': 0, 'Z': 0, 'V': 0}

def call_hook(tgt):
    global total_ms, snap
    if tgt == FN_BMP:
        off = R[0] - BASE; x, y, fg = R[1], R[2], R[3] & 0xFFFF
        bg, mode = stack.get(R[13], 0) & 0xFFFF, stack.get(R[13] + 4, 0)
        w, h = struct.unpack_from('<HH', rom, off + 2); bpr = (w + 7) // 8
        for dy in range(h):
            for dx in range(w):
                bit = (rom[off + 6 + dy * bpr + (dx // 8)] >> (7 - (dx % 8))) & 1
                if bit == 0: fb[y + dy][x + dx] = rgb565_to_888(fg)
                elif mode:   fb[y + dy][x + dx] = rgb565_to_888(bg)
    elif tgt == FN_FILL:
        x1, y1, x2, y2, col = R[0], R[1], R[2], R[3], stack.get(R[13], 0) & 0xFFFF
        if (x1, y1, x2, y2, col) == (0, 0, 128, 128, 0): snap = [row[:] for row in fb]
        c = rgb565_to_888(col)
        for yy in range(y1, y2):
            for xx in range(x1, x2): fb[yy][xx] = c
    elif tgt == FN_STR:
        x, y, off, fc = R[0], R[1], R[2] - BASE, R[3] & 0xFFFF
        bc, mode = stack.get(R[13], 0) & 0xFFFF, stack.get(R[13] + 8, 0)
        s = rom[off:rom.find(b'\x00', off, off + 64)].decode('ascii')
        cfg, cbg = rgb565_to_888(fc), rgb565_to_888(bc)
        for idx, ch in enumerate(s):
            g = 0x0D84E + (ord(ch) - 32) * 12
            for row in range(12):
                b = rom[g + row]
                for bit in range(6):
                    if (b >> bit) & 1: fb[y + row][x + idx * 6 + bit] = cfg
                    elif mode == 0:    fb[y + row][x + idx * 6 + bit] = cbg
    elif tgt == FN_DLY:
        total_ms += R[0]
    else:
        raise RuntimeError(f'Unexpected BL 0x{tgt:05X}')
    R[0], R[1], R[2], R[3] = 0xDEADBEE0, 0xDEADBEE1, 0xDEADBEE2, 0xDEADBEE3

steps = 0
while R[15] != LR_RET:
    steps += 1; assert steps < 5000
    pc_off = R[15] - BASE
    hw = struct.unpack_from('<H', rom, pc_off)[0]
    if (hw & 0xF800) == 0xF000:
        hw2 = struct.unpack_from('<H', rom, pc_off + 2)[0]
        S = (hw >> 10) & 1
        imm = (S << 24) | ((~(hw2 >> 13 ^ S) & 1) << 23) | ((~(hw2 >> 11 ^ S) & 1) << 22) | ((hw & 0x3FF) << 12) | ((hw2 & 0x7FF) << 1)
        if S: imm -= 1 << 25
        tgt = pc_off + 4 + imm
        if tgt == 0x0DCE0: R[14] = R[15] + 4; R[15] = BASE + tgt
        else: call_hook(tgt); R[15] += 4
        continue
    R[15] += 2
    if (hw & 0xFE00) == 0xB400:
        for r in reversed([r for r in range(8) if hw & (1 << r)] + ([14] if hw & 0x100 else [])):
            R[13] -= 4; stack[R[13]] = R[r]
    elif (hw & 0xFE00) == 0xBC00:
        for r in [r for r in range(8) if hw & (1 << r)] + ([15] if hw & 0x100 else []):
            R[r] = stack[R[13]]; R[13] += 4
    elif (hw & 0xFF80) == 0xB080: R[13] -= (hw & 0x7F) * 4
    elif (hw & 0xFF80) == 0xB000: R[13] += (hw & 0x7F) * 4
    elif (hw & 0xF800) == 0x2000: R[(hw >> 8) & 7] = hw & 0xFF
    elif (hw & 0xFF00) == 0x4600: R[((hw >> 7) & 1) << 3 | (hw & 7)] = R[(hw >> 3) & 0xF]
    elif (hw & 0xFE00) == 0x1C00: R[hw & 7] = (R[(hw >> 3) & 7] + ((hw >> 6) & 7)) & 0xFFFFFFFF
    elif (hw & 0xF800) == 0x0800: R[hw & 7] = (R[(hw >> 3) & 7] >> ((hw >> 6) & 31 or 32)) & 0xFFFFFFFF
    elif (hw & 0xF800) == 0x0000: R[hw & 7] = (R[(hw >> 3) & 7] << ((hw >> 6) & 31)) & 0xFFFFFFFF
    elif (hw & 0xF800) == 0x2800:
        a, b = R[(hw >> 8) & 7], hw & 0xFF; res = (a - b) & 0xFFFFFFFF
        flags['N'] = (res >> 31) & 1; flags['Z'] = int(res == 0); flags['V'] = (((a ^ b) & (a ^ res)) >> 31) & 1
    elif (hw & 0xF800) == 0x9000: stack[R[13] + (hw & 0xFF) * 4] = R[(hw >> 8) & 7]
    elif (hw & 0xFE00) == 0x5A00: R[hw & 7] = struct.unpack_from('<H', rom, R[(hw >> 3) & 7] + R[(hw >> 6) & 7] - BASE)[0]
    elif (hw & 0xF800) == 0x4800:
        addr = ((BASE + pc_off + 4) & ~3) + (hw & 0xFF) * 4
        R[(hw >> 8) & 7] = struct.unpack_from('<I', rom, addr - BASE)[0]
    elif (hw & 0xF800) == 0xA000: R[(hw >> 8) & 7] = ((BASE + pc_off + 4) & ~3) + (hw & 0xFF) * 4
    elif (hw & 0xF000) == 0xD000:
        imm = hw & 0xFF
        if imm & 0x80: imm -= 256
        if ((hw >> 8) & 0xF) == 11 and (flags['N'] != flags['V']):
            R[15] = BASE + pc_off + 4 + imm * 2
    else:
        raise RuntimeError(f'Unhandled 0x{hw:04X}')

assert R[13] == SP_INIT and (R[4], R[5], R[6], R[7]) == (0xAAAA4444, 0xAAAA5555, 0xAAAA6666, 0xAAAA7777)
assert snap is not None and all(px == (0, 0, 0) for row in fb for px in row)

def write_png(path, pixels, scale=4):
    h, w = len(pixels), len(pixels[0])
    raw = bytearray()
    for y in range(h):
        row = bytearray([0])
        for x in range(w): row.extend(list(pixels[y][x]) * scale)
        for _ in range(scale): raw.extend(row)
    def chunk(tag, d): return struct.pack('>I', len(d)) + tag + d + struct.pack('>I', zlib.crc32(tag + d) & 0xFFFFFFFF)
    ihdr = struct.pack('>IIBBBBB', w * scale, h * scale, 8, 2, 0, 0, 0)
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))

write_png(preview_out, snap, scale=4)
print(f'EMULATION PASSED! steps={steps}, boot_duration={total_ms}ms, preview={preview_out}')

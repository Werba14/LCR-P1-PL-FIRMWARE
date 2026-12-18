from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parent.parent
FW_DIR = ROOT / 'LCR-P1_Firmware_v1.2.0' / 'LCR-P1 Firmware v1.2.0' / 'Firmware File'
orig = (FW_DIR / 'APP_LCR-P1-EN_V1.2.0_261111.bin').read_bytes()
new  = (FW_DIR / 'APP_LCR-P1-PL_V1.2.0_261111.bin').read_bytes()

assert len(orig) == len(new) == 59324

def decode_bl(data, pc):
    if pc + 4 > len(data): return None
    hw1, hw2 = struct.unpack_from('<HH', data, pc)
    if (hw1 & 0xF800) == 0xF000 and (hw2 & 0xD000) == 0xD000:
        S = (hw1 >> 10) & 1
        imm = (S << 24) | ((~(hw2 >> 13 ^ S) & 1) << 23) | ((~(hw2 >> 11 ^ S) & 1) << 22) | ((hw1 & 0x3FF) << 12) | ((hw2 & 0x7FF) << 1)
        if S: imm -= 1 << 25
        return pc + 4 + imm
    return None

print('=== Verify all CenterX (0x00BEC) calls in patched firmware ===')
cx_count = 0
for i in range(0, len(new) - 4, 2):
    if decode_bl(new, i) == 0x00BEC:
        cx_count += 1
        r3 = None
        for k in range(max(0, i - 20), i, 2):
            hw = struct.unpack_from('<H', new, k)[0]
            if (hw & 0xFF00) == 0x2300: r3 = hw & 0xFF
        adr_s = None
        for k in range(i + 4, min(len(new) - 2, i + 36), 2):
            hw = struct.unpack_from('<H', new, k)[0]
            if (hw & 0xFF00) == 0xA200:
                adr_tgt = ((k + 4) & ~3) + (hw & 0xFF) * 4
                z = new.find(b'\x00', adr_tgt, adr_tgt + 64)
                adr_s = new[adr_tgt:z].decode('ascii')
                break
        ok = (r3 == len(adr_s))
        x = (128 - r3 * 6) // 2
        print(f'  [{"OK" if ok else "MISMATCH"}] 0x{i:05X}: R3={r3:2d} len={len(adr_s):2d} x={x:2d}..{x+len(adr_s)*6:3d} str={adr_s!r}')
        assert ok, f'CenterX mismatch at 0x{i:05X}: R3={r3}, str={adr_s!r}'
print(f'All {cx_count} CenterX calls verified OK!')

hw = struct.unpack_from('<H', new, 0x0B7A8)[0]
tgt = ((0x0B7A8 + 4) & ~3) + (hw & 0xFF) * 4
z = new.find(b'\x00', tgt, tgt + 32)
cal_s = new[tgt:z].decode('ascii')
assert tgt == 0x0B7F8 and cal_s == 'zworke testowa'
print(f'Calibration ADR 0x0B7A8 -> 0x{tgt:05X}: {cal_s!r} OK!')

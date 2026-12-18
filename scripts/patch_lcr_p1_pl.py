from pathlib import Path
import hashlib, struct

ROOT = Path(__file__).resolve().parent.parent
FW_DIR = ROOT / 'LCR-P1_Firmware_v1.2.0' / 'LCR-P1 Firmware v1.2.0' / 'Firmware File'
src_path = FW_DIR / 'APP_LCR-P1-EN_V1.2.0_261111.bin'
dst_path = FW_DIR / 'APP_LCR-P1-PL_V1.2.0_261111.bin'

orig = src_path.read_bytes()
buf = bytearray(orig)

# (offset, expected_orig_str, new_pl_str)
string_patches = [
    (0x00EFC, 'Low power',            'Slaba bat.'),
    (0x00F08, 's power off in',       'Wylaczy za  s'),
    (0x06760, 'Voltage Regulator',    'Dioda'),
    (0x06774, 'Diode',                'Zenera'),
    (0x0678C, '+/- Reverse',          'Odwrotna'),
    (0x06798, 'Insertion !',          'polaryz.!'),
    # IGBT (independent string at 0x0A978, not shared with JFET/MOSFET)
    (0x0A978, 'Field-Effect',         'Tranzystor'),
    (0x0A988, 'Tube-P-(IGBT)',        'Kanal P-(IGBT)'),
    (0x0A9A8, 'Tube-N-(IGBT)',        'Kanal N-(IGBT)'),
    # Status / Zener / IR
    (0x0ABD0, 'Test-In-Process',      'Trwa pomiar...'),
    (0x0ABE8, 'Voltage Regulation',   'Dioda'),
    (0x0ABFC, 'Diode',                'Zenera'),
    (0x0AC04, 'Unknown/No Component', 'Brak/Nieznany elem.'),
    (0x0AC1C, '/Or damaged',          '/Uszkodzony'),
    (0x0AC28, 'Infrared Decoding',    'Dekodowanie IR'),
    (0x0AC3C, '/Damaged',             '/Uszkodzony'),
    # BJT / JFET
    (0x0ADF0, 'Transistor(NPN)',      'Tranzystor(NPN)'),
    (0x0B104, 'Field-Effect',         'Tranz. polowy'),
    (0x0B114, 'Tube(N-jEFT)',         'Kanal N-(JFET)'),
    (0x0B300, 'Transistor(PNP)',      'Tranzystor(PNP)'),
    (0x0B618, 'Field-Effect',         'Tranz. polowy'),
    (0x0B628, 'Tube(P-JEFT)',         'Kanal P-(JFET)'),
    # Battery / Calibration
    (0x0B6E4, 'Battery',              'Bateria'),
    (0x0B7D4, 'Waiting',              'Czekaj'),
    (0x0B7DC, 'Calibration',          'Kalibracja'),
    (0x0B7E8, 'Please pull out',      'Prosze wyjac'),
    (0x0B7F8, 'the short connector',  'zworke testowa'),
    (0x0B80C, 'Please insert the',    'Prosze wlozyc'),
    (0x0B820, 'Calibration page',     'Strona kalibracji'),
    # Capacitor / Triac / Thyristor / IR
    (0x0BAF0, 'Capacitance',          'Kondensator'),
    (0x0BBCC, 'Thyristor(bothway)',   'Triak'),
    (0x0BC78, 'Thyristor(one way)',   'Tyrystor (SCR)'),
    (0x0BE30, 'Infrared Decoding',    'Dekodowanie IR'),
    (0x0BE44, 'Address Code',         'Kod adresu'),
    (0x0BE54, 'Command Code',         'Kod rozkazu'),
    # Diode / MOSFET
    (0x0C008, 'Diode',                'Dioda'),
    (0x0C3B4, 'Tube(P-E-MOS)',        'Kanal P-(E-MOS)'),
    (0x0C3C4, 'Field-Effect',         'Tranz. polowy'),
    (0x0C3E4, 'Tube(N-E-MOS)',        'Kanal N-(E-MOS)'),
    # Inductor / Resistor / Two diodes / Two resistors
    (0x0C64C, 'Inductor',             'Cewka'),
    (0x0C658, 'value:',               'Wart.:'),
    (0x0CBAC, 'Resistance',           'Rezystor'),
    (0x0CBB8, 'value:',               'Wart.:'),
    (0x0CD98, 'Two diode',            'Dwie diody'),
    (0x0D15C, 'Two Resistance',       'Dwa rezystory'),
    (0x0D16C, 'L_value:',             'L_wart.:'),
    (0x0D180, 'R_value:',             'R_wart.:'),
]

for off, old_s, new_s in string_patches:
    old_b = old_s.encode('ascii')
    new_b = new_s.encode('ascii')
    assert all(0x20 <= b <= 0x7E for b in new_b), f'Non-ASCII in {new_s!r}'
    end = orig.find(b'\x00', off, off + 64)
    assert end != -1 and orig[off:end] == old_b, f'Mismatch at 0x{off:05X}: expected {old_b!r}, got {orig[off:end]!r}'
    slot_end = end + 1
    while slot_end < len(orig) and (slot_end % 4 != 0) and orig[slot_end] == 0:
        slot_end += 1
    max_len = slot_end - off - 1
    assert len(new_b) <= max_len, f'String too long at 0x{off:05X}: {new_s!r} ({len(new_b)} > {max_len})'
    buf[off:slot_end] = new_b + b'\x00' * (slot_end - off - len(new_b))
    print(f'STR  0x{off:05X}: {old_s!r:22s} -> {new_s!r:22s} (len {len(new_b)}/{max_len})')

# Instruction patches: (pc, expected_hw, new_hw, description)
insn_patches = [
    # CenterX MOVS R3, #len updates (opcode 0x2300 | len)
    (0x00EB8, 0x2309, 0x2300 | len('Slaba bat.'),          'CenterX Slaba bat.'),
    (0x06686, 0x2311, 0x2300 | len('Dioda'),               'CenterX Dioda (Zener 1)'),
    (0x066A8, 0x2305, 0x2300 | len('Zenera'),              'CenterX Zenera (1)'),
    (0x0AA08, 0x2310, 0x2300 | len('Trwa pomiar...'),      'CenterX Trwa pomiar... (erase)'),
    (0x0AA60, 0x2312, 0x2300 | len('Dioda'),               'CenterX Dioda (Zener 2)'),
    (0x0AA7E, 0x2305, 0x2300 | len('Zenera'),              'CenterX Zenera (2)'),
    (0x0AA9A, 0x2310, 0x2300 | len('Trwa pomiar...'),      'CenterX Trwa pomiar... (draw 1)'),
    (0x0AAC2, 0x2314, 0x2300 | len('Brak/Nieznany elem.'), 'CenterX Brak/Nieznany elem. (1)'),
    (0x0AAE0, 0x230A, 0x2300 | len('/Uszkodzony'),         'CenterX /Uszkodzony (1)'),
    (0x0AB02, 0x2311, 0x2300 | len('Dekodowanie IR'),      'CenterX Dekodowanie IR (1)'),
    (0x0AB2C, 0x2312, 0x2300 | len('Dioda'),               'CenterX Dioda (Zener 3)'),
    (0x0AB4A, 0x2305, 0x2300 | len('Zenera'),              'CenterX Zenera (3)'),
    (0x0AB6E, 0x2310, 0x2300 | len('Trwa pomiar...'),      'CenterX Trwa pomiar... (draw 2)'),
    (0x0AB96, 0x2314, 0x2300 | len('Brak/Nieznany elem.'), 'CenterX Brak/Nieznany elem. (2)'),
    (0x0ABB4, 0x230A, 0x2300 | len('/Uszkodzony'),         'CenterX /Uszkodzony (2)'),
    (0x0AE4E, 0x230C, 0x2300 | len('Tranz. polowy'),       'CenterX Tranz. polowy (N-JFET)'),
    (0x0AE72, 0x230C, 0x2300 | len('Kanal N-(JFET)'),      'CenterX Kanal N-(JFET)'),
    (0x0B362, 0x230C, 0x2300 | len('Tranz. polowy'),       'CenterX Tranz. polowy (P-JFET)'),
    (0x0B386, 0x230C, 0x2300 | len('Kanal P-(JFET)'),      'CenterX Kanal P-(JFET)'),
    (0x0B7B4, 0x2310, 0x2300 | len('Strona kalibracji'),   'CenterX Strona kalibracji'),
    (0x0BB4A, 0x2312, 0x2300 | len('Triak'),               'CenterX Triak'),
    (0x0BBF6, 0x2312, 0x2300 | len('Tyrystor (SCR)'),      'CenterX Tyrystor (SCR)'),
    (0x0BD24, 0x2311, 0x2300 | len('Dekodowanie IR'),      'CenterX Dekodowanie IR (2)'),
    (0x0C054, 0x230D, 0x2300 | len('Kanal P-(E-MOS)'),     'CenterX Kanal P-(E-MOS)'),
    (0x0C098, 0x230C, 0x2300 | len('Tranz. polowy'),       'CenterX Tranz. polowy (MOS)'),
    (0x0C144, 0x230D, 0x2300 | len('Kanal N-(E-MOS)'),     'CenterX Kanal N-(E-MOS)'),
    (0x0C432, 0x230A, 0x2300 | len('Cewka'),               'CenterX Cewka'),
    (0x0C9EC, 0x230A, 0x2300 | len('Rezystor'),            'CenterX Rezystor'),
    (0x0CC38, 0x2309, 0x2300 | len('Dwie diody'),          'CenterX Dwie diody'),
    (0x0CF1A, 0x230E, 0x2300 | len('Dwa rezystory'),       'CenterX Dwa rezystory'),

    # IGBT fixed-X centering (128px screen, 6px/char)
    (0x0A712, 0x200A, 0x2022, 'MOVS R0, #34 (center Tranzystor for P-IGBT)'),
    (0x0A7E8, 0x200A, 0x2022, 'MOVS R0, #34 (center Tranzystor for N-IGBT)'),
    (0x0A728, 0x200A, 0x2016, 'MOVS R0, #22 (center Kanal P/N-(IGBT))'),

    # Calibration second prompt: ADR R2, 0x0B7FC -> ADR R2, 0x0B7F8 ('zworke testowa')
    (0x0B7A8, 0xA214, 0xA213, 'ADR R2 -> 0x0B7F8 (zworke testowa)'),

    # Low-power countdown: center 'Wylaczy za  s' at x=25 and place red digit at x=91
    (0x00EDC, 0x2016, 0x2019, 'MOVS R0, #25 (x for Wylaczy za  s)'),
    (0x0A1A0, 0x2029, 0x205B, 'MOVS R0, #91 (x for countdown digit)'),
    (0x0A1C4, 0x2029, 0x205B, 'MOVS R0, #91 (x for countdown 0 digit)'),
]

for pc, exp_hw, new_hw, desc in insn_patches:
    got = struct.unpack_from('<H', orig, pc)[0]
    assert got == exp_hw, f'Insn mismatch at 0x{pc:05X}: expected 0x{exp_hw:04X}, got 0x{got:04X}'
    struct.pack_into('<H', buf, pc, new_hw)
    print(f'INSN 0x{pc:05X}: 0x{exp_hw:04X} -> 0x{new_hw:04X}  ({desc})')

assert len(buf) == len(orig) == 59324
dst_path.write_bytes(buf)
print('\nWrote:', dst_path)
print('Size:', len(buf), 'bytes')
print('Orig SHA256:', hashlib.sha256(orig).hexdigest())
print('New  SHA256:', hashlib.sha256(buf).hexdigest())

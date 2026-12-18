"""
Multi-language firmware builder & verifier for FNIRSI LCR-P1 v1.2.0.

Builds:
  - APP_LCR-P1-PL_V1.2.0_261111.bin     (Polish with native diacritics, stock logo)
  - APP_LCR-P1-PL_DIY_V1.2.0_261111.bin (Polish with native diacritics + DIY LAB boot animation)
  - APP_LCR-P1-DE_V1.2.0_261111.bin     (German with native umlauts)
  - APP_LCR-P1-FR_V1.2.0_261111.bin     (French with native accents)
  - APP_LCR-P1-ES_V1.2.0_261111.bin     (Spanish with native accents)
  - APP_LCR-P1-UA_V1.2.0_261111.bin     (Ukrainian with full Cyrillic)
  - APP_LCR-P1-IT_V1.2.0_261111.bin     (Italian with native accents)
  - APP_LCR-P1-PT_V1.2.0_261111.bin     (Portuguese with native accents)
  - APP_LCR-P1-CZ_V1.2.0_261111.bin     (Czech with native diacritics)
  - APP_LCR-P1-TR_V1.2.0_261111.bin     (Turkish with native characters)
  - APP_LCR-P1-RU_V1.2.0_261111.bin     (Russian with full Cyrillic)

Architecture:
  - Relocates the sole used 12x12 glyph (Omega, 0xC5 0xB7, 26 bytes) to 0x0E28C..0x0E2A5,
    updates its table pointer at 0x0460C -> 0x0800FA8C and loop limit at 0x04540 -> 1.
  - Because the native 6x12 ASCII font (0x0D84E..0x0DCC1, codes 0x20..0x7E) ends right at
    0x0DCC2 and LCD_ShowChar uses unsigned (byte - 32) * 12 without an upper bound,
    custom 6x12 glyphs placed at 0x0DCC2+ are addressed natively as 1-byte codes 0x7F+.
  - Keeps exact file size (59,324 bytes), leaving calibration data at 0x0800FFD0 untouched.
"""

from pathlib import Path
import hashlib
import struct
import zlib

ROOT = Path(__file__).resolve().parent.parent
FW_DIR = ROOT / 'LCR-P1_Firmware_v1.2.0' / 'LCR-P1 Firmware v1.2.0' / 'Firmware File'
EN_PATH = FW_DIR / 'APP_LCR-P1-EN_V1.2.0_261111.bin'
BASE = 0x08001800

ORIG = EN_PATH.read_bytes()
assert len(ORIG) == 59324

# ============================================================
# 1. Custom 6x12 glyph definitions (matching native 0x0D84E font)
# ============================================================
def make_glyph(rows12):
    assert len(rows12) == 12
    out = bytearray()
    for r in rows12:
        assert len(r) == 6
        b = 0
        for bit, ch in enumerate(r):
            if ch == '#':
                b |= (1 << bit)
        out.append(b)
    return bytes(out)

def get_ascii_glyph(ch):
    off = 0x0D84E + (ord(ch) - 32) * 12
    return ORIG[off:off + 12]

def dump_glyph_rows(g):
    return [''.join('#' if (b >> bit) & 1 else '.' for bit in range(6)) for b in g]

def derive(base_ch, overrides):
    rows = dump_glyph_rows(get_ascii_glyph(base_ch))
    for r_idx, pat in overrides.items():
        rows[r_idx] = pat
    return make_glyph(rows)

CUSTOM_GLYPHS = {
    # --- Polish ---
    'ą': derive('a', {10: '....#.', 11: '...##.'}),
    'ć': derive('c', {2: '...#..', 3: '..#...'}),
    'ę': derive('e', {10: '...#..', 11: '..##..'}),
    'ł': derive('l', {3: '..##..', 4: '..#...', 5: '.##...'}),
    'ń': derive('n', {2: '...#..', 3: '..#...'}),
    'ó': derive('o', {2: '...#..', 3: '..#...'}),
    'ś': derive('s', {2: '...#..', 3: '..#...'}),
    'ź': derive('z', {2: '...#..', 3: '..#...'}),
    'ż': derive('z', {3: '..##..'}),
    'Ą': derive('A', {10: '....#.', 11: '...##.'}),
    'Ć': derive('C', {0: '...#..', 1: '..#...'}),
    'Ę': derive('E', {10: '...#..', 11: '..##..'}),
    'Ł': derive('L', {5: '.##...', 6: '##....'}),
    'Ń': derive('N', {0: '...#..', 1: '..#...'}),
    'Ó': derive('O', {0: '...#..', 1: '..#...'}),
    'Ś': derive('S', {0: '...#..', 1: '..#...'}),
    'Ź': derive('Z', {0: '...#..', 1: '..#...'}),
    'Ż': derive('Z', {0: '..##..'}),

    # --- German ---
    'ä': derive('a', {3: '.#..#.'}),
    'ö': derive('o', {3: '.#..#.'}),
    'ü': derive('u', {3: '.#..#.'}),
    'Ä': derive('A', {0: '.#..#.'}),
    'Ö': derive('O', {0: '.#..#.'}),
    'Ü': derive('U', {0: '.#..#.'}),
    'ß': make_glyph([
        '......', '..##..', '.#..#.', '.#..#.', '.#.#..', '.#..#.',
        '.#..#.', '.#..#.', '.#..#.', '.#.##.', '.#....', '......',
    ]),

    # --- French & Spanish ---
    'é': derive('e', {2: '...#..', 3: '..#...'}),
    'è': derive('e', {2: '.#....', 3: '..#...'}),
    'ê': derive('e', {2: '..#...', 3: '.#.#..'}),
    'à': derive('a', {2: '.#....', 3: '..#...'}),
    'á': derive('a', {2: '...#..', 3: '..#...'}),
    'í': make_glyph([
        '......', '......', '...#..', '..#...', '......', '.##...',
        '..#...', '..#...', '..#...', '.###..', '......', '......',
    ]),
    'ú': derive('u', {2: '...#..', 3: '..#...'}),
    'ù': derive('u', {2: '.#....', 3: '..#...'}),
    'ô': derive('o', {2: '..#...', 3: '.#.#..'}),
    'î': make_glyph([
        '......', '......', '..#...', '.#.#..', '......', '.##...',
        '..#...', '..#...', '..#...', '.###..', '......', '......',
    ]),
    'ç': derive('c', {10: '...#..', 11: '..##..'}),
    'ñ': derive('n', {2: '.##.#.', 3: '#..##.'}),
    'É': derive('E', {0: '...#..', 1: '..#...'}),
    'À': derive('A', {0: '.#....', 1: '..#...'}),
    '¡': make_glyph([
        '......', '......', '..#...', '......', '..#...', '..#...',
        '..#...', '..#...', '..#...', '..#...', '......', '......',
    ]),

    # --- Italian / Portuguese ---
    'ì': make_glyph([
        '......', '......', '.#....', '..#...', '......', '.##...',
        '..#...', '..#...', '..#...', '.###..', '......', '......',
    ]),
    'ò': derive('o', {2: '.#....', 3: '..#...'}),
    'â': derive('a', {2: '..#...', 3: '.#.#..'}),
    'ã': derive('a', {2: '.##.#.', 3: '#..##.'}),
    'õ': derive('o', {2: '.##.#.', 3: '#..##.'}),

    # --- Czech (CZ) ---
    'č': derive('c', {2: '.#.#..', 3: '..#...'}),
    'ď': derive('d', {1: '....#.', 2: '...#..'}),
    'ě': derive('e', {2: '.#.#..', 3: '..#...'}),
    'ň': derive('n', {2: '.#.#..', 3: '..#...'}),
    'ř': derive('r', {2: '.#.#..', 3: '..#...'}),
    'š': derive('s', {2: '.#.#..', 3: '..#...'}),
    'ť': derive('t', {1: '....#.', 2: '...#..'}),
    'ů': derive('u', {2: '..#...', 3: '.#.#..', 4: '..#...'}),
    'ý': derive('y', {2: '...#..', 3: '..#...'}),
    'ž': derive('z', {2: '.#.#..', 3: '..#...'}),
    'Č': derive('C', {0: '.#.#..', 1: '..#...'}),
    'Ž': derive('Z', {0: '.#.#..', 1: '..#...'}),

    # --- Turkish (TR) ---
    'ğ': derive('g', {2: '.#.#..', 3: '..#...'}),
    'ı': make_glyph([
        '......', '......', '......', '......', '......', '.##...',
        '..#...', '..#...', '..#...', '.###..', '......', '......',
    ]),
    'İ': derive('I', {0: '..#...'}),
    'ş': derive('s', {10: '...#..', 11: '..##..'}),
    'Ç': derive('C', {10: '...#..', 11: '..##..'}),
    'Ş': derive('S', {10: '...#..', 11: '..##..'}),

    # --- Additional Russian Cyrillic (RU) ---
    'Ё': derive('E', {0: '.#..#.'}),
    'Ы': make_glyph(['......','......','#....#','#....#','#....#','###..#','#..#.#','#..#.#','#..#.#','###..#','......','......']),
    'Ъ': make_glyph(['......','......','##....','.#....','.#....','.###..','.#..#.','.#..#.','.#..#.','.###..','......','......']),
    'Э': make_glyph(['......','......','.###..','#...#.','....#.','..###.','....#.','....#.','#...#.','.###..','......','......']),
    'ё': derive('e', {3: '.#..#.'}),
    'ы': make_glyph(['......','......','......','......','......','#....#','#....#','###..#','#..#.#','###..#','......','......']),
    'ъ': make_glyph(['......','......','......','......','......','##....','.#....','.###..','.#..#.','.###..','......','......']),
    'э': make_glyph(['......','......','......','......','......','.###..','....#.','..###.','....#.','.###..','......','......']),

    # --- Ukrainian Cyrillic (uppercase) ---
    'Б': make_glyph(['......','......','#####.','#.....','#.....','####..','#...#.','#...#.','#...#.','####..','......','......']),
    'Г': make_glyph(['......','......','#####.','#...#.','#.....','#.....','#.....','#.....','#.....','###...','......','......']),
    'Ґ': make_glyph(['......','....#.','#####.','#.....','#.....','#.....','#.....','#.....','#.....','###...','......','......']),
    'Д': make_glyph(['......','......','..###.','.#..#.','.#..#.','.#..#.','.#..#.','.#..#.','.#..#.','######','#....#','......']),
    'Є': make_glyph(['......','......','..###.','.#..#.','#.....','####..','#.....','#.....','.#..#.','..###.','......','......']),
    'Ж': make_glyph(['......','......','#.#.#.','#.#.#.','.#.#..','..#...','.#.#..','#.#.#.','#.#.#.','#.#.#.','......','......']),
    'З': make_glyph(['......','......','.###..','#...#.','....#.','..##..','....#.','....#.','#...#.','.###..','......','......']),
    'И': make_glyph(['......','......','#...#.','#...#.','#..##.','#.#.#.','##..#.','#...#.','#...#.','#...#.','......','......']),
    'Ї': make_glyph(['.#..#.','......','.###..','..#...','..#...','..#...','..#...','..#...','..#...','.###..','......','......']),
    'Й': make_glyph(['..#.#.','......','#...#.','#...#.','#..##.','#.#.#.','##..#.','#...#.','#...#.','#...#.','......','......']),
    'Л': make_glyph(['......','......','..###.','.#..#.','.#..#.','.#..#.','.#..#.','.#..#.','.#..#.','#...#.','......','......']),
    'П': make_glyph(['......','......','#####.','#...#.','#...#.','#...#.','#...#.','#...#.','#...#.','#...#.','......','......']),
    'У': make_glyph(['......','......','#...#.','#...#.','#...#.','.#..#.','..###.','....#.','#...#.','.###..','......','......']),
    'Ф': make_glyph(['......','......','..#...','.###..','#.#.#.','#.#.#.','#.#.#.','.###..','..#...','..#...','......','......']),
    'Ц': make_glyph(['......','......','#...#.','#...#.','#...#.','#...#.','#...#.','#...#.','#...#.','######','.....#','......']),
    'Ч': make_glyph(['......','......','#...#.','#...#.','#...#.','#...#.','.####.','....#.','....#.','....#.','......','......']),
    'Ш': make_glyph(['......','......','#.#.#.','#.#.#.','#.#.#.','#.#.#.','#.#.#.','#.#.#.','#.#.#.','#####.','......','......']),
    'Щ': make_glyph(['......','......','#.#.#.','#.#.#.','#.#.#.','#.#.#.','#.#.#.','#.#.#.','#.#.#.','######','.....#','......']),
    'Ь': make_glyph(['......','......','#.....','#.....','#.....','####..','#...#.','#...#.','#...#.','####..','......','......']),
    'Ю': make_glyph(['......','......','#..##.','#.#..#','#.#..#','###..#','#.#..#','#.#..#','#.#..#','#..##.','......','......']),
    'Я': make_glyph(['......','......','.####.','#...#.','#...#.','.####.','..#.#.','.#..#.','#...#.','#...#.','......','......']),

    # --- Ukrainian Cyrillic (lowercase) ---
    'б': make_glyph(['......','......','...##.','.##...','#.....','####..','#...#.','#...#.','#...#.','.###..','......','......']),
    'в': make_glyph(['......','......','......','......','......','####..','#...#.','####..','#...#.','####..','......','......']),
    'г': make_glyph(['......','......','......','......','......','#####.','#.....','#.....','#.....','#.....','......','......']),
    'ґ': make_glyph(['......','......','......','......','....#.','#####.','#.....','#.....','#.....','#.....','......','......']),
    'д': make_glyph(['......','......','......','......','......','..###.','.#..#.','.#..#.','.#..#.','######','#....#','......']),
    'є': make_glyph(['......','......','......','......','......','..###.','.#....','####..','.#....','..###.','......','......']),
    'ж': make_glyph(['......','......','......','......','......','#.#.#.','.#.#..','..#...','.#.#..','#.#.#.','......','......']),
    'з': make_glyph(['......','......','......','......','......','.###..','....#.','..##..','....#.','.###..','......','......']),
    'и': make_glyph(['......','......','......','......','......','#...#.','#..##.','#.#.#.','##..#.','#...#.','......','......']),
    'ї': make_glyph(['......','......','......','.#..#.','......','..#...','..#...','..#...','..#...','.###..','......','......']),
    'й': make_glyph(['......','......','......','.#.#..','......','#...#.','#..##.','#.#.#.','##..#.','#...#.','......','......']),
    'к': make_glyph(['......','......','......','......','......','.#..#.','.#.#..','.##...','.#.#..','.#..#.','......','......']),
    'л': make_glyph(['......','......','......','......','......','..###.','.#..#.','.#..#.','.#..#.','#...#.','......','......']),
    'м': make_glyph(['......','......','......','......','......','#...#.','##.##.','#.#.#.','#...#.','#...#.','......','......']),
    'н': make_glyph(['......','......','......','......','......','#...#.','#...#.','#####.','#...#.','#...#.','......','......']),
    'п': make_glyph(['......','......','......','......','......','#####.','#...#.','#...#.','#...#.','#...#.','......','......']),
    'т': make_glyph(['......','......','......','......','......','#####.','..#...','..#...','..#...','..#...','......','......']),
    'у': make_glyph(['......','......','......','......','......','#...#.','#...#.','.#..#.','..###.','....#.','#...#.','.###..']),
    'ф': make_glyph(['......','......','......','......','..#...','.###..','#.#.#.','#.#.#.','.###..','..#...','..#...','......']),
    'ц': make_glyph(['......','......','......','......','......','#...#.','#...#.','#...#.','#...#.','######','.....#','......']),
    'ч': make_glyph(['......','......','......','......','......','#...#.','#...#.','.####.','....#.','....#.','......','......']),
    'ш': make_glyph(['......','......','......','......','......','#.#.#.','#.#.#.','#.#.#.','#.#.#.','#####.','......','......']),
    'щ': make_glyph(['......','......','......','......','......','#.#.#.','#.#.#.','#.#.#.','#.#.#.','######','.....#','......']),
    'ь': make_glyph(['......','......','......','......','......','#.....','#.....','####..','#...#.','####..','......','......']),
    'ю': make_glyph(['......','......','......','......','......','#..##.','#.#..#','###..#','#.#..#','#..##.','......','......']),
    'я': make_glyph(['......','......','......','......','......','.####.','#...#.','.####.','.#..#.','#...#.','......','......']),
}

# Cyrillic letters visually identical to native Latin glyphs
CYR_HOMOGLYPHS = {
    'А':'A', 'В':'B', 'Е':'E', 'І':'I', 'К':'K', 'М':'M', 'Н':'H', 'О':'O', 'Р':'P', 'С':'C', 'Т':'T', 'Х':'X',
    'а':'a', 'е':'e', 'і':'i', 'о':'o', 'р':'p', 'с':'c', 'х':'x',
}

# ============================================================
# 2. Firmware string slot definitions & CenterX instruction sites
# ============================================================
# Each logical key maps to (list_of_(offset, expected_orig_str), list_of_(centerx_pc, expected_hw))
SLOTS = {
    'low_power':    ([(0x00EFC, 'Low power')], [(0x00EB8, 0x2309)]),
    'power_off_in': ([(0x00F08, 's power off in')], []),
    'zener_l1':     ([(0x06760, 'Voltage Regulator'), (0x0ABE8, 'Voltage Regulation')],
                     [(0x06686, 0x2311), (0x0AA60, 0x2312), (0x0AB2C, 0x2312)]),
    'zener_l2':     ([(0x06774, 'Diode'), (0x0ABFC, 'Diode')],
                     [(0x066A8, 0x2305), (0x0AA7E, 0x2305), (0x0AB4A, 0x2305)]),
    'rev_l1':       ([(0x0678C, '+/- Reverse')], []),
    'rev_l2':       ([(0x06798, 'Insertion !')], []),
    'igbt_l1':      ([(0x0A978, 'Field-Effect')], []),
    'igbt_p':       ([(0x0A988, 'Tube-P-(IGBT)')], []),
    'igbt_n':       ([(0x0A9A8, 'Tube-N-(IGBT)')], []),
    'testing':      ([(0x0ABD0, 'Test-In-Process')],
                     [(0x0AA08, 0x2310), (0x0AA9A, 0x2310), (0x0AB6E, 0x2310)]),
    'unknown_l1':   ([(0x0AC04, 'Unknown/No Component')],
                     [(0x0AAC2, 0x2314), (0x0AB96, 0x2314)]),
    'unknown_l2a':  ([(0x0AC1C, '/Or damaged')], [(0x0AAE0, 0x230A)]),
    'unknown_l2b':  ([(0x0AC3C, '/Damaged')], [(0x0ABB4, 0x230A)]),
    'ir_title':     ([(0x0AC28, 'Infrared Decoding'), (0x0BE30, 'Infrared Decoding')],
                     [(0x0AB02, 0x2311), (0x0BD24, 0x2311)]),
    'ir_addr':      ([(0x0BE44, 'Address Code')], []),
    'ir_cmd':       ([(0x0BE54, 'Command Code')], []),
    'bjt_npn':      ([(0x0ADF0, 'Transistor(NPN)')], [(0x0AC6C, 0x230F)]),
    'bjt_pnp':      ([(0x0B300, 'Transistor(PNP)')], [(0x0B170, 0x230F)]),
    'fet_l1':       ([(0x0B104, 'Field-Effect'), (0x0B618, 'Field-Effect'), (0x0C3C4, 'Field-Effect')],
                     [(0x0AE4E, 0x230C), (0x0B362, 0x230C), (0x0C098, 0x230C)]),
    'jfet_n':       ([(0x0B114, 'Tube(N-jEFT)')], [(0x0AE72, 0x230C)]),
    'jfet_p':       ([(0x0B628, 'Tube(P-JEFT)')], [(0x0B386, 0x230C)]),
    'mos_p':        ([(0x0C3B4, 'Tube(P-E-MOS)')], [(0x0C054, 0x230D)]),
    'mos_n':        ([(0x0C3E4, 'Tube(N-E-MOS)')], [(0x0C144, 0x230D)]),
    'battery':      ([(0x0B6E4, 'Battery')], [(0x0B66E, 0x2307)]),
    'cal_wait':     ([(0x0B7D4, 'Waiting')], []),
    'cal_doing':    ([(0x0B7DC, 'Calibration')], []),
    'cal_pull':     ([(0x0B7E8, 'Please pull out')], []),
    'cal_short':    ([(0x0B7F8, 'the short connector')], []),
    'cal_insert':   ([(0x0B80C, 'Please insert the')], []),
    'cal_page':     ([(0x0B820, 'Calibration page')], [(0x0B7B4, 0x2310)]),
    'cap':          ([(0x0BAF0, 'Capacitance')], [(0x0B862, 0x230B)]),
    'triac':        ([(0x0BBCC, 'Thyristor(bothway)')], [(0x0BB4A, 0x2312)]),
    'scr':          ([(0x0BC78, 'Thyristor(one way)')], [(0x0BBF6, 0x2312)]),
    'diode':        ([(0x0C008, 'Diode')], [(0x0BE8C, 0x2305)]),
    'two_diode':    ([(0x0CD98, 'Two diode')], [(0x0CC38, 0x2309)]),
    'inductor':     ([(0x0C64C, 'Inductor')], [(0x0C432, 0x230A)]),
    'resistor':     ([(0x0CBAC, 'Resistance')], [(0x0C9EC, 0x230A)]),
    'two_resistor': ([(0x0D15C, 'Two Resistance')], [(0x0CF1A, 0x230E)]),
    'val_lbl':      ([(0x0C658, 'value:'), (0x0CBB8, 'value:')], []),
    'l_val_lbl':    ([(0x0D16C, 'L_value:')], []),
    'r_val_lbl':    ([(0x0D180, 'R_value:')], []),
}

# Screen max widths (in 6px chars) for fixed-position labels next to values
SCREEN_LIMITS = {
    'unknown_l1': 21,
    'ir_addr': 12,
    'ir_cmd': 12,
    'val_lbl': 6,
    'l_val_lbl': 8,
    'r_val_lbl': 8,
}

# ============================================================
# 3. Language packs (PL, DE, FR, ES, UK)
# ============================================================
LANGUAGES = {
    'PL': {
        'filename': 'APP_LCR-P1-PL_V1.2.0_261111.bin',
        'power_off_digit_idx': 11, # "Wyłączy za  s" -> digit at char index 11
        'strings': {
            'low_power':    'Słaba bat.',
            'power_off_in': 'Wyłączy za  s',
            'zener_l1':     'Dioda',
            'zener_l2':     'Zenera',
            'rev_l1':       'Odwrotna',
            'rev_l2':       'polaryz.!',
            'igbt_l1':      'Tranzystor',
            'igbt_p':       'Kanał P-(IGBT)',
            'igbt_n':       'Kanał N-(IGBT)',
            'testing':      'Trwa pomiar...',
            'unknown_l1':   'Brak/Nieznany elem.',
            'unknown_l2a':  '/Uszkodzony',
            'unknown_l2b':  '/Uszkodzony',
            'ir_title':     'Dekodowanie IR',
            'ir_addr':      'Kod adresu',
            'ir_cmd':       'Kod rozkazu',
            'bjt_npn':      'Tranzystor(NPN)',
            'bjt_pnp':      'Tranzystor(PNP)',
            'fet_l1':       'Tranz. polowy',
            'jfet_n':       'Kanał N-(JFET)',
            'jfet_p':       'Kanał P-(JFET)',
            'mos_p':        'Kanał P-(E-MOS)',
            'mos_n':        'Kanał N-(E-MOS)',
            'battery':      'Bateria',
            'cal_wait':     'Czekaj',
            'cal_doing':    'Kalibracja',
            'cal_pull':     'Proszę wyjąć',
            'cal_short':    'zworkę testową',
            'cal_insert':   'Proszę włożyć',
            'cal_page':     'Strona kalibracji',
            'cap':          'Kondensator',
            'triac':        'Triak',
            'scr':          'Tyrystor (SCR)',
            'diode':        'Dioda',
            'two_diode':    'Dwie diody',
            'inductor':     'Cewka',
            'resistor':     'Rezystor',
            'two_resistor': 'Dwa rezystory',
            'val_lbl':      'Wart.:',
            'l_val_lbl':    'L_wart.:',
            'r_val_lbl':    'R_wart.:',
        },
    },
    'DE': {
        'filename': 'APP_LCR-P1-DE_V1.2.0_261111.bin',
        'power_off_digit_idx': 7, # "Aus in  s" -> digit at index 7
        'strings': {
            'low_power':    'Akku leer',
            'power_off_in': 'Aus in  s',
            'zener_l1':     'Zener-',
            'zener_l2':     'Diode',
            'rev_l1':       'Falsch',
            'rev_l2':       'gepolt !',
            'igbt_l1':      'Transistor',
            'igbt_p':       'P-Kanal (IGBT)',
            'igbt_n':       'N-Kanal (IGBT)',
            'testing':      'Messung läuft',
            'unknown_l1':   'Kein/Unbek. Bauteil',
            'unknown_l2a':  '/Defekt',
            'unknown_l2b':  '/Defekt',
            'ir_title':     'IR-Dekodierung',
            'ir_addr':      'Adresscode',
            'ir_cmd':       'Befehlscode',
            'bjt_npn':      'Transistor(NPN)',
            'bjt_pnp':      'Transistor(PNP)',
            'fet_l1':       'Feldeffekt',
            'jfet_n':       'N-Kanal (JFET)',
            'jfet_p':       'P-Kanal (JFET)',
            'mos_p':        'P-Kanal (E-MOS)',
            'mos_n':        'N-Kanal (E-MOS)',
            'battery':      'Akku',
            'cal_wait':     'Warten',
            'cal_doing':    'Kalibrier.',
            'cal_pull':     'Bitte entfernen',
            'cal_short':    'Prüfbrücke',
            'cal_insert':   'Bitte einstecken',
            'cal_page':     'Kalibrierung',
            'cap':          'Kondensator',
            'triac':        'Triac',
            'scr':          'Thyristor (SCR)',
            'diode':        'Diode',
            'two_diode':    'Doppeldiode',
            'inductor':     'Spule',
            'resistor':     'Widerstand',
            'two_resistor': '2 Widerstände',
            'val_lbl':      'Wert:',
            'l_val_lbl':    'L_Wert:',
            'r_val_lbl':    'R_Wert:',
        },
    },
    'FR': {
        'filename': 'APP_LCR-P1-FR_V1.2.0_261111.bin',
        'power_off_digit_idx': 11, # "Arrêt dans  s" -> digit at index 11
        'strings': {
            'low_power':    'Bat. faible',
            'power_off_in': 'Arrêt dans  s',
            'zener_l1':     'Diode',
            'zener_l2':     'Zener',
            'rev_l1':       'Polarité',
            'rev_l2':       'inversée !',
            'igbt_l1':      'Transistor',
            'igbt_p':       'Canal P-(IGBT)',
            'igbt_n':       'Canal N-(IGBT)',
            'testing':      'Test en cours',
            'unknown_l1':   'Inconnu/Aucun comp.',
            'unknown_l2a':  '/Endommagé',
            'unknown_l2b':  '/Endommagé',
            'ir_title':     'Décodage IR',
            'ir_addr':      'Code adresse',
            'ir_cmd':       'Code cmd.',
            'bjt_npn':      'Transistor(NPN)',
            'bjt_pnp':      'Transistor(PNP)',
            'fet_l1':       'Effet de champ',
            'jfet_n':       'Canal N-(JFET)',
            'jfet_p':       'Canal P-(JFET)',
            'mos_p':        'Canal P-(E-MOS)',
            'mos_n':        'Canal N-(E-MOS)',
            'battery':      'Batt.',
            'cal_wait':     'Attente',
            'cal_doing':    'Calibrage',
            'cal_pull':     'Retirez le',
            'cal_short':    'cavalier de test',
            'cal_insert':   'Insérez le',
            'cal_page':     'Calibration',
            'cap':          'Condensat.',
            'triac':        'Triac',
            'scr':          'Thyristor (SCR)',
            'diode':        'Diode',
            'two_diode':    '2 Diodes',
            'inductor':     'Inductance',
            'resistor':     'Résistance',
            'two_resistor': '2 Résistances',
            'val_lbl':      'Val.:',
            'l_val_lbl':    'Val. L:',
            'r_val_lbl':    'Val. R:',
        },
    },
    'ES': {
        'filename': 'APP_LCR-P1-ES_V1.2.0_261111.bin',
        'power_off_digit_idx': 11, # "Apagado en  s" -> digit at index 11
        'strings': {
            'low_power':    'Bat. baja',
            'power_off_in': 'Apagado en  s',
            'zener_l1':     'Diodo',
            'zener_l2':     'Zener',
            'rev_l1':       '¡Polaridad',
            'rev_l2':       'invertida!',
            'igbt_l1':      'Transistor',
            'igbt_p':       'Canal P-(IGBT)',
            'igbt_n':       'Canal N-(IGBT)',
            'testing':      'Midiendo...',
            'unknown_l1':   'Sin elem./Desconoc.',
            'unknown_l2a':  '/Dañado',
            'unknown_l2b':  '/Dañado',
            'ir_title':     'Decodificación IR',
            'ir_addr':      'Cód. direcc.',
            'ir_cmd':       'Cód. comando',
            'bjt_npn':      'Transistor(NPN)',
            'bjt_pnp':      'Transistor(PNP)',
            'fet_l1':       'Efecto campo',
            'jfet_n':       'Canal N-(JFET)',
            'jfet_p':       'Canal P-(JFET)',
            'mos_p':        'Canal P-(E-MOS)',
            'mos_n':        'Canal N-(E-MOS)',
            'battery':      'Batería',
            'cal_wait':     'Espere',
            'cal_doing':    'Calibrando',
            'cal_pull':     'Retire el',
            'cal_short':    'puente de prueba',
            'cal_insert':   'Inserte el',
            'cal_page':     'Calibración',
            'cap':          'Condensador',
            'triac':        'Triac',
            'scr':          'Tiristor (SCR)',
            'diode':        'Diodo',
            'two_diode':    'Diodo doble',
            'inductor':     'Bobina',
            'resistor':     'Resistencia',
            'two_resistor': '2 Resistencias',
            'val_lbl':      'Valor:',
            'l_val_lbl':    'L_valor:',
            'r_val_lbl':    'R_valor:',
        },
    },
    'UA': {
        'filename': 'APP_LCR-P1-UA_V1.2.0_261111.bin',
        'power_off_digit_idx': 10, # "Вимкн. за  с" -> digit at index 10
        'strings': {
            'low_power':    'Розряджено',
            'power_off_in': 'Вимкн. за  с',
            'zener_l1':     'Діод',
            'zener_l2':     'Зенера',
            'rev_l1':       'Зворотна',
            'rev_l2':       'полярн.!',
            'igbt_l1':      'Транзистор',
            'igbt_p':       'Канал P-(IGBT)',
            'igbt_n':       'Канал N-(IGBT)',
            'testing':      'Тестування...',
            'unknown_l1':   'Немає/Невідомий',
            'unknown_l2a':  '/Несправний',
            'unknown_l2b':  '/Несправний',
            'ir_title':     'Декодування ІЧ',
            'ir_addr':      'Код адреси',
            'ir_cmd':       'Код команди',
            'bjt_npn':      'Транзистор(NPN)',
            'bjt_pnp':      'Транзистор(PNP)',
            'fet_l1':       'Польовий',
            'jfet_n':       'Канал N-(JFET)',
            'jfet_p':       'Канал P-(JFET)',
            'mos_p':        'Канал P-(E-MOS)',
            'mos_n':        'Канал N-(E-MOS)',
            'battery':      'Батарея',
            'cal_wait':     'Чекайте',
            'cal_doing':    'Калібрув.',
            'cal_pull':     'Вийміть',
            'cal_short':    'тест. перемичку',
            'cal_insert':   'Вставте',
            'cal_page':     'Калібрування',
            'cap':          'Конденсатор',
            'triac':        'Симістор',
            'scr':          'Тиристор (SCR)',
            'diode':        'Діод',
            'two_diode':    'Два діоди',
            'inductor':     'Котушка',
            'resistor':     'Резистор',
            'two_resistor': 'Два резистори',
            'val_lbl':      'Знач.:',
            'l_val_lbl':    'L_знач.:',
            'r_val_lbl':    'R_знач.:',
        },
    },
    'IT': {
        'filename': 'APP_LCR-P1-IT_V1.2.0_261111.bin',
        'power_off_digit_idx': 10, # "Spegne in  s" -> digit at index 10
        'strings': {
            'low_power':    'Bat. bassa',
            'power_off_in': 'Spegne in  s',
            'zener_l1':     'Diodo',
            'zener_l2':     'Zener',
            'rev_l1':       'Polarità',
            'rev_l2':       'invertita!',
            'igbt_l1':      'Transistor',
            'igbt_p':       'Canale P-(IGBT)',
            'igbt_n':       'Canale N-(IGBT)',
            'testing':      'Test in corso',
            'unknown_l1':   'Nessun comp./Ignoto',
            'unknown_l2a':  '/Guasto',
            'unknown_l2b':  '/Guasto',
            'ir_title':     'Decodifica IR',
            'ir_addr':      'Cod. indir.',
            'ir_cmd':       'Cod. comando',
            'bjt_npn':      'Transistor(NPN)',
            'bjt_pnp':      'Transistor(PNP)',
            'fet_l1':       'Effetto campo',
            'jfet_n':       'Canale N-(JFET)',
            'jfet_p':       'Canale P-(JFET)',
            'mos_p':        'Can. P-(E-MOS)',
            'mos_n':        'Can. N-(E-MOS)',
            'battery':      'Batt.',
            'cal_wait':     'Attesa',
            'cal_doing':    'Calibraz.',
            'cal_pull':     'Rimuovere il',
            'cal_short':    'ponticello test',
            'cal_insert':   'Inserire il',
            'cal_page':     'Calibrazione',
            'cap':          'Condensat.',
            'triac':        'Triac',
            'scr':          'Tiristore (SCR)',
            'diode':        'Diodo',
            'two_diode':    '2 Diodi',
            'inductor':     'Induttanza',
            'resistor':     'Resistore',
            'two_resistor': '2 Resistori',
            'val_lbl':      'Val.:',
            'l_val_lbl':    'Val. L:',
            'r_val_lbl':    'Val. R:',
        },
    },
    'PT': {
        'filename': 'APP_LCR-P1-PT_V1.2.0_261111.bin',
        'power_off_digit_idx': 11, # "Desliga em  s" -> digit at index 11
        'strings': {
            'low_power':    'Bat. fraca',
            'power_off_in': 'Desliga em  s',
            'zener_l1':     'Diodo',
            'zener_l2':     'Zener',
            'rev_l1':       'Polaridade',
            'rev_l2':       'invertida!',
            'igbt_l1':      'Transistor',
            'igbt_p':       'Canal P-(IGBT)',
            'igbt_n':       'Canal N-(IGBT)',
            'testing':      'Testando...',
            'unknown_l1':   'Sem comp./Desconh.',
            'unknown_l2a':  '/Danificado',
            'unknown_l2b':  '/Danificado',
            'ir_title':     'Decodificação IR',
            'ir_addr':      'Cód. ender.',
            'ir_cmd':       'Cód. comando',
            'bjt_npn':      'Transistor(NPN)',
            'bjt_pnp':      'Transistor(PNP)',
            'fet_l1':       'Efeito de campo',
            'jfet_n':       'Canal N-(JFET)',
            'jfet_p':       'Canal P-(JFET)',
            'mos_p':        'Canal P-(E-MOS)',
            'mos_n':        'Canal N-(E-MOS)',
            'battery':      'Bateria',
            'cal_wait':     'Aguarde',
            'cal_doing':    'Calibrando',
            'cal_pull':     'Remova o',
            'cal_short':    'jumper de teste',
            'cal_insert':   'Insira o',
            'cal_page':     'Calibração',
            'cap':          'Capacitor',
            'triac':        'Triac',
            'scr':          'Tiristor (SCR)',
            'diode':        'Diodo',
            'two_diode':    'Diodo duplo',
            'inductor':     'Indutor',
            'resistor':     'Resistor',
            'two_resistor': '2 Resistores',
            'val_lbl':      'Valor:',
            'l_val_lbl':    'L_valor:',
            'r_val_lbl':    'R_valor:',
        },
    },
    'CZ': {
        'filename': 'APP_LCR-P1-CZ_V1.2.0_261111.bin',
        'power_off_digit_idx': 9, # "Vypne za  s" -> digit at index 9
        'strings': {
            'low_power':    'Slabá bat.',
            'power_off_in': 'Vypne za  s',
            'zener_l1':     'Zenerova',
            'zener_l2':     'dioda',
            'rev_l1':       'Opačná',
            'rev_l2':       'polarita !',
            'igbt_l1':      'Tranzistor',
            'igbt_p':       'Kanál P-(IGBT)',
            'igbt_n':       'Kanál N-(IGBT)',
            'testing':      'Probíhá měření',
            'unknown_l1':   'Neznámá/Žádná souč.',
            'unknown_l2a':  '/Poškozená',
            'unknown_l2b':  '/Poškozená',
            'ir_title':     'Dekódování IR',
            'ir_addr':      'Kód adresy',
            'ir_cmd':       'Kód příkazu',
            'bjt_npn':      'Tranzistor(NPN)',
            'bjt_pnp':      'Tranzistor(PNP)',
            'fet_l1':       'Unipolární',
            'jfet_n':       'Kanál N-(JFET)',
            'jfet_p':       'Kanál P-(JFET)',
            'mos_p':        'Kanál P-(E-MOS)',
            'mos_n':        'Kanál N-(E-MOS)',
            'battery':      'Baterie',
            'cal_wait':     'Čekejte',
            'cal_doing':    'Kalibrace',
            'cal_pull':     'Vyjměte',
            'cal_short':    'test. propojku',
            'cal_insert':   'Vložte',
            'cal_page':     'Kalibrace',
            'cap':          'Kondenzátor',
            'triac':        'Triak',
            'scr':          'Tyristor (SCR)',
            'diode':        'Dioda',
            'two_diode':    'Dvě diody',
            'inductor':     'Cívka',
            'resistor':     'Rezistor',
            'two_resistor': 'Dva rezistory',
            'val_lbl':      'Hodn.:',
            'l_val_lbl':    'L_hodn.:',
            'r_val_lbl':    'R_hodn.:',
        },
    },
    'TR': {
        'filename': 'APP_LCR-P1-TR_V1.2.0_261111.bin',
        'power_off_digit_idx': 10, # "Kapanıyor  s" -> digit at index 10
        'strings': {
            'low_power':    'Düşük pil',
            'power_off_in': 'Kapanıyor  s',
            'zener_l1':     'Zener',
            'zener_l2':     'Diyot',
            'rev_l1':       'Ters',
            'rev_l2':       'bağlantı !',
            'igbt_l1':      'Transistör',
            'igbt_p':       'P-Kanal (IGBT)',
            'igbt_n':       'N-Kanal (IGBT)',
            'testing':      'Test ediliyor',
            'unknown_l1':   'Bilinmeyen/Parça yok',
            'unknown_l2a':  '/Arızalı',
            'unknown_l2b':  '/Arızalı',
            'ir_title':     'IR Kod Çözme',
            'ir_addr':      'Adres Kodu',
            'ir_cmd':       'Komut Kodu',
            'bjt_npn':      'Transistör(NPN)',
            'bjt_pnp':      'Transistör(PNP)',
            'fet_l1':       'Alan Etkili',
            'jfet_n':       'N-Kanal (JFET)',
            'jfet_p':       'P-Kanal (JFET)',
            'mos_p':        'P-Kanal (E-MOS)',
            'mos_n':        'N-Kanal (E-MOS)',
            'battery':      'Pil',
            'cal_wait':     'Bekle',
            'cal_doing':    'Kalibrasyon',
            'cal_pull':     'Lütfen çıkarın',
            'cal_short':    'kısa devre pini',
            'cal_insert':   'Lütfen takın',
            'cal_page':     'Kalibrasyon',
            'cap':          'Kondansatör',
            'triac':        'Triyak',
            'scr':          'Tristör (SCR)',
            'diode':        'Diyot',
            'two_diode':    'Çift diyot',
            'inductor':     'Bobin',
            'resistor':     'Direnç',
            'two_resistor': 'İki direnç',
            'val_lbl':      'Değer:',
            'l_val_lbl':    'L_değer:',
            'r_val_lbl':    'R_değer:',
        },
    },
    'RU': {
        'filename': 'APP_LCR-P1-RU_V1.2.0_261111.bin',
        'power_off_digit_idx': 12, # "Выкл. через  с" -> digit at index 12
        'strings': {
            'low_power':    'Разряжен',
            'power_off_in': 'Выкл. через  с',
            'zener_l1':     'Диод',
            'zener_l2':     'Зенера',
            'rev_l1':       'Обратная',
            'rev_l2':       'полярн.!',
            'igbt_l1':      'Транзистор',
            'igbt_p':       'Канал P-(IGBT)',
            'igbt_n':       'Канал N-(IGBT)',
            'testing':      'Тестирование...',
            'unknown_l1':   'Нет/Неизв. элемент',
            'unknown_l2a':  '/Неисправен',
            'unknown_l2b':  '/Неисправен',
            'ir_title':     'Декодирование ИК',
            'ir_addr':      'Код адреса',
            'ir_cmd':       'Код команды',
            'bjt_npn':      'Транзистор(NPN)',
            'bjt_pnp':      'Транзистор(PNP)',
            'fet_l1':       'Полевой',
            'jfet_n':       'Канал N-(JFET)',
            'jfet_p':       'Канал P-(JFET)',
            'mos_p':        'Канал P-(E-MOS)',
            'mos_n':        'Канал N-(E-MOS)',
            'battery':      'Батарея',
            'cal_wait':     'Ждите',
            'cal_doing':    'Калибровка',
            'cal_pull':     'Извлеките',
            'cal_short':    'тест. перемычку',
            'cal_insert':   'Вставьте',
            'cal_page':     'Калибровка',
            'cap':          'Конденсатор',
            'triac':        'Симистор',
            'scr':          'Тиристор (SCR)',
            'diode':        'Диод',
            'two_diode':    'Два диода',
            'inductor':     'Катушка',
            'resistor':     'Резистор',
            'two_resistor': 'Два резистора',
            'val_lbl':      'Знач.:',
            'l_val_lbl':    'L_знач.:',
            'r_val_lbl':    'R_знач.:',
        },
    },
}

# ============================================================
# 4. Firmware builder per language
# ============================================================
def relocate_omega_to_end(buf):
    """Move 26-byte Omega glyph to 0x0E28C..0x0E2A5 and free 0x0DCC2..0x0E28B (1,482 bytes)."""
    omega = ORIG[0x0E01C:0x0E01C + 26]
    assert omega[:2] == b'\xc5\xb7'
    assert struct.unpack_from('<H', ORIG, 0x04540)[0] == 0x203A
    assert struct.unpack_from('<I', ORIG, 0x0460C)[0] == BASE + 0x0DCC2
    struct.pack_into('<H', buf, 0x04540, 0x2001)              # MOVS R0, #1
    struct.pack_into('<I', buf, 0x0460C, BASE + 0x0E28C)      # Omega table ptr -> 0x0E28C
    buf[0x0DCC2:0x0E28C] = b'\x00' * (0x0E28C - 0x0DCC2)
    buf[0x0E28C:0x0E2A6] = omega

def encode_text(text, char_map, buf):
    """Encode Unicode string into 1-byte firmware encoding, allocating 6x12 glyphs at 0x0DCC2+."""
    out = bytearray()
    for ch in text:
        mapped = CYR_HOMOGLYPHS.get(ch, ch)
        if 0x20 <= ord(mapped) <= 0x7E:
            out.append(ord(mapped))
        else:
            if ch not in char_map:
                assert ch in CUSTOM_GLYPHS, f'Missing custom glyph for {ch!r}'
                code = 0x7F + len(char_map)
                assert code <= 0xF9, 'Too many custom glyphs!'
                g_off = 0x0D84E + (code - 32) * 12
                assert g_off + 12 <= 0x0E28C, 'Font table overflow!'
                buf[g_off:g_off + 12] = CUSTOM_GLYPHS[ch]
                char_map[ch] = code
            out.append(char_map[ch])
    return bytes(out)

def build_language(lang_code, cfg):
    buf = bytearray(ORIG)
    relocate_omega_to_end(buf)
    char_map = {}

    # Patch every string slot & its CenterX calls
    for key, text in cfg['strings'].items():
        if key in SCREEN_LIMITS:
            assert len(text) <= SCREEN_LIMITS[key], f'{lang_code}/{key}: {text!r} exceeds screen limit {SCREEN_LIMITS[key]}'
        encoded = encode_text(text, char_map, buf)
        assert len(encoded) == len(text)
        slot_entries, cx_entries = SLOTS[key]
        for off, exp_old in slot_entries:
            end = ORIG.find(b'\x00', off, off + 64)
            assert end != -1 and ORIG[off:end] == exp_old.encode('ascii'), f'Orig mismatch at 0x{off:05X}'
            slot_end = end + 1
            while slot_end < len(ORIG) and (slot_end % 4 != 0) and ORIG[slot_end] == 0:
                slot_end += 1
            max_len = slot_end - off - 1
            assert len(encoded) <= max_len, f'{lang_code}/{key} @ 0x{off:05X}: {text!r} len {len(encoded)} > {max_len}'
            buf[off:slot_end] = encoded + b'\x00' * (slot_end - off - len(encoded))
        for pc, exp_hw in cx_entries:
            got = struct.unpack_from('<H', ORIG, pc)[0]
            assert got == exp_hw, f'CenterX mismatch at 0x{pc:05X}: got 0x{got:04X}'
            struct.pack_into('<H', buf, pc, 0x2300 | len(encoded))

    # IGBT fixed-X centering (128px screen, 6px/char)
    igbt_l1_x = (128 - len(cfg['strings']['igbt_l1']) * 6) // 2
    assert len(cfg['strings']['igbt_p']) == len(cfg['strings']['igbt_n']), f'{lang_code}: IGBT P/N lengths must match!'
    igbt_l2_x = (128 - len(cfg['strings']['igbt_p']) * 6) // 2
    for pc, new_x in [(0x0A712, igbt_l1_x), (0x0A7E8, igbt_l1_x), (0x0A728, igbt_l2_x)]:
        assert struct.unpack_from('<H', ORIG, pc)[0] == 0x200A
        struct.pack_into('<H', buf, pc, 0x2000 | new_x)

    # Calibration second prompt: ADR R2, 0x0B7FC -> ADR R2, 0x0B7F8
    assert struct.unpack_from('<H', ORIG, 0x0B7A8)[0] == 0xA214
    struct.pack_into('<H', buf, 0x0B7A8, 0xA213)

    # Low-power countdown: center string & align red digit inside blank space
    po_text = cfg['strings']['power_off_in']
    d_idx = cfg['power_off_digit_idx']
    assert po_text[d_idx] == ' ', f'{lang_code}: expected space at index {d_idx} in {po_text!r}'
    po_x = (128 - len(po_text) * 6) // 2
    dig_x = po_x + d_idx * 6
    assert struct.unpack_from('<H', ORIG, 0x00EDC)[0] == 0x2016
    assert struct.unpack_from('<H', ORIG, 0x0A1A0)[0] == 0x2029
    assert struct.unpack_from('<H', ORIG, 0x0A1C4)[0] == 0x2029
    struct.pack_into('<H', buf, 0x00EDC, 0x2000 | po_x)
    struct.pack_into('<H', buf, 0x0A1A0, 0x2000 | dig_x)
    struct.pack_into('<H', buf, 0x0A1C4, 0x2000 | dig_x)

    # Startup splash version prefix: '-- <LANG> V1.2.0 --' (15 chars, centered x=19..109)
    splash_p1 = f'-- {lang_code} V'.encode('ascii')
    splash_p3 = b' --'
    assert len(splash_p1) == 7
    assert ORIG[0x0C6F8:0x0C6FE] == b'--- V:' and ORIG[0x0C708:0x0C70C] == b' ---'
    buf[0x0C6F8:0x0C700] = splash_p1 + b'\x00'
    buf[0x0C708:0x0C710] = splash_p3 + b'\x00' * 5
    assert struct.unpack_from('<H', ORIG, 0x0C6B8)[0] == 0x2037 # MOVS R0, #55
    assert struct.unpack_from('<H', ORIG, 0x0C6CA)[0] == 0x2055 # MOVS R0, #85
    struct.pack_into('<H', buf, 0x0C6B8, 0x2000 | 61) # 19 + 7*6 = 61
    struct.pack_into('<H', buf, 0x0C6CA, 0x2000 | 91) # 61 + 5*6 = 91

    font_end = 0x0DCC2 + len(char_map) * 12
    assert len(buf) == 59324
    out_path = FW_DIR / cfg['filename']
    out_path.write_bytes(buf)
    sha = hashlib.sha256(buf).hexdigest()
    print(f'[{lang_code}] Wrote {out_path.name} ({len(char_map):2d} custom glyphs, font_end=0x{font_end:05X}, SHA256={sha})')
    return bytes(buf), char_map, font_end

# ============================================================
# 5. Build DIY LAB animated variant on top of Polish (with diacritics!)
# ============================================================
class ThumbAsm:
    def __init__(self, base_off):
        self.base_off = base_off; self.code = bytearray(); self.labels = {}; self.fixups = []; self.pool = []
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
        if not any(lbl == name for _, lbl in self.pool): self.pool.append((val_u32, name))
        self.fixups.append((len(self.code), 'ldr_pc', (rt, name))); self.emit16(0x4800 | (rt << 8))
    def adr(self, rd, lbl): self.fixups.append((len(self.code), 'adr', (rd, lbl))); self.emit16(0xA000 | (rd << 8))
    def bl(self, target_off): self.fixups.append((len(self.code), 'bl', target_off)); self.emit16(0xF000); self.emit16(0xF800)
    def bcc(self, cond, lbl): self.fixups.append((len(self.code), 'bcc', (cond, lbl))); self.emit16(0xD000 | (cond << 8))
    def align4(self):
        while (self.base_off + len(self.code)) % 4 != 0: self.code.append(0)
    def emit_pool(self):
        self.align4()
        for val, lbl in self.pool: self.label(lbl); self.code.extend(struct.pack('<I', val))
    def emit_data(self, lbl, data_bytes): self.align4(); self.label(lbl); self.code.extend(data_bytes)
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
                struct.pack_into('<H', self.code, off, (0x4800 if kind == 'ldr_pc' else 0xA000) | (rt << 8) | (diff // 4))
            elif kind == 'bcc':
                cond, lbl = arg; diff = self.labels[lbl] - (pc + 4)
                struct.pack_into('<H', self.code, off, 0xD000 | (cond << 8) | ((diff // 2) & 0xFF))
        return bytes(self.code)

def build_pl_diy(pl_bytes, font_end):
    buf = bytearray(pl_bytes)
    # Place boot_anim 4-byte aligned right after Polish custom glyphs!
    boot_off = (font_end + 3) & ~3

    # Build 96x18 two-color DIY LAB logo
    W, H = 96, 18
    canvas = [['.' for _ in range(W)] for _ in range(H)]
    def blit(x0, y0, art, ch):
        for dy, line in enumerate(art):
            for dx, c in enumerate(line):
                if c == '#': canvas[y0 + dy][x0 + dx] = ch
    blit(1, 3, ["########..","#########.","###....###","###....###","###....###","###....###","###....###","###....###","###....###","###....###","#########.","########.."], 'M')
    blit(13,3, ["######","######","..##..","..##..","..##..","..##..","..##..","..##..","..##..","..##..","######","######"], 'M')
    blit(21,3, ["###....###","###....###","###....###",".###..###.","..######..","...####...","....##....","....##....","....##....","....##....","....##....","....##...."], 'M')
    blit(62,3, ["###......","###......","###......","###......","###......","###......","###......","###......","###......","###......","#########","#########"], 'C')
    blit(73,3, ["...####...","..######..",".###..###.","###....###","###....###","##########","##########","###....###","###....###","###....###","###....###","###....###"], 'C')
    blit(85,3, ["########..","#########.","###....###","###....###","###....###","########..","########..","###....###","###....###","###....###","#########.","########.."], 'C')
    blit(34,7, ["...........###","..........####",".........#####","........#####.",".......#####..","......#####...",".....#####....","....####......","...###........","..##.........."], 'M')
    blit(48,0, ["........#...","......#...#.","......##....","....####..#.","...###......","..###..#....",".###........","###.........","##.........."], 'C')

    def enc_bmp(x0, w, h, ch):
        out = bytearray(struct.pack('<BBHH', 0x00, 0x01, w, h))
        for y in range(h):
            for bx in range((w + 7) // 8):
                b = 0
                for bit in range(8):
                    px = bx * 8 + bit
                    if not (px < w and canvas[y][x0 + px] == ch):
                        b |= (1 << (7 - bit))
                out.append(b)
        return bytes(out)

    bmp_left, bmp_right = enc_bmp(0, 48, 18, 'M'), enc_bmp(48, 48, 18, 'C')
    FN_BMP, FN_FILL, FN_STR, FN_DLY = 0x03E80, 0x03F40, 0x048C0, 0x08978

    asm = ThumbAsm(boot_off)
    asm.push([4, 5, 6, 7], lr=True); asm.sub_sp(12)
    asm.movs_i(4, 0); asm.ldr_lit(5, 0x0000F80F); asm.ldr_lit(6, 0x000007FF)

    def logo_step(cl, cr, dly):
        asm.movs_i(0, 1); asm.str_sp(0, 4); asm.str_sp(4, 0)
        asm.adr(0, 'bmp_left'); asm.movs_i(1, 16); asm.movs_i(2, 14)
        asm.mov_r(3, 5) if cl == 'R5' else asm.ldr_lit(3, cl)
        asm.bl(FN_BMP)
        asm.adr(0, 'bmp_right'); asm.movs_i(1, 64); asm.movs_i(2, 14)
        asm.mov_r(3, 6) if cr == 'R6' else asm.ldr_lit(3, cr)
        asm.bl(FN_BMP)
        asm.movs_i(0, dly); asm.bl(FN_DLY)

    logo_step(0x00004004, 0x00000208, 60)
    logo_step(0x0000980A, 0x000004D3, 60)
    logo_step('R5',       'R6',       80)

    def fill(x1, y1, x2, y2, cr):
        asm.str_sp(cr, 0); asm.movs_i(0, x1); asm.movs_i(1, y1); asm.movs_i(2, x2); asm.movs_i(3, y2); asm.bl(FN_FILL)

    fill(16, 42, 20, 46, 5); fill(17, 43, 19, 45, 4); fill(20, 43, 41, 45, 5); fill(28, 45, 30, 48, 5)
    fill(87, 43, 108, 45, 6); fill(108, 42, 112, 46, 6); fill(109, 43, 111, 45, 4); fill(98, 45, 100, 48, 6)

    asm.str_sp(4, 0); asm.movs_i(0, 12); asm.str_sp(0, 4); asm.str_sp(4, 8)
    def dstr(x, y, lbl, cr):
        asm.movs_i(0, x); asm.movs_i(1, y); asm.adr(2, lbl); asm.mov_r(3, cr); asm.bl(FN_STR)

    asm.ldr_lit(7, 0x0000FFFF)
    dstr(46, 38, 'str_lcr', 6); asm.movs_i(0, 80); asm.bl(FN_DLY)
    dstr(16, 58, 'str_d1', 6); dstr(40, 58, 'str_ver', 7); dstr(88, 58, 'str_d2', 6)
    dstr(28, 104, 'str_diy', 7)
    fill(12, 77, 116, 89, 7); fill(13, 78, 115, 88, 4)

    asm.movs_i(5, 0); asm.movs_i(6, 15); asm.adr(7, 'grad_tbl')
    asm.label('bar_loop')
    asm.lsrs_i(0, 5, 2); asm.lsls_i(0, 0, 1); asm.ldrh_r(0, 7, 0); asm.str_sp(0, 0)
    asm.mov_r(0, 6); asm.movs_i(1, 80); asm.adds_i3(2, 6, 4); asm.movs_i(3, 86); asm.bl(FN_FILL)
    asm.movs_i(0, 35); asm.bl(FN_DLY)
    asm.adds_i3(6, 6, 5); asm.adds_i3(5, 5, 1); asm.cmp_i(5, 20); asm.bcc(11, 'bar_loop')

    asm.movs_i(0, 200); asm.bl(FN_DLY); asm.movs_i(0, 150); asm.bl(FN_DLY)
    fill(0, 0, 128, 128, 4)
    asm.add_sp(12); asm.pop([4, 5, 6, 7], pc=True)

    asm.emit_pool()
    asm.emit_data('grad_tbl', struct.pack('<5H', 0xF80F, 0xC017, 0x781F, 0x25FF, 0x07FF))
    asm.emit_data('str_lcr', b'LCR-P1\x00'); asm.emit_data('str_d1', b'--- \x00')
    asm.emit_data('str_ver', b'PL 1.2.0\x00'); asm.emit_data('str_d2', b' ---\x00')
    asm.emit_data('str_diy', b'Warsztat DIY\x00')
    asm.emit_data('bmp_left', bmp_left); asm.emit_data('bmp_right', bmp_right)

    blob = asm.finalize()
    end_off = boot_off + len(blob)
    assert end_off <= 0x0E28C, f'DIY boot_anim overflow: 0x{end_off:05X} > 0x0E28C'
    buf[boot_off:end_off] = blob

    tramp = ThumbAsm(0x0C684)
    tramp.push([3], lr=True); tramp.bl(boot_off); tramp.pop([3], pc=True)
    buf[0x0C684:0x0C68C] = tramp.finalize()
    buf[0x0C68C:0x0C710] = b'\x00' * (0x0C710 - 0x0C68C)

    out_path = FW_DIR / 'APP_LCR-P1-PL_DIY_V1.2.0_261111.bin'
    out_path.write_bytes(buf)
    sha = hashlib.sha256(buf).hexdigest()
    print(f'[PL_DIY] Wrote {out_path.name} (boot @ 0x{boot_off:05X}..0x{end_off:05X}, free={0x0E28C-end_off}B, SHA256={sha})')
    return bytes(buf), boot_off

# ============================================================
# 6. Independent verification for ALL built firmwares
# ============================================================
def decode_bl(data, pc):
    if pc + 4 > len(data): return None
    hw1, hw2 = struct.unpack_from('<HH', data, pc)
    if (hw1 & 0xF800) == 0xF000 and (hw2 & 0xD000) == 0xD000:
        S = (hw1 >> 10) & 1
        imm = (S << 24) | ((~(hw2 >> 13 ^ S) & 1) << 23) | ((~(hw2 >> 11 ^ S) & 1) << 22) | ((hw1 & 0x3FF) << 12) | ((hw2 & 0x7FF) << 1)
        if S: imm -= 1 << 25
        return pc + 4 + imm
    return None

def verify_firmware(label, rom, expected_boot_off=None):
    assert len(rom) == 59324
    assert rom[:0x100] == ORIG[:0x100], f'{label}: vector table changed!'
    assert rom[0x0E2A6:] == ORIG[0x0E2A6:], f'{label}: scatterload/.data changed!'
    assert struct.unpack_from('<H', rom, 0x04540)[0] == 0x2001
    assert struct.unpack_from('<I', rom, 0x0460C)[0] == BASE + 0x0E28C
    assert rom[0x0E28C:0x0E2A6] == ORIG[0x0E01C:0x0E036]

    # Verify all 35 CenterX calls
    cx = 0
    for i in range(0, len(rom) - 4, 2):
        if decode_bl(rom, i) == 0x00BEC:
            cx += 1
            r3 = None
            for k in range(max(0, i - 20), i, 2):
                hw = struct.unpack_from('<H', rom, k)[0]
                if (hw & 0xFF00) == 0x2300: r3 = hw & 0xFF
            for k in range(i + 4, min(len(rom) - 2, i + 36), 2):
                hw = struct.unpack_from('<H', rom, k)[0]
                if (hw & 0xFF00) == 0xA200:
                    tgt = ((k + 4) & ~3) + (hw & 0xFF) * 4
                    z = rom.find(b'\x00', tgt, tgt + 64)
                    assert r3 == (z - tgt), f'{label}: CenterX mismatch @ 0x{i:05X}: R3={r3} != {z-tgt}'
                    break
    assert cx == 35, f'{label}: expected 35 CenterX calls, found {cx}'

    # Verify calibration ADR points to 0x0B7F8
    hw = struct.unpack_from('<H', rom, 0x0B7A8)[0]
    assert ((0x0B7A8 + 4) & ~3) + (hw & 0xFF) * 4 == 0x0B7F8

    # If DIY LAB, emulate Thumb-1 boot sequence from 0x0C684!
    if expected_boot_off is not None:
        R = [0] * 16; SP_INIT = 0x20001800; LR_RET = 0x0800FFFF
        R[13], R[14], R[15] = SP_INIT, LR_RET, BASE + 0x0C684
        R[4], R[5], R[6], R[7] = 0xAAAA4444, 0xAAAA5555, 0xAAAA6666, 0xAAAA7777
        stack = {}; flags = {'N': 0, 'Z': 0, 'V': 0}; total_ms = 0; steps = 0
        while R[15] != LR_RET:
            steps += 1; assert steps < 5000
            pc_off = R[15] - BASE
            hw = struct.unpack_from('<H', rom, pc_off)[0]
            if (hw & 0xF800) == 0xF000:
                tgt = decode_bl(rom, pc_off)
                if tgt == expected_boot_off:
                    R[14] = R[15] + 4; R[15] = BASE + tgt
                else:
                    assert tgt in (0x03E80, 0x03F40, 0x048C0, 0x08978)
                    if tgt == 0x08978: total_ms += R[0]
                    R[0], R[1], R[2], R[3] = 0xDEADBEE0, 0xDEADBEE1, 0xDEADBEE2, 0xDEADBEE3
                    R[15] += 4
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
            elif (hw & 0xF800) == 0x4800: R[(hw >> 8) & 7] = struct.unpack_from('<I', rom, (((BASE + pc_off + 4) & ~3) + (hw & 0xFF) * 4) - BASE)[0]
            elif (hw & 0xF800) == 0xA000: R[(hw >> 8) & 7] = ((BASE + pc_off + 4) & ~3) + (hw & 0xFF) * 4
            elif (hw & 0xF000) == 0xD000:
                imm = hw & 0xFF
                if imm & 0x80: imm -= 256
                if ((hw >> 8) & 0xF) == 11 and (flags['N'] != flags['V']): R[15] = BASE + pc_off + 4 + imm * 2
            else:
                raise RuntimeError(f'Unhandled 0x{hw:04X}')
        assert R[13] == SP_INIT and (R[4], R[5], R[6], R[7]) == (0xAAAA4444, 0xAAAA5555, 0xAAAA6666, 0xAAAA7777)
        print(f'  [{label}] VERIFIED OK (35 CenterX, Omega @ 0x0E28C, Thumb-1 emu: {steps} steps, {total_ms}ms)')
    else:
        print(f'  [{label}] VERIFIED OK (35 CenterX, Omega @ 0x0E28C, calibration ADR)')

def render_language_sheet(built_roms, out_png):
    """Render real UI strings read directly from each generated .bin's own flash + font table!"""
    sample_offsets = [
        ('Ver1',  0x0C6F8), ('Res',   0x0CBAC), ('2Res',  0x0D15C), ('Cap',   0x0BAF0), ('Ind',  0x0C64C),
        ('Zen1',  0x06760), ('Zen2',  0x06774), ('Rev1',  0x0678C), ('Rev2', 0x06798),
        ('Test',  0x0ABD0), ('Unk1',  0x0AC04), ('Unk2',  0x0AC1C), ('IR',   0x0BE30),
        ('IGBT',  0x0A988), ('JFET',  0x0B114), ('MOS',   0x0C3B4), ('Triac',0x0BBCC),
        ('SCR',   0x0BC78), ('Cal1',  0x0B7E8), ('Cal2',  0x0B7F8), ('Cal3', 0x0B80C),
        ('Low',   0x00EFC), ('Off',   0x00F08),
    ]
    langs = ['IT', 'PT', 'CZ', 'TR', 'RU']
    col_w = 132
    row_h = 13
    W_IMG = len(langs) * col_w + 16
    H_IMG = (len(sample_offsets) + 1) * row_h + 10
    img = [[(8, 10, 16) for _ in range(W_IMG)] for _ in range(H_IMG)]

    def draw_rom_bytes(rom, x0, y0, raw_bytes, col):
        for i, b in enumerate(raw_bytes):
            g_off = 0x0D84E + ((b - 32) & 0xFF) * 12
            for r in range(12):
                rowb = rom[g_off + r]
                for bit in range(6):
                    if (rowb >> bit) & 1:
                        px, py = x0 + i * 6 + bit, y0 + r
                        if 0 <= px < W_IMG and 0 <= py < H_IMG:
                            img[py][px] = col

    for ci, lang in enumerate(langs):
        rom = built_roms[lang]
        x_base = 8 + ci * col_w
        # Header
        draw_rom_bytes(rom, x_base, 4, f'=== {lang} ==='.encode('ascii'), (0, 255, 255))
        for ri, (_, off) in enumerate(sample_offsets):
            z = rom.find(b'\x00', off, off + 64)
            raw = rom[off:z]
            y_base = 4 + (ri + 1) * row_h
            draw_rom_bytes(rom, x_base, y_base, raw, (240, 240, 240))

    raw_png = bytearray()
    scale = 2
    for y in range(H_IMG):
        row = bytearray([0])
        for x in range(W_IMG): row.extend(list(img[y][x]) * scale)
        for _ in range(scale): raw_png.extend(row)
    def chunk(tag, d): return struct.pack('>I', len(d)) + tag + d + struct.pack('>I', zlib.crc32(tag + d) & 0xFFFFFFFF)
    ihdr = struct.pack('>IIBBBBB', W_IMG * scale, H_IMG * scale, 8, 2, 0, 0, 0)
    Path(out_png).write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(bytes(raw_png), 9)) + chunk(b'IEND', b''))
    print('Wrote multi-language verification sheet:', out_png)

if __name__ == '__main__':
    import sys
    built_roms = {}
    pl_font_end = None
    for code, cfg in LANGUAGES.items():
        rom, cmap, f_end = build_language(code, cfg)
        verify_firmware(code, rom)
        built_roms[code] = rom
        if code == 'PL':
            pl_font_end = f_end

    pl_diy_rom, boot_off = build_pl_diy(built_roms['PL'], pl_font_end)
    verify_firmware('PL_DIY', pl_diy_rom, expected_boot_off=boot_off)

    if len(sys.argv) > 1:
        render_language_sheet(built_roms, sys.argv[1])

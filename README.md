# FNIRSI LCR-P1 — Wielojęzyczny Firmware (v1.2.0: PL / DE / FR / ES / UA / IT / PT / CZ / TR / RU) + DIY LAB Boot Animation

Zmodyfikowany firmware dla testera elementów elektronicznych **FNIRSI LCR-P1** (bazujący na oficjalnym `APP_LCR-P1-EN_V1.2.0_261111.bin`) z **natywnymi znakami diakrytycznymi i pełną ukraińską cyrylicą** w rozszerzonej czcionce `6×12 px`.

## Dostępne warianty firmware (`Firmware File/`)

| Plik | Język | Ekran startowy | Rozmiar | SHA-256 |
|---|---|---|---|---|
| `APP_LCR-P1-EN_V1.2.0_261111.bin` | Angielski (oryginał) | FNIRSI (`--- V:1.2.0 ---`) | 59 324 B | `84efc69d3cf84687c3fcbd38972e70fff08b5520bcab25283a3c492099205024` |
| `APP_LCR-P1-PL_V1.2.0_261111.bin` | **Polski** (`ą ć ę ł ń ó ś ź ż`) | FNIRSI (`-- PL V1.2.0 --`) | 59 324 B | `2ad1ae690ca57f6ec5a75fc6c83fbd7bc4ac5588d93f22bbebd86fa0a1f1678e` |
| `APP_LCR-P1-PL_DIY_V1.2.0_261111.bin` | **Polski** (`ą ć ę ł ń ó ś ź ż`) | **DIY LAB** (dwukolorowa animacja ~1,33 s) | 59 324 B | `0e455aeb5d38cd1c57f95c49e539fe2d8198c21a4c1127e584ee6f4fe948bff3` |
| `APP_LCR-P1-DE_V1.2.0_261111.bin` | **Niemiecki** (`ä ö ü ß`) | FNIRSI (`-- DE V1.2.0 --`) | 59 324 B | `37dca8160c8f51644c6a00cb7d425537052f0369f592bffdb8ad1c211807444f` |
| `APP_LCR-P1-FR_V1.2.0_261111.bin` | **Francuski** (`é è ê à ç`) | FNIRSI (`-- FR V1.2.0 --`) | 59 324 B | `90726570210baee70931064d24e1e979cfca7fa7a1dcb35236d692f56249f73c` |
| `APP_LCR-P1-ES_V1.2.0_261111.bin` | **Hiszpański** (`á é í ó ú ñ ¡`) | FNIRSI (`-- ES V1.2.0 --`) | 59 324 B | `f1fbed683c1f2a9ed6d806410da0a285e754b3842c3016c9ea957136327d0323` |
| `APP_LCR-P1-UA_V1.2.0_261111.bin` | **Ukraiński** (pełna cyrylica) | FNIRSI (`-- UA V1.2.0 --`) | 59 324 B | `90a60b0a4e0835919600c41787d22c9b2d9925f9681caab770ac2b78bfb00afa` |
| `APP_LCR-P1-IT_V1.2.0_261111.bin` | **Włoski** (`à è é ì ò ù`) | FNIRSI (`-- IT V1.2.0 --`) | 59 324 B | `5f9f69bbbb193de69c361d93466a6e903e98048651862025c7a68127df9a8c40` |
| `APP_LCR-P1-PT_V1.2.0_261111.bin` | **Portugalski** (`á â ã ç é ê í ó ô õ ú`) | FNIRSI (`-- PT V1.2.0 --`) | 59 324 B | `b76d835828a75acf75e65bb798223d13faef77668be447154e63c005cf5ba322` |
| `APP_LCR-P1-CZ_V1.2.0_261111.bin` | **Czeski** (`á č ď é ě í ň ó ř š ť ú ů ý ž`) | FNIRSI (`-- CZ V1.2.0 --`) | 59 324 B | `28b477d5d68ec5f190c613c6373875b6a86db109f57ac55706cea49ebdb3929d` |
| `APP_LCR-P1-TR_V1.2.0_261111.bin` | **Turecki** (`ç ğ ı İ ö ş ü`) | FNIRSI (`-- TR V1.2.0 --`) | 59 324 B | `647d20c1eee1862994cbc9779831f4e94c71d7438e5ec35dd9c09cae54781ddf` |
| `APP_LCR-P1-RU_V1.2.0_261111.bin` | **Rosyjski** (pełna cyrylica) | FNIRSI (`-- RU V1.2.0 --`) | 59 324 B | `e14523836d2e8e3986d88d59c251d326fde8043fd2c30377f74059e2cb5ae232` |

![Podgląd ekranu startowego DIY LAB (1:1 z emulatora Thumb-1)](boot_diy_preview.png)

## Najważniejsze cechy techniczne

- **Rozszerzona czcionka `6×12 px` bez modyfikacji `LCD_ShowChar`:** jedyny używany glif z nieużywanej chińskiej tabeli (`Ω`, `\xc5\xb7`, 26 B) został przeniesiony na `0x0E28C` (wskaźnik `0x0460C` zaktualizowany na `0x0800FA8C`, licznik pętli `0x04540` = `1`). Dzięki temu obszar `0x0DCC2–0x0E28B` (`1 482 B`) leży bezpośrednio za oryginalną czcionką ASCII `0x20–0x7E` (`0x0D84E–0x0DCC1`) i obsługuje dodatkowe glify 1-bajtowe (`0x7F+`) natywnie w `LCD_ShowString` oraz `CenterX`.
- **Pełne wyśrodkowanie:** wszystkie 35 wywołań `CenterX`, pozycje stałe IGBT oraz ekran niskiej baterii (z poprawną pozycją czerwonej cyfry odliczania) są dopasowane do długości napisów w każdym języku.
- **Bezpieczeństwo flasha:** rozmiar każdego pliku to dokładnie `59 324 B` (koniec pod `0x0800FFBC`), więc dane kalibracyjne pod `0x0800FFD0` oraz bootloader (`0x08000000–0x080017FF`) pozostają w 100% nienaruszone.
- **Weryfikacja:** `scripts/build_all_languages.py` po wygenerowaniu automatycznie weryfikuje każdy `.bin` (wszystkie 35 `CenterX`, wskaźnik `ADR` kalibracji, relokację `Ω`, tablicę wektorów, `.data` scatterload oraz emuluje 460 instrukcji Thumb-1 dla `PL_DIY`).

## Instrukcja wgrywania

1. Wyłącz miernik, przytrzymaj przycisk **Zener (HV)** i jednocześnie naciśnij **TEST**, aby wejść w tryb aktualizacji (bootloader).
2. Podłącz urządzenie do komputera kablem USB-C (z transmisją danych).
3. Uruchom `LCR-P1 Upgrade Procedure/Upgrade Procedure/BootTool.exe`.
4. Wybierz port COM oraz wybrany plik `.bin` i kliknij **Update**.
5. W dowolnym momencie można bezpiecznie wrócić do oryginału, wgrywając `APP_LCR-P1-EN_V1.2.0_261111.bin`.

## Samodzielne budowanie wszystkich języków

Wymagany jedynie Python 3 (bez zewnętrznych zależności):

```bash
python scripts/build_all_languages.py
```

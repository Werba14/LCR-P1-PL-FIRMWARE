# FNIRSI LCR-P1 — Polski Firmware (v1.2.0) + DIY LAB Boot Animation

Spolszczony firmware dla testera elementów elektronicznych **FNIRSI LCR-P1** (bazujący na oficjalnym `APP_LCR-P1-EN_V1.2.0_261111.bin`) w dwóch wariantach:

1. **`APP_LCR-P1-PL_V1.2.0_261111.bin`** — pełne spolszczenie interfejsu (bez polskich znaków diakrytycznych) ze standardowym ekranem startowym FNIRSI.
2. **`APP_LCR-P1-PL_DIY_V1.2.0_261111.bin`** — pełne spolszczenie + **dwukolorowe logo `DIY LAB` (`96×18 px`, Neon Magenta + Cyan)**, ścieżki PCB oraz **płynna animacja startowa** z 20-segmentowym gradientowym paskiem postępu (~1,33 s).

![Podgląd ekranu startowego DIY LAB (1:1 z emulatora Thumb-1)](boot_diy_preview.png)

## Zawartość repozytorium

- `LCR-P1_Firmware_v1.2.0/LCR-P1 Firmware v1.2.0/Firmware File/`
  - `APP_LCR-P1-EN_V1.2.0_261111.bin` — oryginalny firmware (EN, `59 324 B`)
  - `APP_LCR-P1-PL_V1.2.0_261111.bin` — firmware PL ze standardowym logo (`59 324 B`)
  - `APP_LCR-P1-PL_DIY_V1.2.0_261111.bin` — firmware PL + animacja startowa **DIY LAB** (`59 324 B`)
- `LCR-P1 Upgrade Procedure/Upgrade Procedure/`
  - `BootTool.exe` — oficjalne narzędzie do wgrywania firmware
  - `Drivers/CH341SER.EXE` — sterownik USB-Serial CH340/CH341 *(instalator `.NET 6 Desktop Runtime` pominięty ze względu na rozmiar 57,7 MB — dostępny na stronie Microsoftu)*
- `scripts/` — skrypty Pythona umożliwiające pełne odtworzenie i weryfikację plików `.bin` z oryginału:
  - `patch_lcr_p1_pl.py` — generuje `APP_LCR-P1-PL_V1.2.0_261111.bin`
  - `verify_lcr_p1_pl.py` — weryfikuje wszystkie wywołania `CenterX`, wskaźniki `ADR` i różnice bajtowe
  - `build_diy_boot.py` — generuje `APP_LCR-P1-PL_DIY_V1.2.0_261111.bin`, uruchamia wbudowany emulator ARM Thumb-1 i zapisuje podgląd `boot_diy_preview.png`

## Najważniejsze zmiany w tłumaczeniu (PL)

- Spójne nazewnictwo elementów biernych: `Rezystor`, `Dwa rezystory`, `Kondensator`, `Cewka`, `Dioda`, `Dwie diody`, `Dioda` + `Zenera`.
- Poprawna terminologia półprzewodników zgodna z polską literaturą techniczną:
  - `Tranzystor(NPN)` / `Tranzystor(PNP)`
  - `Tranzystor` + `Kanal P-(IGBT)` / `Kanal N-(IGBT)` *(usunięty błąd merytoryczny oryginału nazywający IGBT tranzystorem polowym)*
  - `Tranz. polowy` + `Kanal N-(JFET)` / `Kanal P-(JFET)` *(poprawione literówki `jEFT`/`JEFT`)*
  - `Tranz. polowy` + `Kanal P-(E-MOS)` / `Kanal N-(E-MOS)`
  - `Triak`, `Tyrystor (SCR)`
- Komunikaty i kalibracja: `Trwa pomiar...`, `Brak/Nieznany elem.` + `/Uszkodzony`, `Odwrotna` + `polaryz.!`, `Dekodowanie IR` (`Kod adresu`, `Kod rozkazu`), `Strona kalibracji` (`Prosze wyjac` / `Prosze wlozyc` + `zworke testowa`).
- Ekran niskiej baterii: `Slaba bat.` + wyśrodkowane `Wylaczy za  s` z poprawioną pozycją `X` czerwonej cyfry odliczania.
- Międzynarodowe oznaczenia parametrów (`hFE:`, `Ube:`, `Rds:`, `ESR:`, `Vf:`, `Vext:`, jednostki i piny) pozostawione bez zmian.
- Wszystkie 35 wywołań `CenterX` zaktualizowane pod nowe długości napisów.

## Szczegóły techniczne (DIY LAB Boot Animation)

- Obraz aplikacji ładowany jest pod `0x08001800` (bootloader znajduje się osobno w `0x08000000–0x080017FF` i nie jest nadpisywany podczas aktualizacji).
- Rozmiar pliku jest identyczny z oryginałem (`59 324 B`, koniec pod `0x0800FFBC` — obszar danych kalibracyjnych pod `0x0800FFD0` jest w 100% nienaruszony).
- Miejsce na dwukolorową bitmapę `2× 48×18 px` oraz kod animacji Thumb-1 (`726 B`) uzyskano poprzez skompaktowanie nieużywanej chińskiej tabeli glifów pod `0x0DCC2` (zachowano jedyny używany znak `Ω` pod indeksem `0` i ustawiono limit pętli w `0x04540` na `1`).

## Instrukcja wgrywania

1. Wyłącz miernik, przytrzymaj przycisk **Zener (HV)** i jednocześnie naciśnij **TEST**, aby wejść w tryb aktualizacji (bootloader).
2. Podłącz urządzenie do komputera kablem USB-C (z transmisją danych).
3. Uruchom `LCR-P1 Upgrade Procedure/Upgrade Procedure/BootTool.exe`.
4. Wybierz port COM oraz jeden z plików `.bin` (`APP_LCR-P1-PL_DIY_V1.2.0_261111.bin` lub `APP_LCR-P1-PL_V1.2.0_261111.bin`) i kliknij **Update**.
5. W dowolnym momencie można bezpiecznie wrócić do oryginału, wgrywając `APP_LCR-P1-EN_V1.2.0_261111.bin`.

## Samodzielne budowanie z oryginału

Wymagany jedynie Python 3 (bez zewnętrznych zależności):

```bash
python scripts/patch_lcr_p1_pl.py
python scripts/verify_lcr_p1_pl.py
python scripts/build_diy_boot.py
```

## Sumy kontrolne SHA-256

| Plik | Rozmiar | SHA-256 |
|---|---|---|
| `APP_LCR-P1-EN_V1.2.0_261111.bin` | 59 324 B | `84efc69d3cf84687c3fcbd38972e70fff08b5520bcab25283a3c492099205024` |
| `APP_LCR-P1-PL_V1.2.0_261111.bin` | 59 324 B | `d309f6411ea976573c80b4f182a24296d95e56e1cb4f8888ae3d34f00ec240cb` |
| `APP_LCR-P1-PL_DIY_V1.2.0_261111.bin` | 59 324 B | `b4a77e15a3d2b4e76fc92122743d1d1f067998c619ad9945c6433a2b23fd1bc1` |

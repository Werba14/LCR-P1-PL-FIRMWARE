# FNIRSI LCR-P1 — Unofficial Multi-Language Firmware (v1.2.0: PL / DE / FR / ES / UA / IT / PT / CZ / TR / RU)

> [!WARNING]
> **UNOFFICIAL COMMUNITY FIRMWARE / NIEOFICJALNY FIRMWARE SPOŁECZNOŚCIOWY**
>
> - **EN:** This is an **unofficial, non-commercial** community localization project **based on the original FNIRSI LCR-P1 v1.2.0 firmware** (`APP_LCR-P1-EN_V1.2.0_261111.bin`, © FNIRSI). All core measurement algorithms remain untouched. **Flashing this firmware is done entirely at your own risk.** Neither the author nor FNIRSI assumes responsibility for any damage caused by improper flashing. Shared on GitHub with permission from FNIRSI Support.
> - **PL:** To jest **nieoficjalny, niekomercyjny** projekt społecznościowy **bazujący na oryginalnym firmware FNIRSI LCR-P1 v1.2.0** (`APP_LCR-P1-EN_V1.2.0_261111.bin`, © FNIRSI). Algorytmy pomiarowe nie zostały zmodyfikowane. **Wgrywanie firmware odbywa się wyłącznie na własne ryzyko użytkownika.** Udostępnione na GitHubie za zgodą wsparcia technicznego FNIRSI.

Nieoficjalny, wielojęzyczny firmware dla testera elementów elektronicznych **FNIRSI LCR-P1** (bazujący na oficjalnym `APP_LCR-P1-EN_V1.2.0_261111.bin`) z **natywnymi znakami diakrytycznymi oraz pełną cyrylicą** w rozszerzonej czcionce `6×12 px`, plus opcjonalna polska edycja **DIY LAB** z dwukolorową animacją startową.

*Unofficial multi-language community localization for the **FNIRSI LCR-P1** component tester (based on official `APP_LCR-P1-EN_V1.2.0_261111.bin`), featuring native diacritics & full Cyrillic in an extended `6×12 px` font, plus an optional Polish **DIY LAB** animated boot screen edition. Ready-to-flash `.bin` binaries are available in [Releases](https://github.com/Werba14/LCR-P1-PL-FIRMWARE/releases).*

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
3. Uruchom oficjalne narzędzie **FNIRSI BootTool.exe** (do pobrania ze strony [fnirsi.com](https://www.fnirsi.com) lub z linku w `LCR-P1_Firmware_v1.2.0/LCR-P1 Firmware v1.2.0/README.txt`).
4. Wybierz port COM oraz wybrany plik `.bin` i kliknij **Update**.
5. W dowolnym momencie można bezpiecznie wrócić do oryginału, wgrywając `APP_LCR-P1-EN_V1.2.0_261111.bin`.

## Samodzielne budowanie wszystkich języków

Wymagany jedynie Python 3 (bez zewnętrznych zależności):

```bash
python scripts/build_all_languages.py
```

## Tabela wszystkich tłumaczeń

Poniższa tabela zawiera komplet wszystkich napisów interfejsu używanych w poszczególnych wersjach językowych (standardowe oznaczenia elektroniczne: `Vext:`, `Vf:`, `Vf1:`, `Vf2:`, `Ir:`, `hFE:`, `Ie:`, `Ube:`, `Vt:`, `Cg:`, `Uf:`, `Id:`, `Vg:`, `Idss:`, `Rds:`, `L:`, `vloss:`, `esr:`, `Cap:`, `Bat:`, jednostki oraz wyprowadzenia `B/C/E/G/S/D/A/K/T1/T2` pozostają bez zmian).

| EN (oryginał) | PL | DE | FR | ES | UA | IT | PT | CZ | TR | RU |
|---|---|---|---|---|---|---|---|---|---|---|
| `--- V:1.2.0 ---` | `-- PL V1.2.0 --` | `-- DE V1.2.0 --` | `-- FR V1.2.0 --` | `-- ES V1.2.0 --` | `-- UA V1.2.0 --` | `-- IT V1.2.0 --` | `-- PT V1.2.0 --` | `-- CZ V1.2.0 --` | `-- TR V1.2.0 --` | `-- RU V1.2.0 --` |
| `Low power` | `Słaba bat.` | `Akku leer` | `Bat. faible` | `Bat. baja` | `Розряджено` | `Bat. bassa` | `Bat. fraca` | `Slabá bat.` | `Düşük pil` | `Разряжен` |
| `s power off in` | `Wyłączy za  s` | `Aus in  s` | `Arrêt dans  s` | `Apagado en  s` | `Вимкн. за  с` | `Spegne in  s` | `Desliga em  s` | `Vypne za  s` | `Kapanıyor  s` | `Выкл. через  с` |
| `Voltage Regulator` / `Voltage Regulation` | `Dioda` | `Zener-` | `Diode` | `Diodo` | `Діод` | `Diodo` | `Diodo` | `Zenerova` | `Zener` | `Диод` |
| `Diode` *(Zener)* | `Zenera` | `Diode` | `Zener` | `Zener` | `Зенера` | `Zener` | `Zener` | `dioda` | `Diyot` | `Зенера` |
| `+/- Reverse` | `Odwrotna` | `Falsch` | `Polarité` | `¡Polaridad` | `Зворотна` | `Polarità` | `Polaridade` | `Opačná` | `Ters` | `Обратная` |
| `Insertion !` | `polaryz.!` | `gepolt !` | `inversée !` | `invertida!` | `полярн.!` | `invertita!` | `invertida!` | `polarita !` | `bağlantı !` | `полярн.!` |
| `Field-Effect` *(IGBT)* | `Tranzystor` | `Transistor` | `Transistor` | `Transistor` | `Транзистор` | `Transistor` | `Transistor` | `Tranzistor` | `Transistör` | `Транзистор` |
| `Tube-P-(IGBT)` | `Kanał P-(IGBT)` | `P-Kanal (IGBT)` | `Canal P-(IGBT)` | `Canal P-(IGBT)` | `Канал P-(IGBT)` | `Canale P-(IGBT)` | `Canal P-(IGBT)` | `Kanál P-(IGBT)` | `P-Kanal (IGBT)` | `Канал P-(IGBT)` |
| `Tube-N-(IGBT)` | `Kanał N-(IGBT)` | `N-Kanal (IGBT)` | `Canal N-(IGBT)` | `Canal N-(IGBT)` | `Канал N-(IGBT)` | `Canale N-(IGBT)` | `Canal N-(IGBT)` | `Kanál N-(IGBT)` | `N-Kanal (IGBT)` | `Канал N-(IGBT)` |
| `Test-In-Process` | `Trwa pomiar...` | `Messung läuft` | `Test en cours` | `Midiendo...` | `Тестування...` | `Test in corso` | `Testando...` | `Probíhá měření` | `Test ediliyor` | `Тестирование...` |
| `Unknown/No Component` | `Brak/Nieznany elem.` | `Kein/Unbek. Bauteil` | `Inconnu/Aucun comp.` | `Sin elem./Desconoc.` | `Немає/Невідомий` | `Nessun comp./Ignoto` | `Sem comp./Desconh.` | `Neznámá/Žádná souč.` | `Bilinmeyen/Parça yok` | `Нет/Неизв. элемент` |
| `/Or damaged` / `/Damaged` | `/Uszkodzony` | `/Defekt` | `/Endommagé` | `/Dañado` | `/Несправний` | `/Guasto` | `/Danificado` | `/Poškozená` | `/Arızalı` | `/Неисправен` |
| `Infrared Decoding` | `Dekodowanie IR` | `IR-Dekodierung` | `Décodage IR` | `Decodificación IR` | `Декодування ІЧ` | `Decodifica IR` | `Decodificação IR` | `Dekódování IR` | `IR Kod Çözme` | `Декодирование ИК` |
| `Address Code` | `Kod adresu` | `Adresscode` | `Code adresse` | `Cód. direcc.` | `Код адреси` | `Cod. indir.` | `Cód. ender.` | `Kód adresy` | `Adres Kodu` | `Код адреса` |
| `Command Code` | `Kod rozkazu` | `Befehlscode` | `Code cmd.` | `Cód. comando` | `Код команди` | `Cod. comando` | `Cód. comando` | `Kód příkazu` | `Komut Kodu` | `Код команды` |
| `Transistor(NPN)` | `Tranzystor(NPN)` | `Transistor(NPN)` | `Transistor(NPN)` | `Transistor(NPN)` | `Транзистор(NPN)` | `Transistor(NPN)` | `Transistor(NPN)` | `Tranzistor(NPN)` | `Transistör(NPN)` | `Транзистор(NPN)` |
| `Transistor(PNP)` | `Tranzystor(PNP)` | `Transistor(PNP)` | `Transistor(PNP)` | `Transistor(PNP)` | `Транзистор(PNP)` | `Transistor(PNP)` | `Transistor(PNP)` | `Tranzistor(PNP)` | `Transistör(PNP)` | `Транзистор(PNP)` |
| `Field-Effect` *(JFET/MOS)* | `Tranz. polowy` | `Feldeffekt` | `Effet de champ` | `Efecto campo` | `Польовий` | `Effetto campo` | `Efeito de campo` | `Unipolární` | `Alan Etkili` | `Полевой` |
| `Tube(N-jEFT)` | `Kanał N-(JFET)` | `N-Kanal (JFET)` | `Canal N-(JFET)` | `Canal N-(JFET)` | `Канал N-(JFET)` | `Canale N-(JFET)` | `Canal N-(JFET)` | `Kanál N-(JFET)` | `N-Kanal (JFET)` | `Канал N-(JFET)` |
| `Tube(P-JEFT)` | `Kanał P-(JFET)` | `P-Kanal (JFET)` | `Canal P-(JFET)` | `Canal P-(JFET)` | `Канал P-(JFET)` | `Canale P-(JFET)` | `Canal P-(JFET)` | `Kanál P-(JFET)` | `P-Kanal (JFET)` | `Канал P-(JFET)` |
| `Tube(P-E-MOS)` | `Kanał P-(E-MOS)` | `P-Kanal (E-MOS)` | `Canal P-(E-MOS)` | `Canal P-(E-MOS)` | `Канал P-(E-MOS)` | `Can. P-(E-MOS)` | `Canal P-(E-MOS)` | `Kanál P-(E-MOS)` | `P-Kanal (E-MOS)` | `Канал P-(E-MOS)` |
| `Tube(N-E-MOS)` | `Kanał N-(E-MOS)` | `N-Kanal (E-MOS)` | `Canal N-(E-MOS)` | `Canal N-(E-MOS)` | `Канал N-(E-MOS)` | `Can. N-(E-MOS)` | `Canal N-(E-MOS)` | `Kanál N-(E-MOS)` | `N-Kanal (E-MOS)` | `Канал N-(E-MOS)` |
| `Battery` | `Bateria` | `Akku` | `Batt.` | `Batería` | `Батарея` | `Batt.` | `Bateria` | `Baterie` | `Pil` | `Батарея` |
| `Waiting` | `Czekaj` | `Warten` | `Attente` | `Espere` | `Чекайте` | `Attesa` | `Aguarde` | `Čekejte` | `Bekle` | `Ждите` |
| `Calibration` | `Kalibracja` | `Kalibrier.` | `Calibrage` | `Calibrando` | `Калібрув.` | `Calibraz.` | `Calibrando` | `Kalibrace` | `Kalibrasyon` | `Калибровка` |
| `Please pull out` | `Proszę wyjąć` | `Bitte entfernen` | `Retirez le` | `Retire el` | `Вийміть` | `Rimuovere il` | `Remova o` | `Vyjměte` | `Lütfen çıkarın` | `Извлеките` |
| `(the) short connector` | `zworkę testową` | `Prüfbrücke` | `cavalier de test` | `puente de prueba` | `тест. перемичку` | `ponticello test` | `jumper de teste` | `test. propojku` | `kısa devre pini` | `тест. перемычку` |
| `Please insert the` | `Proszę włożyć` | `Bitte einstecken` | `Insérez le` | `Inserte el` | `Вставте` | `Inserire il` | `Insira o` | `Vložte` | `Lütfen takın` | `Вставьте` |
| `Calibration page` | `Strona kalibracji` | `Kalibrierung` | `Calibration` | `Calibración` | `Калібрування` | `Calibrazione` | `Calibração` | `Kalibrace` | `Kalibrasyon` | `Калибровка` |
| `Capacitance` | `Kondensator` | `Kondensator` | `Condensat.` | `Condensador` | `Конденсатор` | `Condensat.` | `Capacitor` | `Kondenzátor` | `Kondansatör` | `Конденсатор` |
| `Thyristor(bothway)` | `Triak` | `Triac` | `Triac` | `Triac` | `Симістор` | `Triac` | `Triac` | `Triak` | `Triyak` | `Симистор` |
| `Thyristor(one way)` | `Tyrystor (SCR)` | `Thyristor (SCR)` | `Thyristor (SCR)` | `Tiristor (SCR)` | `Тиристор (SCR)` | `Tiristore (SCR)` | `Tiristor (SCR)` | `Tyristor (SCR)` | `Tristör (SCR)` | `Тиристор (SCR)` |
| `Diode` | `Dioda` | `Diode` | `Diode` | `Diodo` | `Діод` | `Diodo` | `Diodo` | `Dioda` | `Diyot` | `Диод` |
| `Two diode` | `Dwie diody` | `Doppeldiode` | `2 Diodes` | `Diodo doble` | `Два діоди` | `2 Diodi` | `Diodo duplo` | `Dvě diody` | `Çift diyot` | `Два диода` |
| `Inductor` | `Cewka` | `Spule` | `Inductance` | `Bobina` | `Котушка` | `Induttanza` | `Indutor` | `Cívka` | `Bobin` | `Катушка` |
| `Resistance` | `Rezystor` | `Widerstand` | `Résistance` | `Resistencia` | `Резистор` | `Resistore` | `Resistor` | `Rezistor` | `Direnç` | `Резистор` |
| `Two Resistance` | `Dwa rezystory` | `2 Widerstände` | `2 Résistances` | `2 Resistencias` | `Два резистори` | `2 Resistori` | `2 Resistores` | `Dva rezistory` | `İki direnç` | `Два резистора` |
| `value:` | `Wart.:` | `Wert:` | `Val.:` | `Valor:` | `Знач.:` | `Val.:` | `Valor:` | `Hodn.:` | `Değer:` | `Знач.:` |
| `L_value:` | `L_wart.:` | `L_Wert:` | `Val. L:` | `L_valor:` | `L_знач.:` | `Val. L:` | `L_valor:` | `L_hodn.:` | `L_değer:` | `L_знач.:` |
| `R_value:` | `R_wart.:` | `R_Wert:` | `Val. R:` | `R_valor:` | `R_знач.:` | `Val. R:` | `R_valor:` | `R_hodn.:` | `R_değer:` | `R_знач.:` |

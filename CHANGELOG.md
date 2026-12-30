<p align="left"><img src="https://raw.githubusercontent.com/henols/firestarter/main/images/branding/firestarter_logo_horizontal.png" alt="Firestarter EPROM Programmer" width="400"></p>

# Changelog

This file records the changes to the Firestarter CLI (`firestarter_app`), the Firestarter
firmware (`firestarter_fw`) and the desktop UI (`firestarter_ui`). It is the only change log for
the project.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Each line starts
with **CLI**, **Firmware** or **UI** to show the part that changed.

**The CLI and the firmware must have the same first two version numbers.** A 3.1 CLI operates
3.1 firmware. When you upgrade, upgrade the CLI first and then the firmware.

A version with a `b` and a number, for example `3.1.0b5`, is a pre-release on the beta channel.
`pip install firestarter` does not install a pre-release. Refer to
[Beta Channel](https://github.com/henols/firestarter/wiki/Beta-Channel).

## [Unreleased]

### Added

- **Firmware:** the datasheet suites test the 3.3 V parts DS1230W, M48T128V, M48T512V, M48Z35V
  (SRAM) and AT29LV256 (0x05 page flash) at their datasheet VCC. The M48Z35V gets a new datasheet
  model; the other four use their existing models. A row with a VCC below 4.5 V is now a chip
  group like any other: the CLI still runs it only with `--force`, but the shield's 5 V supply is
  a hardware matter, and the suites do not copy that refusal. Each of the five rows fails the same
  datasheet rules as its 5 V twin. The other 3 V names (M48T59V, M48T35AV, M48Z35AV, M48Z59V,
  AT29BV/AT29LV, SST28LF/VF, SST29LE/VE and the 3.3 V names of 0x0E) stay without a model.
- **Firmware:** the datasheet suites cover the Fairchild FM27C010, FM27C040 and NM27C020 (0x08).
  Each part has its own datasheet model, pin map and chip group. The NM27C020 datasheet gives its
  code as 8F8E in the text and as 8Fh 07h in Table 2; the row and the model use 0x8F07 (#406).
- **Firmware:** the datasheet suites cover the Winbond W24010 (0x29, 128K x 8 SRAM). It has its
  own datasheet model, pin map and chip group, with write and read tests. A volatile SRAM gets no
  write-read test. The other 0x29 SRAM names with no datasheet (61512, 62512, 628256, W24020,
  W24040, W24512) stay untested. `Missing.txt` gives the reason for each.
- **Firmware:** the datasheet suites cover the Winbond W29C010 (0x05) with its own datasheet
  model, pin map and chip group. Its write, chip erase, chip ID and read tests pass. The
  AT29C040, AT29BV040, AT29LV040, W29C011, W29C512, W29EE010 and the ASD AE29F1008, AE29F2008
  and AE29F4008 stay untested: the datasheet library has no sheet for these names
  (`Missing.txt`). It has only the sheets of the A versions of the AT29C040, AT29BV040,
  AT29LV040, W29C011 and W29C512. A search of datasheetarchive and datasheet4u (2026-12) found
  no sheet for the W29C011, W29C512, W29EE010 or the three ASD names. With no sheet, no
  `[[same_spec]]` entry can put these six names into the group of a tested part.
- **Firmware:** the datasheet suites cover more 0x28 (SRAM and NV SRAM) names. These parts have
  their own datasheet model, pin map and chip group: Winbond W24256 and W2464; ST M48Z08Y,
  M48Z35AY, M48Z59 and M48T35AY. The M48Z59Y uses the spec of the M48Z59. The model has the
  BOK flag of the M48T35AY and the M48Z35AY, and the century bits of the M48T35AY. The M48Z59
  rows do not hold the E2 pin 26 high (#444).
- **CLI:** the datasheet library has the sheets of the W24256, W2464, M48Z08Y, M48Z35AY,
  M48Z35V, M48Z59 and M48T35AY.
- **Firmware:** the datasheet suites cover more 0x0D (28C-family EEPROM) names. These parts have
  their own datasheet model, pin map and chip group: the E and F options of AT28C16, AT28C17,
  AT28C64 and AT28C256; Atmel AT28HC16, AT28HC64, AT28PC64, AT28HC64B,
  AT28HC64BF, AT28HC256L, AT28MC010 and AT28C64B(Non-Standard); Microchip 28C16AF, 28C17A,
  28C17AF, 28C64A and 28C64AF; Catalyst CAT28C16A, CAT28C17A, CAT28C64A, CAT28C65, CAT28C257,
  CAT28C512 and CAT28C010; Xicor X2804A, X2816B, X2816C, X28C64, X28HC64, X28256 and X28C010;
  ST M28C64, M28C64A, M28256 and M28010; Samsung KM28C64, KM28C64A and KM28C65A; NEC UPD28C04,
  UPD28C64 and UPD28C256; Hitachi HN58C256AP; White WE128K8, WE256K8, WE512K8 and WME128K8. Each
  one cites its datasheet pages. Other names share the spec of their base part, for example
  AT28HC256 (AT28C256) and X28HC64(NonStandard) (X28HC64). The model has SDP per block, the
  uPD28C256 erase pulse (#439) and the status bits of the ST parts. The database rows of the
  AT28C64B(Non-Standard) (#435), the KM28C64 (#438) and the Maxwell 28C010/28C011 (#440) do not
  agree with the datasheet. The names that have no datasheet in the library are in
  `Missing.txt`.
- **Firmware:** the datasheet suites cover more 0x0D (28C EEPROM) parts. These parts have their
  own datasheet model, pin map and chip group: Atmel AT28C04 and AT28C04F; EXEL XL2804A. The
  AT28C04E uses the model and chip group of the AT28C04F. The XL2804A has no DATA polling, so its
  write fails on the DQ7 poll (#374).
- **CLI:** the datasheet library has the Atmel AT28C04 and EXEL XL2804A sheets. The XL2804A
  `vdd_mv` override cites its datasheet. The XL2804A `vcc_mv` is 5000, the datasheet supply
  (5 V ± 5 %), not the decoded 5500.
- **Firmware:** the datasheet suites cover more 0x10 flash parts. These parts have their own
  datasheet model, pin map and chip group: Catalyst CAT28F010, CAT28F020 and CAT28F512; ISSI
  IS28F020; ST M28F256 and M28F512; Intel M28F256; Intel 28F001BX-B. These names use the model and chip group of another part: HN28F101FP
  (HN28F101), M28F256 (ST) (M28F256 of SGS-Thomson) and SST28SF040 (SST28SF040A). The Intel
  M28F256 model reads its identifier with 80H only, and stops the erase after 80 pulses. The
  database rows of the IS28F020 (#427) and the Intel M28F256 (#428) do not agree with the
  datasheet.
- **Firmware:** the datasheet suites cover more 0x0E NV SRAMs. These parts have their own
  datasheet model, pin map and chip group: Dallas DS1249AB and DS1250AB; TI BQ4015YMA; ST M48T129Y,
  M48Z128Y, M48Z129Y and M48Z512Y. DS1249Y and DS1250Y use the model and chip group of DS1249AB and
  DS1250AB. The M48T129Y model has the 16 TIMEKEEPER registers (alarm with RPT5 and the month,
  watchdog, IRQ/FT, RST), and the M48Z129Y model has the open-drain RST and BL pins. The M48T513Y
  is a 36-pin module on a 32-pin row and has no model (#430). The 3.3 V names of 0x0E have no
  model: the host refuses them without `--force`. The datasheet library has the ST sheets of these
  parts in folder 47.
- **Firmware:** the datasheet suites cover more 0x0B (24-pin) EPROMs. These parts have their own
  datasheet model, pin map and chip group: ST M2716; Intel M2732A; Fujitsu MBM2732A; National and
  Fairchild NMC2732; National NMC27C32 and NMC27C32H; Intel M2732 (the M2732A model of the
  Intel M2732A sheet, which gives 25 V for the M2732). These names use the model, pin map and chip
  group of another part: ETC2716 and M2716 (SGS-Thomson) (M2716 of ST), M2716M (2716), M2732A (ST)
  (M2732A of SGS-Thomson), NMC27C16BQ (NMC27C16B), NMC27C32BQ (NMC27C32B), NMC27C32E (NMC27C32)
  and NMC27C32EH (NMC27C32H). The library has no NMC27C32Q sheet, so the NMC27C32Q has no model
  and no test. The VPP and the pulse width of each 0x0B write test are the
  database values of its chip group, and the test fails when they differ. The TI 2532 has a read
  test with a HARDWARE warning: the shield drives its A11 (pin 18) and PD/PGM (pin 20) as /CE and
  /OE, and the host refuses the row (#415).
- **Firmware:** the datasheet suites cover more 0x08 EPROMs. These parts have their own datasheet
  model, pin map and chip group: ST M27C2001 and M27C4001; AMD AM27C010, AM27H010 and AM27C040;
  Macronix MX27C1000, MX27C2000, MX27C4000, MX27C2000A, MX27C8000 and MX27C8000A; Atmel AT27C010,
  AT27C020, AT27C040 and AT27C080; Texas Instruments TMS27C010A, TMS27C020 and TMS27C040; National
  NM27C010 and NM27C040; Intel 27C010; Winbond W27C010, W27C020 and W27E040. These names use the
  model, pin map and chip group of another part: AT27C010L (AT27C010), TMS27PC010A and SMJ27C010A
  (TMS27C010A), TMS27PC020 (TMS27C020), TMS27PC040 and SMJ27C040 (TMS27C040), W27E010 (W27C010) and
  W27E020 (W27C020).
- **UI:** a Search chips window (button or Ctrl+K). It lists the chips with filters, and shows
  the facts and a drawing of the selected chip.
- **UI:** a programmer list with the connected USB boards by name. A panel shows the firmware,
  the hardware revision and the shield jumpers for the selected chip. Boards without Firestarter
  firmware are listed and marked. "Other port…" adds a port that the USB scan did not find.
  The list names each board, never its serial port: a typed port is "Serial port" until its
  board identifies itself. The panel shows the port.
- **UI:** a result dialog after every operation: the result, the facts and the details. A verify
  mismatch shows the bad bytes and "Go to first difference". A chip-ID mismatch lists the chips
  with the read ID.
- **UI:** a Pin layout window, and a Compare view that shows both files side by side with
  linked scrolling.
- **UI:** the log panel collapses to its bar (Ctrl+L) and keeps its size and level. Collapsed,
  the bar shows the last warning or error. The levels are Debug, Info, Warning and Error. Debug
  shows the package log and runs the operations with the firmware verbose flag. Each line shows
  the time with milliseconds.
- **UI:** a Board settings dialog (programmer panel and Tools menu). It shows and changes what
  the board stores: the shield revision override, the VPE divider R1 and R2, and the voltage
  reference (Calibrate with a measured 5V pin, or Reset to nominal). OK writes the changes and
  closes the dialog. Only a result that is not OK opens a dialog.
- **UI:** a Firmware dialog (programmer panel and Tools menu) installs and updates the
  programmer firmware. It works on a board with Firestarter firmware, on a board without
  firmware (Uno, 328PB board, Leonardo), and on a MicroPetal in its ROM loader. It lists the
  releases for the board, selects the newest, and names the action: Install, Update to,
  Reinstall or Downgrade to. On the Uno and the 328PB board it asks you to remove the chip from
  the ZIF socket first. The dialog cannot be closed while the firmware installs.
- **UI:** after each probe the UI reads the firmware releases. The programmer panel shows
  "update X available" for a newer release.
- **UI:** a MicroPetal in its ROM loader is in the programmer list as "MicroPetal (loader)".
  Only Firmware is available for it.
- **UI:** Help → About Firestarter shows the versions of the UI, the CLI package, Python and Qt,
  and the firmware channel. Copy puts them on the clipboard for a bug report.
- **UI:** Erase opens an Erase dialog. It has Chip erase (the default), Sector erase with an
  address in hex or decimal, and a blank check after the erase. Sector erase is available only
  for the `flash_nor_unlock` chips (protocol 0x06). The address must not be 0, because at
  address 0 the firmware erases the whole chip, and it must be in the chip. A sector erase has no
  blank check, because the blank check covers the whole chip. Cancel is the default button.
- **UI:** when an opened binary is not the size of the selected chip, a dialog shows both sizes.
  You can pad the data at an offset with a fill byte, truncate it to the chip size, or keep it
  as is. The file on disk does not change. Tools → Fit binary to chip shows the same dialog at
  any time. Tools → Split binary saves the buffer as chip-sized parts, also as even and odd
  bytes for a 16-bit pair, and asks before it replaces a file.
- **CLI:** `firestarter.api.Session.hardware_config()` reads what the board stores: the
  revision override, R1, R2 and the voltage reference. `REVISION_OVERRIDES`, `R1_RANGE` and
  `R2_RANGE` give the values that `set_hardware_config` accepts.
- **CLI:** firmware release helpers in `firestarter.api`: `is_newer_firmware`, `newer_release`,
  `default_release_channel` and `install_needs_empty_socket`. They open no port and use no
  network.
- **CLI:** shell completion works after install, with no rc-file edit. The wheel installs the
  bash, zsh and fish scripts under `share/`, and bash-completion loads the bash script for pip,
  `--user`, venv and pipx installs. For other installs, the CLI writes the script for `$SHELL`
  one time: zsh with oh-my-zsh to `$ZSH_CUSTOM/completions/`, fish to
  `~/.config/fish/completions/`. Plain zsh needs `fpath+=(~/.zfunc)` or the `eval` line.
- **Firmware:** a program argument selects the datasheet tests by name, for example
  `pio test -e native_ds -a "-f m27c512"`. `-f` runs the tests whose name includes the text,
  `-n` runs one test, `-x` leaves tests out, and `-l` lists the names.
- **CLI:** `firestarter.api.rail_target(chip)` gives the rail that the firmware uses for a chip
  (VPP or VPE), the programming voltage of the chip, and its acceptance window. A chip with no
  programming voltage gives `None`.
- **CLI:** `firestarter.api.chip_operations(chip)` tells whether a chip supports erase, blank
  check and chip ID, and gives the reason when it does not. Erase follows the rule of the `erase`
  command. Blank check is for an electrically erasable chip or a UV-EPROM, not for an SRAM or
  FRAM. Chip ID needs a chip ID in the database.
- **UI:** Tools → Adjust voltage, and a Voltage… button in the programmer panel. The window reads
  the VPP or VPE rail live while you turn the potentiometer. It shows the target and the
  acceptance window of the selected chip, and the reading is red outside the window. The button
  is off for a selected chip with no programming voltage. The Tools entry is always on.
- **UI:** a RAM test button for SRAM and NVRAM chips. A failure shows the first bad cell. A
  non-volatile part asks first, because the test overwrites its data.
- **UI:** Start and Size fields in the programmer panel for Read, Write, Verify and Blank check.
  Empty fields mean the whole chip. A result names the range used.
- **UI:** an Advanced… dialog next to Write: verify after the write, skip the erase, skip the SDP
  unlock, the pulse width and VPE as VPP. It shows only the options that apply to the chip, and
  the options reset to the defaults when the chip changes.
- **UI:** the hex view edits the data: type in the hex or the ASCII column, paste, fill, undo and
  redo. The title shows `*` for unsaved changes. The CRC32 and the checksum follow each edit.
- **UI:** open, save and compare Intel HEX and S-record files. Drag a file onto the window to open
  it. File → Open recent lists the last files.
- **Firmware:** a `[[same_spec]]` entry in `tools/pinmap/ds_rows.toml` puts a part into the
  datasheet chip group of another model, for the operations whose rules the two datasheets give
  the same. Each entry cites the datasheet pages. DS1245Y, M48T12, M48T18 and M48T59Y now share
  the groups of DS1245AB, M48T02, M48T08 and M48T59.
- **Firmware:** the datasheet suites cover the AT49F001 and AT49F001A families and the AMIC
  A29001T and A29001U, and the 28C04A and 28C04AF EEPROMs. `tools/dsgroups/ds_coverage.py`
  reports which chip names the suites test.
- **Firmware:** the datasheet suites test BQ4011YMA(TEST), DS1230AB(TEST), DS1230Y(TEST) and
  M48T08Y in the chip groups of BQ4011Y, DS1230AB, DS1230Y and M48T08. The datasheet library
  has the sheets of more SRAM and NVRAM parts (M48Z, M48T58, M48T35AV, FM1808B, FM18W08, W24257A,
  W2465), and `Missing.txt` names the parts that have no sheet.
- **Firmware:** the datasheet suites cover 19 more NOR flash parts (0x06): the SyncMOS and Mosel
  Vitelic S29C51001, F29C51001, V29C51001, S29C51004, F29C51004 and V29C51004 (top and bottom
  boot), the AMIC A290011T and A290011U, the Am29F002BB and Am29F002NBB, the AT49F040T, and the
  SST39SF010A and SST39SF020A.
- **CLI:** the datasheet library has the files of the 0x06 NOR flash names that no datasheet test
  covers (`datasheets/Memory_Datasheets/47`). `Missing.txt` names the parts that have no file.
- **Firmware:** the SRAM datasheet suite runs write_read and read on the protocol 0x29 rows
  BQ4013YMA(TEST), BQ4014YMA(TEST) and DS1245AB(TEST), with the BQ4013, BQ4014 and DS1245Y/AB
  datasheet specs. DS1245Y(TEST) is in the groups of DS1245AB(TEST).

### Changed

- **UI:** Erase, Blank check and Chip ID are on only for a chip that supports the operation
  (`firestarter.api.chip_operations`). A button that is off shows the reason as its tooltip,
  for example "A UV-EPROM is erased with UV light." It needs `firestarter` 3.3.2b4 or later.
- **UI:** the chip card shows VCC and VPP on separate lines, and no support status. The info
  view shows the `Cannot program` reason.
- **UI:** every operation calls `firestarter.api` in a worker thread. The UI no longer runs
  the CLI as a subprocess. It needs `firestarter` 3.3.2b2 or later.
- **UI:** the UI version follows the CLI line. The first 3.3 UI is `3.3.0b1` (before: `0.1.x`).
  Install it with `pip install --pre firestarter-ui`.
- **UI:** Force is a check box. Pin layout replaces Chip info. The log has no Save button.
- **UI:** a beta UI with a beta CLI package offers beta and stable firmware. A stable UI, or a
  beta UI with a stable CLI package, offers stable firmware only. The version number tells
  whether a release is a beta.
- **UI:** the programmer panel has one Hardware field: the revision in use, and the detected
  revision in parentheses when an override is set. The Board settings dialog shows the detected
  revision.
- **UI:** the programmer list and its refresh button are in the programmer panel. The top bar
  is removed: View → Toggle dark / light changes the theme. The jumper view has no caption.
- **Firmware:** the datasheet suites (`test_ds_*`) give every voltage its datasheet value. A pin is at
  one of four levels: `LOGIC_LOW`, `LOGIC_HIGH`, `VPP` or `VPE`. A test checks which level goes
  to which pin, not the value of a level. The routes of each shield come from its schematic, not
  from the jumper settings. The suites run only on request (`pio test -e native_ds`) and in the
  release of a beta tag. `pio test -e native` and the CI build do not run them. 404 tests find
  firmware behavior that the datasheet does not allow (46 issues). Two new issues: protocols
  0x0B and 0x07 (rows above 17.38 V) give the program pulse with the rail at VPE (#310), and
  protocol 0x10 programs and erases at VPE (#311). The datasheets need VPP there.
- **Firmware:** the datasheet test name filter matches only the test name, and `*` matches any
  run of characters. The guard tests check that the command reached the part. The strict tests
  check every datasheet rule.
- **Firmware:** a failing datasheet test starts each violation in its message with the rule key,
  for example `{tDH}`. After six violations the message gives only the keys of the others, so it
  shows each key. `test/native/avr/DATASHEET_TESTS.md` gives the finding of each key that the
  failing tests of the new 0x08 parts print.
- **Firmware:** the datasheet suites check only the rules of the datasheets and the schematics,
  not the firmware design. They check the data in both directions for each part with a database
  row: after a write the part holds each byte that the host sent, and after a read the host has
  each byte that the part holds. Each part model has the truth table of its datasheet and a test
  against it. The volatile SRAMs have a write and a read test again.
- **Firmware:** the 64 NOR flash part models of the datasheet suites have the truth tables of
  their datasheets, with the hardware autoselect rows and the reset rows.
- **Firmware:** each part of the datasheet suites has the pinout of its datasheet, and a pin-map
  test compares the bus of its host row with it. A pin that the shield cannot serve gives a
  warning, not a failure.
- **Firmware:** parts with the same bus cycles for an operation share one test. The first part
  of the group runs it and checks that the other parts still have the same command frame and
  wiring. The hand-written suites use part tables, and some of their tests have new names.
- **CLI:** every chip database row whose protocol uses a programming voltage (`0x07`, `0x08`,
  `0x0B`, `0x10`) has `vpp_mv`. It is 0 when the pin map has no VPP pin: SST28SF040 and
  SST28LF040. The CLI sends `vpp_mv` 0 for them, as before. `tools/build_db.py` writes a warning
  for each row of these protocols that has no usable VPP.
- **Firmware:** the datasheet suites use the corrected host pin maps: 29F002 (/RESET on pin 1),
  28F001BX (RP# on pin 30), 32-pin SRAM, 8 KB NVRAM, and line 13 held high on every 24-pin map.
  The AT28C16 SDP trace tests expect line 13 high. `tools/gen_sdp_bus_config.py` in the CLI
  repository names each `bus_config_t` field, so a mask no longer goes into the wrong field.
- **CLI:** a chip with CE, OE or an address line on a pin that the shield cannot drive is
  refused with "The chip is not supported." The `info` jumper note for VPP on socket pin 25 on
  Rev 0/1 and Rev 2.0/2.1 is "Not supported on this revision." Firestarter does not support
  socket adapters, and no text tells the operator to use one.
- **CLI:** firmware below version 3 is refused with "Firmware X is too old for this CLI. Install
  firmware 3.0.0 or later: 'firestarter fw --install'." The JP4 refusal for VPP on socket pin 21
  names "RURP shield Rev 2.2 and later". The `write` and `erase` help and the moved pin-map
  warnings state the current behaviour only.
- **CLI, Firmware, UI:** comments, docstrings and test messages state what the code does, with no
  planning tags, change history or issue numbers.
- **Firmware:** the VPP route of each 27C row and the VPP limits (the drop-path ceiling, the
  headroom and the low tolerance) come from the shared protocol tables. The values do not change.

### Removed

- **CLI:** the `info -a/--adapter` option and `EpromDatabase.get_adapter_table()`. The `info`
  pin drawing shows the same pin names.

### Fixed

- **CLI:** the Fairchild FM27C010 and FM27C040 rows program at 12.75 V, the datasheet VPP
  (12.5 to 13.0 V), with 50 µs pulses, the datasheet tPW. Before, they programmed at 12.0 V with
  100 µs pulses (#406).
- **CLI:** the chip database does not list TMS28F010B, TMS28F020, M28F201 (SGS-THOMSON and ST)
  and M5M28F101A. Their datasheets give PLCC, TSOP and SOP packages only, and the ZIF socket
  takes DIP parts only. Before, these names had the DIP pinout `DIP32_28F020`. TMS28F010,
  TMS28F010A and M5M28F101 keep their rows (#434).
- **CLI:** the Macronix MX26C1000 (0x08) programs at VPP 12.75 V (MX26C1000A datasheet p.2,
  p.9, p.15). The database gave 12.0 V, below the datasheet minimum of 12.5 V (#425).
- **CLI:** nine 32-pin 0x08 EPROM rows carry the program VPP of their datasheet: AMIC A27020
  (12.25 V), Cypress CY27C010/CY27H010 (12.5 V), Eon EN27C010 (12.75 V), Holtek HT27C010,
  HT27C020 and HT27C040 (12.5 V), OKI MSM27C201 and MSM27C401 (11.5 V) and WSI WS27C010L
  (12.75 V). Before, the rows had VPP 12 V (WS27C010L 13 V), and a write measured the rail
  against that value. WS27C010L also carries its datasheet program VCC, 6.25 V (before 5.5 V);
  the shield keeps its fixed 5 V VCC. The library has no CY27C010 sheet: that name shares the
  row of the CY27H010, which takes the lowest VPP of the CY27H010 range (#407).
- **CLI:** the 128K x 8 0x0E NV SRAM rows (DS1245AB/Y, BQ4013YMA, M48T128Y, M48T129Y, M48Z128Y,
  M48Z129Y) use the new pin map `DIP32_NVRAM_128K`, which does not hold pin 30 high. On the
  M48T129Y and the M48Z129Y, pin 30 is an open-drain output (IRQ/FT, BL) (#429).
- **CLI:** the 2732-family 24-pin rows of #413 program at the VPP, the program VCC and the pulse
  width of their datasheet. Intel 2732A and M2732A: 21 V (was 25 V; the datasheet says that more
  than 21.5 V damages the part). Intel 2732 and M2732: 25 V (not changed). SGS-Thomson and ST
  M2732A: 21 V (not changed). Fujitsu MBM2732: 25 V (was 18 V). Fujitsu MBM2732A: 21 V (was 18 V).
  Fairchild NMC2732: 25 V (was 13 V). National NMC2732: 25 V (was 12 V). Fairchild NMC27C32 (with
  NMC27C32E, NMC27C32EH and NMC27C32H): 25 V (was 18 V). Each of these rows has a program
  VCC of 5 V (was 5.5 V, except on the SGS-Thomson and ST M2732A) and a 50 ms program pulse (was 200
  us or 500 us); the NMC27C32H and NMC27C32EH have a 10 ms pulse. The shield keeps its fixed 5 V
  VCC. The Intel `2732,2732A,M2732,M2732A` row is now two rows, `2732,M2732` and `2732A,M2732A`. The
  Fujitsu `MBM2732,MBM2732A,MBM27C32,MBM27C32A` row is now three rows: `MBM2732`, `MBM2732A` and
  `MBM27C32,MBM27C32A` (not changed: no programming data in the datasheet archive). The Fairchild
  NMC27C32 row is now three rows: `NMC27C32,NMC27C32E`, `NMC27C32EH,NMC27C32H` and `NMC27C32Q`.
  The `NMC27C32Q` row keeps 18 V, 5.5 V and 200 us: the library has no NMC27C32Q sheet. A lookup
  by one name is not changed. `M2732A` and `NMC2732` need no `@MANUFACTURER` now, because all
  their rows program the same. A user override in `~/.firestarter/database.json` that gives the old
  comma-separated `part_number` must be changed. `tools/datasheet_overrides.json` can give a `split`
  list that moves names off an upstream row.
- **Firmware:** a `0x06` flash part that decodes its command cycles at 555h/2AAh can be written,
  erased, identified and read for lock status. With the new control flag `FLAG_UNLOCK_555`
  (`0x800`), the firmware sends the unlock and command cycles at 555h/2AAh, not at 5555h/2AAAh.
  The program-data and sector-erase address cycles do not change. `0x05` ignores the flag.
- **CLI:** the chip database has the unlock addresses of the SST29SF512/010/020/040,
  A29002T/U, A290021T/U, A29010 and A29512 from their datasheets, and the host sends
  `FLAG_UNLOCK_555` for these chips. These chips need firmware that has `FLAG_UNLOCK_555`:
  older 3.3 firmware refuses the flag with `MSG_ERR_BAD_COMMAND` and does no operation.
- **CLI:** a `dev test` blank-check step on a chip that is not blank gives the address and the
  value of the first byte that is not 0xFF. Before, the step showed `MSG_ERR_TIMEOUT` as its
  error, which is the host's own stop of the read. A blank check that does not complete still
  shows the firmware error. The SDP inhibited-write marginal reason does not tell you to update
  the firmware.
- **Firmware:** a Rev 0 or Rev 1 shield is detected again. The revision pins A3 and A2 have no
  pull-up on these shields, so the firmware reads them with the internal pull-up first. Before,
  a floating A3 could show Rev 2.3 on a Rev 1 shield, and the firmware then used the wrong
  control-register map.
- **CLI:** seven pin map defects, found from catalog facts only. A 32-pin SRAM or NVRAM has WE
  on pin 29 and A14/A15 on pins 3 and 31 (#314), and pin 30 held high on the smaller parts
  (#287). A `0x05`/`0x06` part with pin 1 bonded and 18 or fewer address lines holds pin 1
  (/RESET) high (#279). The 28F001BX holds RP# (pin 30) high (#267). AT29C256 and AT29LV256
  have WE on pin 1 and A14 on pin 27 (#277). An 8 KB NVRAM does not hold pin 26 high (#286).
  Every 24-pin map holds the VCC line high, so socket pin 28 has +5 V on a Rev 2.x shield
  (#302).
- **UI:** a `RAM test PASSED` line in the log shows as a success. The timing and speed at the
  end of a CLI line do not change how the UI shows the line.
- **UI:** in Compare, Next and Previous difference find a difference at offset 0, and offsets
  past the end of the shorter file.
- **CLI:** a write with a start address is refused before the port opens when the data goes past
  the end of the chip.

## [3.3.2] - 2026-12-22 (firmware)

### Added

- **Firmware:** the `0x0D` (28C EEPROM) protocol does the chip-ID check command.
- **Firmware:** an optional DAC regulation of the VPP rail on MicroPetal Uno (CMake option
  `RURP_MICROPETAL_VPP_DAC`, default OFF, empty-socket bench use only). On a DAC build, an EPROM
  write and an Intel flash write set the rail to the chip's `vpp_mv` and check it before any
  pulse. A regulation failure is an error that `--force` does not override. A DAC build refuses
  erase, chip-ID check and automatic pre-erase unless the host sends a validated voltage for the
  operation. Manual-potentiometer boards behave as before. Hardware gates stay open in
  [#194](https://github.com/henols/firestarter/issues/194): no 25 V or 27 V claim.
- **CLI, Firmware:** the command flag `0x400` (`FLAG_OP_VOLTAGE`) says that `vpp_mv` is the
  voltage for this erase or chip-ID operation. The CLI sends it only for a chip whose database row
  names that voltage. No shipped row does.
- **CLI, Firmware:** `firestarter ram-test <chip>` tests a volatile SRAM (protocols `0x27`,
  `0x28` and `0x29`) with the March C- algorithm. The firmware writes and reads every cell 40
  times, on four data backgrounds, and reports the first bad cell: its address, the expected
  value, the value read and the bad bits. It also tests a non-volatile part (NVRAM, timekeeper
  RAM, FRAM, protocol `0x0E`), and first says that all data on the part will be overwritten.
  The exit code is 0
  for a pass, 1 for a bad cell and 2 when the test cannot run to the end.
- **Firmware:** a build flag, `RAM_TEST`, is on by default. `-D RAM_TEST=0` removes the RAM
  test from a custom build and saves about 720 B of flash.
- **Firmware:** on `uno`, `uno328pb` and `leonardo`, a 4 s watchdog resets the board when a step
  stalls. The board then starts again with every high-voltage route off.
- **CLI, Firmware:** support for the MicroPetal Uno R1 (PY32F071) board, board id
  `micropetal`. To install its firmware, set BOOT0 high, connect USB and run
  `firestarter fw -i -b micropetal`. The CLI writes the image over the board's ROM USB-HID
  loader, and keeps the saved configuration and the option bytes. The firmware image enables the
  socket commands (read, write, erase and chip ID). A stable CLI offers the board, and every
  firmware release, stable or pre-release, includes `firestarter_micropetal.hex`. The board uses
  the USB identity `1209:FE57`, which is requested from pid.codes and not allocated yet.
- **Firmware:** native test suites (`test_ds_*`) that check each programming protocol against
  the datasheet of a real part. A pin-level model of each part records each break of a
  datasheet rule, with the PDF page. The suites have 1052 tests for the parts of 138
  datasheets. 407 tests find firmware behavior that the datasheet does not allow. Each of
  them has an issue (49 issues), for example the 28F010 algorithm, the 27C pulse algorithms
  and the 28C software chip erase. CI and the release build skip them.
  `pio test -e native_ds_strict` runs them. `test_ds_models` has 1713 tests of the models.
  The only sources of the tests are the chip datasheets, the shield schematics and the host
  pin maps and jumper rules. No test uses a value from the firmware or a bench result.
  The list is in `firestarter_fw/test/native/avr/DATASHEET_TESTS.md`. The datasheets are in
  `firestarter_app/datasheets/`.
- **Firmware:** the datasheet suites take each pin map from the CLI chip database row of the
  part (`test/native/avr/_shared/host_pin_maps.h`, generated by `tools/pinmap/` in this
  repository, 179 rows). `tools/pinmap/sync_to_subrepos.sh --verify` shows a pin map change in
  the CLI as drift. A limit of the shield hardware is a warning in the suites, never a known
  failure. The TI TMS2716 (#272) needs supplies that the shield does not have, so its test now
  gives a warning.

### Changed

- **Firmware:** the MicroPetal Uno data buffer is 4096 bytes (was 512). The CLI sends data in
  4096-byte chunks. A 64 KiB read is about 8% faster (1.73 s, was 1.88 s). A write does not
  change, because the chip programming time sets it.
- **Firmware:** a faster bus path for each byte. On all boards, an address write skips the MSB
  and control-register writes when only the low address byte changes. On MicroPetal Uno, a latch
  write uses direct register writes, and the default read strobe is 1 µs (was 3 µs; AVR keeps
  3 µs). A 64 KiB read takes 1.23 s on a MicroPetal (was 1.73 s), 3.98 s on a Leonardo (was
  4.22 s) and 4.77 s on an Uno (was 5.13 s).
- **Firmware:** on `uno` and `uno328pb`, the firmware sends a ready frame (`MSG_DATA_BOOT_READY`,
  `0xE9`) at the end of its start-up. Opening the port resets these boards.
- **CLI, Firmware:** `vpp_mv` 0 is a valid value in the command frame. A firmware step that
  needs a programming voltage (an EPROM or Intel flash write or erase) refuses `vpp_mv` 0 with
  `MSG_ERR_BAD_COMMAND`, reason `CF_REFUSE_MISSING_FIELD`. The 28C chip-ID check uses 12 V on
  A9 when the host sends 0.
- **Firmware:** reads and writes are faster on every chip family. The firmware keeps the
  remapped high address bits from one byte to the next, and calculates the control-register
  mask once for each command. A full W27C020 read takes 20.1 s on `leonardo` (was 27.4 s) and
  24.1 s on `uno` (was 30.9 s). The RAM test of an 8 KB FM1608 takes 15.8 s on `uno` (was 19.8 s).
- **Firmware:** on `uno` and `uno328pb`, each data chunk is about 55 ms faster. The fixed serial
  delays around each chunk are removed.
- **Firmware:** the data buffer is 1280 B on `uno` and `uno328pb` and 1792 B on `leonardo`. For
  the page-write chips (`0x05` and `0x0D`), the chunk size is rounded down to whole pages.

### Removed

- **CLI, Firmware:** the `py32f071` board. It was a placeholder for a PCB that was never built.
  Its USB DFU install, the `fw --usb-id` and `fw --dfu-probe` options and the `pyusb` dependency
  are removed too.
- **CLI, Firmware:** the board id `micropetal_uno`. It is now `micropetal`, and the CLI does not
  accept the old id. A board that has firmware from an earlier pre-release reports
  `micropetal_uno`: set BOOT0 high and run `firestarter fw -i -b micropetal`.

### Fixed

- **Firmware:** on ATmega328PB boards (`uno328pb`) the CPU runs at 8 MHz, the 16 MHz crystal
  divided by 2. At 16 MHz a 328PB board restarted at random during reads, so the CLI waited
  forever. It also sometimes switched VPP onto the chip in the socket, which erased a W27C512. A
  full W27C512 read now takes about 6.6 s, not 4.8 s. The bootloader and `fw --install` do not
  change. ([fw #171](https://github.com/henols/firestarter_fw/pull/171))

## [3.3.1] - 2026-11-12 (firmware), 2026-12-22 (CLI)

The CLI 3.3.1 and the firmware 3.3.1 are two different releases with the same number.

### Changed

- **Firmware:** the JSON parser and the jsmn library are removed. With the changes below, the
  firmware is about 3.9 KB smaller than 3.2.x on `uno`, `uno328pb` and `leonardo`.
- **Firmware:** the data buffer is 1024 B on `uno` and `uno328pb` (was 512 B) and 1536 B on
  `leonardo` (was 1024 B). The CLI sends bigger data chunks, so a read or write needs fewer
  round trips.
- **Firmware:** a stable image no longer measures the 28C page-load time. A pre-release image
  still measures it.
- **Firmware:** the overprogram pulse is removed. No chip used it.
- **Firmware:** a read timing above 1000 µs is refused. The JSON parser reduced it to 1000 µs.
  `firestarter dev consistency-check` refuses `--read-settling` and `--read-strobe` above 1000
  as a usage error, before it creates the output directory.
- **Firmware:** an undefined flag bit and a command frame with the wrong length are refused.
- **CLI:** a negative `write -a` address exits with code 2, and the refusal is on stdout before
  the port opens, as for `read`, `verify` and `blank`. Before, it exited with code 1 and the
  error was on stderr.
- **CLI:** the CLI does not wait 2 s after it opens the port of a MicroPetal Uno or a Leonardo.
  These boards do not reset when the port opens. The input drain after the open and at the end of
  a command is 0.1 s on these boards (was 0.5 s). An Uno, a USB-serial board and an unknown port
  keep the 2 s wait. A read command on a MicroPetal takes about 2.2 s (was 5.2 s).
- **CLI:** after it opens the port of an Uno, a USB-serial board or an unknown port, the CLI waits
  for the firmware ready frame, for a maximum of 2 s. It then drains the input for 0.1 s (was
  0.5 s). An `id` command on an Uno takes about 2.4 s (was 3.6 s). With firmware that does not
  send the frame, the CLI waits 2 s as before. A CLI before this change that connects to firmware
  that sends the frame logs one `Unknown message ID 0xe9` warning for each command.
- **CLI:** the CLI refuses a chip only when the shield cannot do the operation. It calculates
  each refusal from the facts of the chip: no protocol, a VPP above 25 V, CE, OE or an address
  line on a pin that the shield cannot drive, or too few address lines. `info` shows the reason
  on a `Cannot program:` line.
- **CLI:** a chip with a VCC below 4.5 V (a 3.3 V part) is refused. `--force` continues, with a
  warning that the shield supplies more than the chip's rating.
- **CLI:** the chip database holds facts only. The rows have no `support_status`,
  `unsupported_reason`, `verification_status`, `verification_note`, `source` or `provenance`
  key. A row has `vpp_mv` only when its protocol uses a programming voltage (`0x07`, `0x08`,
  `0x0B`, `0x10`) and its pin map has a VPP pin. For the other rows the CLI sends `vpp_mv` 0.
  The generator no longer sets `algorithm` to 0 to block a chip.
- **CLI:** the shield-revision check for VPP on chip pin 21 refuses only a Rev 0, Rev 1 or
  Rev 2.1 shield. It does not refuse a Rev 2.0-class or an unknown revision, because the CLI
  cannot see which JP4 header the board has.
- **CLI:** the software data protection unlock of a `0x0D` chip comes from the chip's
  `protect_on_after` fact (catalog flags bit 15), not from a list of chip names.
- **CLI:** `lock-status` runs the probe for a chip that the lock table knows by another name.
- **CLI:** `dev test` erases a page-write flash (`0x05`) chip, and does the blank check after
  the software erase of a `0x05` or `0x0D` chip.
- **CLI:** the `info` jumper notes are short and come from the pin map: "Adapter required." when
  VPP is on chip pin 21 of a 24-pin chip (Rev 0/1, Rev 2.0/2.1), "Cut JP5." when pin 1 carries A19
  or higher (Rev 2.x). The Rev 2.2 block is now "Rev 2.2 and later".
- **CLI:** `info -c` now prints only one JSON document, `{"database": ..., "pinmap": ...}`, so
  scripts can parse it. The titles and the pinout drawing are gone. The ambiguity note goes to
  stderr. This breaks a copy of the old output into `database.json` or `pin-maps.json`: copy the
  `database` and `pinmap` parts separately. ([#209](https://github.com/henols/firestarter/issues/209))
- **CLI:** `fw` has no `--pre` option. A pre-release CLI installs pre-release firmware by
  default. To install a stable firmware with a pre-release CLI, give `--firmware-version X.Y.Z`.
  A stable CLI never installs pre-release firmware.
- **CLI:** on a stable CLI, `fw` has only the options `-i/--install`, `-b/--board` and
  `-f/--force`. The options `--firmware-version`, `--list` and `--json` are on a pre-release CLI
  only. A stable CLI refuses them with `No such option`, so a script that uses `fw --list` or
  `fw --json` with a stable CLI must change.
- **CLI:** on a pre-release CLI, `fw --list` always shows the stable and the pre-release
  firmware. The Channel column shows which is which.

### Added

- **CLI:** `hidapi` installs with the CLI. The `micropetal` and `py32` extras are now empty, so
  `pip install 'firestarter[micropetal]'` still works.
- **CLI:** `firestarter.api`, a library interface for the UI and for scripts. `Session` reads,
  writes, verifies, erases, does the chip-ID check, the RAM test, calibration, voltage reads
  and the firmware update. Each method returns a value or raises a typed exception. It prints
  nothing and reads no stdin: a question goes to a `confirm` or `choose` callback, and the
  default answer is no. The CLI chip commands and `fw` use `Session`. Their output is the same.
- **CLI:** `firestarter.api.jumper_settings(revision, chip)` gives the shield jumper headers
  of a chip as data that a UI can draw. The revision in use (the override first, then the
  detected revision) selects the headers, and the chip sets the jumpers. The data comes from the
  same table as the `info` jumper notes.
- **CLI:** `firestarter.api.Session(verbose=True)` sets the firmware verbose flag on every chip
  operation. `firestarter.api.capture_log(on_line)` sends every log record, debug included, to
  a callback until it is detached. The CLI's `-v` still sets only the log level.

### Removed

- **CLI:** the support-status refusals (`read-only`, `adapter-required`,
  `protocol-not-implemented`) and the `[RO]` mark in `list`.
- **CLI:** the JP5 confirmation for a chip with A19 on socket pin 1, and the refusal of 12 V on
  pin 1 for a protocol `0x10` chip. The CLI cannot see if JP5 is cut.
- **CLI:** the blank check before a write. The firmware checks each byte that it writes.
  `write -b` is accepted and has no effect.
- **CLI:** the refusal of `ram-test` on a non-volatile part.
- **CLI:** the `fw --stable` option. A stable CLI installs stable firmware. With a pre-release
  CLI, give `--firmware-version X.Y.Z` to install a stable firmware.
- **CLI:** the `fw --allow-newer-firmware` option. `fw` always refuses firmware that is newer
  than the CLI.

### Fixed

- **CLI:** the `info` drawing of the Rev 2.2 and later JP4 header had the 24-pin and 28-pin poles
  swapped and the pins mirrored. The pole toward the board edge is for a 28-pin chip, and the pole
  toward the ZIF socket is for a 24-pin chip.
- **CLI:** the `info` pin drawing and the `info --adapter` table take every pin name from the pin
  map. A pin shared by OE and VPP shows `OE/VPP`, the 2532 pin 20 shows `CE`, and the adapter
  table no longer shows `WE` and `CE2` pins as `NC`.
- **CLI:** a MicroPetal firmware image that does not fit the application region is refused with
  an error message, not a Python traceback.
- **CLI:** `blank` on an SRAM or FRAM stops with exit code 2 and does not use the board. These
  parts have no blank state.
- **CLI:** `dev test` verifies on the same port that it wrote to.
- **CLI:** a VPP or VPE monitor tells the firmware to stop on every exit, including a timeout,
  Ctrl+C or an error.
- **CLI:** on a `leonardo`, the 1200-baud reset no longer follows the board to a port that is
  another device: an Uno, a USB-serial adapter, Firestarter firmware or the sketch of a second
  Leonardo. Before, where the operating system gives no USB location for the port, the CLI took
  the first new port, and avrdude could flash the wrong board. A port that is already the
  Leonardo bootloader is used without a reset.

## [3.3.0] - 2026-11-12 (CLI)

### Changed

- **CLI, Firmware:** the CLI sends each command as a fixed-layout binary frame, not as JSON. The
  COBS framing, the CRC8 and the data transfer do not change. This CLI cannot operate a board
  with older firmware, and older CLIs cannot operate this firmware. Upgrade the CLI first, then
  run `firestarter fw --install`. `fw` can still read the version of the older firmware so that
  it can replace it.
- **CLI, Firmware:** the binary command frame starts at version 3.3. The CLI refuses to install
  firmware older than 3.3, because it cannot operate that firmware.
- **CLI, Firmware:** the firmware sends voltages in millivolts, and the CLI formats them. The
  CLI shows the VPP to the millivolt. Before, it showed the VPP on a 100 mV grid, so a 12.449 V
  rail showed as 12.4 V.
- **CLI, Firmware:** `dev reg` and `dev addr` get the raw register values from the firmware, and
  the CLI draws the table. Before, `dev reg` showed no table at all.
- **CLI, Firmware:** `write --verify` tells the firmware to skip its final verify pass on the
  `0x07` and `0x08` EPROMs, because the CLI reads the region back itself. This saves about 0.7 s
  for each 64 KiB.
- **CLI, Firmware:** firmware that reads another version of the binary command frame answers
  with the version that it reads. The CLI then tells you to upgrade the CLI or the firmware,
  whichever is older.
- **CLI, Firmware:** a VPP above 25000 mV and a hardware revision that is not 0–5 or 255 are
  refused. The 3.2.x firmware refused them too (issue #140).
- **CLI, Firmware:** the CLI calculates the bandgap calibration for `firestarter cal --vcc`. The
  firmware reports its raw bandgap count, and the CLI stores the result. `cal --vcc` still
  refuses a reading above 10 V, before it opens the port.
- **CLI:** the CLI calculates the write time for each block. The firmware no longer sends it.
- **CLI:** 119 parts that need a 3.0 V or 3.3 V supply are refused. The shield supplies 5 V,
  which is above their maximum rating. FM16W08 runs at 5 V but is refused too (issue #171).

### Fixed

- **CLI:** SST28SF040, SST28LF040 and SST28VF040 are refused. The Intel 28F algorithm puts
  12 V on pin 1, and on these parts pin 1 is A18 (issue #154). `info` now shows A18 on pin 1
  and WE# on pin 31.
- **CLI:** the Intel 28F parts (28F256 to 28F020, 37 rows) use a new pin map that drives WE#
  on pin 31. Before, WE# stayed low for each read, status poll, program and erase. No bench
  test has proved a 28F write or erase yet (issue #172).
- **CLI:** `info` and `list` show a VPP only when the chip's pin map has a VPP pin.

## [3.2.6] - 2026-10-27 (CLI)

### Added

- **CLI:** `erase` erases the protocol-0x05 flash parts (AE29F2008, W29C010/020/040, AT29C and
  similar) when the board has firmware 3.2.2 or later (issue #62). On older firmware the CLI
  refuses the erase before the board starts it: some 3.0.0 pre-releases erased these parts with
  VPP on. `info` shows "Can be erased: yes (needs firmware 3.2.2 or later)".

### Changed

- **CLI:** with a hardware-revision override, `hw` shows the revision that the board detected as
  "Detected HW". Before, it showed it as "Override HW", which is the override itself. `config`
  still shows the override as "Override HW".

### Fixed

- **CLI:** a pre-release CLI offers the highest firmware release, stable or pre-release. Before,
  it chose only among pre-releases, and with firmware 3.2.2 published it offered 3.1.1b2.
- **CLI:** the CLI operates a board with a development build of the firmware (a version such as
  `3.2.2.dev48`). Before, it refused the board as outdated.

## [3.2.5] - 2026-10-27 (CLI)

### Fixed

- **CLI:** `fw --install --force` gives `-F` to avrdude, so that it installs on a board whose
  bootloader reports a different device signature, for example an ATmega328PB clone (issue #95).
- **CLI:** the MBM27C1000, MBM27C2000, HN27C301 and M27C1000 (SGS-Thomson) parts use their own
  pin map, with OE on pin 2 and A16 on pin 24. The shield drives pin 24 as OE, so these parts are
  refused as "adapter required", with the reason (issue #70).
- **CLI:** the TI 2532 is refused as "adapter required". The shield drives its pin 18 (A11) as CE,
  so only the lower 2 KB could be addressed.
- **CLI:** the AT27C011, D27011 and D27C011 are refused as "protocol not implemented", with the
  reason. The pin map reaches only 16 KB of their 128 KB (issue #136).
- **CLI:** the W27E257 programs at 12 V, from its datasheet. Before, the CLI used 13.5 V, the erase
  voltage.

### Added

- **CLI:** the Toshiba TMM27128AD.

## [3.2.4] - 2026-10-25 (CLI)

### Fixed

- **CLI:** the NEC uPD27128 and uPD27256 use the programming values from their datasheets.
- **CLI:** a chip whose pin map cannot reach all of its memory is refused.
- **CLI:** the 8 KB SRAM parts hold pin 26 high, and the 28-pin SRAM map is chosen by the address
  width.
- **CLI:** the 32-pin 28C EEPROMs strobe WE on pin 31.

### Added

- **CLI:** the Hitachi HN482764 / HN482764G and the Mitsubishi M5L2764K / M5L2764K-2.

## [3.2.3] - 2026-10-25 (CLI)

### Fixed

- **CLI:** the 2764 and 27128 parts hold PGM high during a read. Before, PGM was low, and the
  read and the verify of these parts were wrong.

## [3.2.2] - 2026-10-25 (CLI), 2026-10-27 (firmware)

The CLI 3.2.2 and the firmware 3.2.2 are two different releases with the same number.

### Fixed

- **CLI:** a chip name that selects rows that program differently (the same part number from two
  manufacturers, for example) is refused, and the CLI lists a qualified name for each row. Use
  `PART@MANUFACTURER` to select one row.
- **Firmware:** a NOR flash erase (protocol 0x06) waits until the part is ready, and reports a
  timeout or a part that is not blank after the erase. Before, the erase returned before the part
  had finished, and a read after it could show the chip ID as 0xFFFF (issues #86, #122).
- **Firmware:** a NOR flash sector erase above 64 KiB erases the correct sector (issue #117).
  The same fault prevented the software data protection cycles on the 28-pin AT29C256.
- **Firmware:** a NOR flash write at an address that is not 0 no longer erases a sector. Before,
  it erased the sector at the start address, and so the bytes below the start in that sector.
- **Firmware:** a 5 V page write (protocol 0x05) ends on the DQ7 data poll, confirmed by a second
  read.
- **Firmware:** the Intel 28F status register is decoded correctly, and a failed erase is no longer
  reported as a success (issue #116). VPP is measured before it goes to pin 1.
- **Firmware:** a command with a bus line that is not on the bus, a duplicate address line or a
  number that does not fit in 32 bits is refused (issues #115, #124, #130).
- **Firmware:** a write that ends with DONE before the end of its region is refused, and a stray
  frame during a write or a read is refused (issues #121, #129).
- **Firmware:** on the Uno, an error frame is no longer lost when the log buffer is full
  (issue #125).
- **Firmware:** the control pins start in the safe state (CE and OE high) before they become
  outputs, and the hardware revision is detected after the serial port is ready.
- **Firmware:** a VPP target above 25 V, a program pulse above 65535 µs, a calibration supply
  voltage above 10 V and an out-of-range revision value are refused.
- **Firmware:** a dev command that waits for the button stops after 30 s.

### Added

- **Firmware:** a software chip erase for the protocol-0x05 flash parts (issue #62). It needs the
  CLI 3.2.6 or later.

### Compatibility

- The firmware 3.2.2 operates with the CLI 3.2.0 and later. Only the TI 2532 changes: the
  firmware refuses its bus map. Its reads were already wrong. The CLI 3.2.5 refuses it with the
  reason.

## [3.2.1] - 2026-10-25

### Changed

- **CLI:** each timestamp that the CLI writes is ISO 8601 in Central European Time: CET
  (`+01:00`) in winter and CEST (`+02:00`) in summer. This applies to the `generated` field of a
  `dev test` report and of `validation-matrix.json`, and to the "Published" column of
  `fw --list`. Before, these timestamps were in UTC (`...Z`).
- **CLI:** the default output directory of `dev consistency-check`, `dev write-cycle` and
  `dev fault-inject` ends in an ISO 8601 basic-format time, for example
  `20261009T143056+0200`. Before, the name ended in `2026-10-09-143056`, in the local time of
  the computer, with no time zone.

### Fixed

- **Firmware:** a read, a write or a verify whose address range goes past the end of the device
  is refused before the bus is used, also when the range wraps around 32 bits (issue #120).

## [3.2.0] - 2026-10-25

3.2.0 contains all the changes after 3.1.0: the changes in this section, and the changes in
3.1.0b4 to 3.1.0b7. The most important new function is `firestarter cal`, which calibrates the
voltage readings of a board.

Upgrade the CLI first, then the firmware. A 3.1 CLI refuses to install 3.2 firmware.

### Fixed

- **CLI:** `blank` on a chip that is not blank, and `verify` on a chip that does not agree with
  the file, no longer show `ERROR: Timeout` and `Programmer error during READ`. The CLI stops the
  read at the first chunk that is different, and the firmware then stops the read with a
  timeout. This timeout is expected, so the CLI now shows only the result of the compare. A
  timeout that the CLI did not cause is still an error.
- **Firmware:** each command starts with default parameters. Before, a parameter that a command
  did not send kept its value from the previous command, for example the protocol, the VPP
  target or the bus map of the previous chip (issue #118).
- **Firmware:** a memory command with a missing parameter is refused, and the outputs go off
  immediately (issue #118).
- **Firmware:** the timeouts operate correctly when the millisecond counter of the board wraps
  around. This occurs after approximately 49.7 days without a reset (issue #123).
- **CLI:** `config` operates again with the 3.1.0 firmware. The CLI did not accept the shorter
  configuration answer that this firmware sends.
- **CLI:** `read`, `verify` and `blank` refuse a negative address, a size of 0 and an empty
  input file before they open the port. Before, the firmware refused the command, and the CLI
  then reported that it found no programmer. When the CLI finds no programmer, it now also
  shows the answer of the firmware.
- **CLI and firmware:** `config` refuses a value of R1, R2, the hardware revision or the
  bandgap that is out of range, and shows the permitted range. Before, the firmware replaced
  such a value with the default value and the CLI reported success. A refused command no
  longer changes the configuration in the memory of the board.
- **Firmware:** a configuration memory that holds data from a different program no longer sets
  a hardware-revision override. The firmware resets all such data to the default values. An
  override that you set yourself stays after a firmware update.
- **Firmware:** on the py32f071 board, the firmware no longer shows the "not calibrated"
  warning, and it refuses `cal`. This board does not use the bandgap calibration.
- **CLI:** when the firmware refuses a command, `dev test` disconnects and connects again for
  the next step.

### Version numbers

- The CLI 3.2.0b1 on PyPI was released by mistake on 2026-10-10. It has the same code as
  3.1.1b1. 3.2.0b2 and later releases replace it. The firmware has no 3.2.0b1.
- The CLI pre-releases 3.1.0b8 and 3.1.1b1, and the firmware pre-release 3.1.1b1, have no
  changes for users. The firmware pre-release 3.1.1b2 has the firmware fixes in this section.

## [3.1.0b7] - 2026-09-27 (pre-release)

### Fixed

- **CLI:** an entry in `~/.firestarter/database.json` that names the shipped chip in `name`
  replaces the shipped entry again. In 3.1.0b6, only `part_number` matched, so such an entry
  was added as a second entry and the shipped entry stayed in use. 3.1.0 is not affected.

## [3.1.0b6] - 2026-09-27 (pre-release)

### Fixed

- **CLI:** the 24-pin 5 V EEPROMs on the `DIP24_2816` pin map (AT28C04, AT28C16, X2816A,
  CAT28C16A, 28C16A and their siblings, 19 database entries) now write one byte at a time.
  Before, each write failed verification, because the tool sent 64-byte pages to parts that
  accept one byte for each write cycle.
- **CLI:** `erase` refuses the `DIP24_2816` chips. They have no erase command. Before, the erase
  stored bytes in the chip as data and reported success. To clear such a chip, write a file of
  `0xFF` bytes to it.
- **CLI:** `config --rev` accepts only the revision codes -1 to 5. Before, `--rev 2.2` set code 2
  (Rev 2.0) with no message. Use `--rev 4` for Rev 2.2.
- **CLI:** `info -c` prints the chip's real database entry and pin map. Before, it printed an
  "Unknown" entry in the 2.x format.
- **CLI:** an entry in `~/.firestarter/database.json` can name the shipped chip in `part_number`,
  as `info -c` prints it. Before, only a `name` field matched the shipped chip.
- **CLI:** `firestarter list | head` and `search` stop without a traceback when the reader closes
  the pipe.

### Changed

- **CLI:** the nine chips AT28C04, AT28C04E/F, AT28C16, AT28C16E/F, 28C04A, 28C04AF, 28C16A,
  28C16AF and UPD28C04 changed from `adapter-required` to `supported`. No chip of the
  `DIP24_2816` family is validated on real hardware yet.
- **CLI:** Click 8.5 or later is necessary. It adds PowerShell completion.

### Removed

- **CLI:** `list -v` (`--verified`). It always showed nothing. The validated chips are in
  [VALIDATED-EPROMS.md](VALIDATED-EPROMS.md).

## [3.1.0b5] - 2026-09-27 (pre-release)

### Added

- **CLI:** `firestarter cal --vcc <volts>` calibrates the voltage readings of one board. Measure
  the 5 V pin with a multimeter and give the value. `firestarter cal` without an option shows the
  stored calibration. `firestarter cal --reset` sets the nominal value again. It needs firmware
  3.1.0b4 or later, but it does not need the beta-only `dev` tools.
- **CLI:** `firestarter dev adc` shows the raw ADC counts for the rails off, VPP and VPE. It is a
  beta-only tool.

### Fixed

- **CLI:** `vpp` and `vpe` no longer stop at the first sample when the firmware sends a VCC
  warning.

## [3.1.0b4] - 2026-09-27 (pre-release)

### Added

- **Firmware:** each board stores a measured reference voltage (bandgap). The voltage readings of
  VCC, VPP and VPE use it. A board without a calibration uses the nominal 1100 mV, as before.
- **Firmware:** the firmware sends one warning for each command when the measured VCC is not
  plausible. This usually shows a board that needs `firestarter cal`.
- **Firmware:** a raw ADC readout command for `dev adc`. Only beta images have it.

### Changed

- **Firmware:** the VPP acceptance window. The high limit is now the target plus 3 % or plus
  500 mV, whichever is larger. The low limit stays at the target minus 5 %. Only chips with a VPP
  of 18 V or more get a different limit.
- **Firmware:** when the firmware finds a stored configuration from an older firmware, it keeps
  each field that is in range. It always keeps the shield-revision override.

### Fixed

- **Firmware:** on the Leonardo (ATmega32U4), the firmware now writes the MUX5 channel bit
  explicitly. The readings of this release do not change.

## [3.1.0] - 2026-09-26

The first stable release of the 3.x line. The previous stable release was CLI 2.0.9 with
firmware 2.0.6. This entry gives the changes since 2.0.9. The pre-release entries below give the
detail.

### Upgrading from 2.0.x

1. Upgrade the CLI: `pip install --upgrade firestarter`.
2. Make sure that `firestarter --version` shows 3.1.0 or later.
3. Install the firmware: `firestarter fw -i -b <board>`.

**Do not let a 2.0.x CLI install 3.x firmware.** A 2.0.x CLI offers the new firmware, but after
the install it cannot connect to the board. Each command then stops with
`No compatible programmer found on any port`. No chip is damaged. Upgrade the CLI to make the
pair work again.

If you have a chip-database override in `~/.firestarter/database.json`, write it again with the
new field names (refer to 3.0.0 pre-releases below).

### Added

- **CLI:** `verify` compares a chip with a file. `search` finds chips by part number.
- **CLI:** `dev test <chip>` runs a write-read-verify test on a chip. `--submit` sends the report
  as a GitHub issue.
- **CLI:** `info` shows the jumper settings for each shield revision and the pin layout of the
  chip.
- **CLI:** `write --verify` reads the chip again after the write and compares it with the file.
- **CLI:** `fw --list` shows the firmware releases. `fw` refuses firmware that is newer than the
  CLI. `--allow-newer-firmware` installs it anyway, but that pair is not tested.
- **CLI:** a new generated chip database: 746 chips from 59 manufacturers. Each chip has an
  explicit programming algorithm.

### Changed

- **CLI:** Python 3.11 or later is necessary. 2.0.x worked with Python 3.9.
- **CLI:** the command line uses Click. The shell-completion setup changed. Refer to
  [Shell Completion](https://github.com/henols/firestarter/wiki/Shell-Completion).
- **CLI + Firmware:** the CLI does the verify and the blank check. The firmware only reads the
  chip.
- **CLI + Firmware:** the commands from the CLI to the firmware use COBS framing and a CRC8
  checksum.
- Report issues at [henols/firestarter](https://github.com/henols/firestarter/issues). The
  sub-repositories do not accept issues.

## [3.1.0b3] - 2026-09-26 (pre-release)

### Added

- **CLI:** `fw` refuses to install firmware whose first two version numbers are higher than the
  CLI's. The patch number and the `bN` suffix are not compared. `--allow-newer-firmware` installs
  anyway, but that pair is not tested. `--force` does not skip this check. `fw --list` still shows
  all releases, so you can find a version for `--firmware-version`.

## [3.1.0b2] - 2026-09-25 (pre-release)

### Added

- **CLI:** `info` draws the jumper headers for the pin map of the chip. It marks the jumper that
  the chip needs.

### Changed

- **CLI:** `info` gets the VPP and erase lines from the measured shield behaviour.

## [3.1.0b1] - 2026-09-24 (pre-release)

### Changed

- **CLI + Firmware:** `verify` and `blank` read the chip and compare the data on the computer.
- **CLI:** the blank check before a write moved from the firmware to the CLI. `write -b` still
  skips that check. The erase still occurs.

### Removed

- **Firmware:** the verify command and the blank-check command. Their command numbers (6 and 4)
  will not be used again.
- **Firmware:** the skip-blank-check control flag (`0x08`).

### Compatibility

- An older CLI with 3.1.0b1 firmware: `verify` and `blank` stop with
  `ERROR: Unknown command`. `write` does not refuse a UV EPROM that is not blank.
- A 3.1.0b1 CLI with older firmware: `verify` and `blank` work. Install the matching firmware
  with `firestarter fw -i`.

## 3.0.0 pre-releases

The 3.0.0 line had pre-releases only. These are the changes that affect users.

### Changed

- **CLI:** the chip database stores numbers without units. `vcc`, `vdd`, `vpp` and
  `pulse_duration` became `vcc_mv`, `vdd_mv`, `vpp_mv` and `pulse_duration_us`. An override file
  with the old names does not load.
- **CLI + Firmware:** the `algorithm` field of a chip is the only value that selects the
  programming method. The CLI refuses a chip that has no `algorithm` before it sends a command.
- **CLI + Firmware:** COBS framing and a CRC8 checksum on each command. There is no fallback to
  the old plain-text commands. An old CLI cannot operate new firmware, and a new CLI cannot
  operate old firmware.

### Fixed

- **CLI:** `info` shows VCC 5.0 V for the AT28C family and 55 other EEPROMs. Before, it showed
  the 4.0 V verify voltage.

## 2.0.x and older

Refer to the GitHub releases of
[firestarter_app](https://github.com/henols/firestarter_app/releases) and
[firestarter_fw](https://github.com/henols/firestarter_fw/releases).

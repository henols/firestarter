# Investigation: reaching all 128 KB of the 27011 (issue #202)

Status: **partial**. Question 1 (datasheet) could not be answered from a primary source.
Questions 2 to 4 are answered from the repository, and each claim names its source.
Nothing in the database, generator, firmware or app changed.

## Evidence labels

- **Source**: read in this repository (file and line named).
- **Inference**: derived from source. Not measured.
- **Unverified**: not confirmed by a datasheet or a measurement.

## 1. Page-select mechanism of the 27011

The Intel 27C011 and 27C513 datasheets exist (indexed by datasheetarchive.com, OCR
text only). The investigation could not download the PDF. The OCR snippets that
were reachable state only:

- 8 pages of 16 K x 8 (1 Mbit).
- "Automatic Page Clear": the part resets to page 0 on power-up and on the RST signal.
- 28-pin JEDEC compatible, "single-trace modification for retrofitting 27128-based designs".

**Unverified (no page reference available)**: which pin is RST, which pin or sequence loads the page number, and the
required levels and timing. `firestarter/data/pinouts.json` (`DIP28_27011`) says the
same: its pin functions are the 27128 functions and "no 27011 datasheet was found to
confirm them". The conclusion in section 3 depends on this gap.

Action to close it: get the Intel 27C011 datasheet PDF (the Intel Memory Components
Handbook, 1990, on bitsavers, is a candidate) and read the pin table and the page-load
timing diagram.

## 2. What the shield can drive, per revision

Common facts (source):

- `DIP28_27011` has 14 address pins (`pinouts.json`). The chip needs 17 address bits.
  `tools/build_db.py` (~L990-1015) therefore marks the three rows
  (AT27C011, D27011, D27C011) `protocol-not-implemented`.
- The control register has these outputs: A16, A17, A18 (via `CTRL_ADDRESS_LINE_16/17/18`),
  A9 enable, VPE, pin-1 VPP switch, R/W, VPP regulator, drop enable
  (`firestarter_fw/include/rurp_pinout.h` L56-76).
- On Rev 2.x, logical A18 aliases the physical pin-1 VPP switch
  (`platform/py32f071/DESIGN.md` L334). Pin 1 is a VPP-class switch, not a general logic output.
- Pin 1 of a 28-pin part reaches the switch through jumper JP3 (Rev 0/1) or JP4 (Rev 2.x)
  (`firestarter_fw/CLAUDE.md`, jumper section; `firestarter_app/firestarter/jumper_table.py` L327).
- A read drives the VPP bus line high on 32-pin VPP-on-pin-1 parts (issue #142).

| Revision | Read possible | Write possible | Needs new handler | Basis |
|---|---|---|---|---|
| Rev 0 | Unknown | Unknown | Yes | A16..A18 latch bits exist. Which socket pins they reach on a 28-pin part is not documented in the repository. Inference only, not measured. |
| Rev 1 | Unknown | Unknown | Yes | Inference, not measured: same as Rev 0 (`rurp_pinout.h` L154-163). |
| Rev 2.0 to 2.3 | Unknown (possible for the 16 KB page 0 today) | Unknown | Yes | Schematic-derived, not measured: `document/rurp_ctrl_reg_rev2.png` shows latch outputs on P1, P2, P30, P31. For a 28-pin part the ZIF mapping to those nets is not in the repository. |
| MicroPetal Uno | As the shield revision | As the shield revision | Yes | Source, not measured: MicroPetal drives the same RURP shield as the AVR boards, so the shield rows above apply. fw #161 removed the provisional-map gate that refused memory commands. Nobody has bench-checked the socket output (`platform/py32f071/DESIGN.md`, "Socket operations"). |

Reading the table: "Unknown" means the repository has no evidence either way. It
does not mean "no". The first thing the shield must prove is which latch output reaches
which 28-pin socket pin. That needs a continuity check on a real board.

## 3. Whole-chip read: current firmware or new handler?

**Inference**: a new handler is required. Protocol `0x07` does a linear sweep over
`address-bus-pins` (14 lines here). No command in the frame carries a page number or a
page-load sequence. The firmware dispatches only on `handle->protocol`
(`firestarter_fw/CLAUDE.md`), so a page-load step needs either a new protocol value or
new fields in the command frame (generated from `tools/protocol/command_frame.toml`).

Sequence the handler must send (**unverified**, depends on section 1):
reset to page 0, then for each of 8 pages: load the page number, sweep 16 KB, and
repeat. The host reassembles 8 x 16 KB.

Writing is a separate question. No 27011 programming algorithm was examined.
Do not drive 12 V VPP onto a pin that may be the page pin or RST until the datasheet
is read: that is an electrical hazard to the part.

## 4. `support_status`: global or per revision?

`support_status` is one global value per chip row, set by the generator at database
build time. `resolve_chip` refuses on that value. The reachable address lines depend
only on the pin map today, so a global value is correct today.

If a handler is added and only some revisions can drive the page pins, the refusal
must use the detected revision. The firmware already reports the hardware revision
in the `MSG_OK_READY` ack, so the host can decide after the probe. A per-revision rule
would add a revision-dependent branch in `resolve_chip`, which currently has none.
This is a design choice for a follow-up issue.

## Recommended next steps

1. Obtain the Intel 27C011 datasheet and fill section 1 (pin table, page-load timing).
2. Measure on a Rev 2.x board which socket pin each of the latch outputs reaches in the 28-pin ZIF position (JP4 poles).
3. If both are favourable, open an issue for a paged-read handler. Include the frame change, the generator change, and the per-revision refusal.

Ref #202, #136, #173.

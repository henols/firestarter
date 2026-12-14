# Intel 28F (0x10): bench test for WE# on pin 31

Issue: henols/firestarter#172. Related: #154, app #127, app #128.

**Status: no bench proof exists.** This file holds a code review and the instructions for a bench
test. A code review is not a hardware result. Do not close #172 from this file.

## Code review (read only, no hardware used)

App #128 moved the 37 supported Intel 28F rows (algorithm `0x10`) from `DIP32_STD` to
`DIP32_28F020`. That map has `rw-pin` 31, so the host sends pin 31 as the `rw_line`.

| Cycle | Function | WE# (pin 31) |
|---|---|---|
| Array read | `memory_get_data` (`firestarter_fw/src/proms/memory.cpp`) calls `mem_util_remap_address_bus` with `READ_FLAG` | High |
| Status-register poll | `flash_intel_poll_sr` (`src/proms/flash_intel.cpp`) reads through `firestarter_get_data` | High |
| Chip-ID read after `0x90` | `mem_util_read_u16_be` reads through `firestarter_get_data` | High |
| Command and data cycles (`0x40`, data, `0x20`, `0xD0`, `0x50`, `0xFF`, `0x90`) | `memory_set_data` calls `mem_util_remap_address_bus` with `WRITE_FLAG`, then pulses CE | Low |

`mem_util_remap_address_bus` ORs `rw_high_mask` into the address word when the flag is `READ_FLAG`.
Before #128, WE# stayed low for every cycle.

During a command cycle WE# is held low and CE is pulsed. The 28F part should latch the command on
the rising edge of CE. This follows from the general 28F datasheet behavior. It was not checked
against a datasheet in this review. The bench test must confirm it.

### Points for the maintainer (not changed by this work)

1. `flash_intel_erase_execute` sends only `0x20` then `0xD0`. The classic Intel 28F010 and 28F020
   algorithm programs every byte to `0x00` before the erase, to prevent over-erase. The code has
   no such step. The bench test is the first test of this.
2. The erase poll timeout is 15 s. A worn 28F020 can take longer. A timeout is a result to report,
   not a pass.

## Instructions for the bench tester

### What you need

- One 28F part for each die size class if possible, for example P28F010 and P28F020. Use spare
  parts: an erase can over-erase a part.
- A Firestarter shield with 12 V VPP on socket pin 1. Write down the shield revision.
- The jumper setting for `DIP32_28F020`: JP1 = A13, JP2 = A17, JP3 = PIN32. On Rev 2.0/2.1 JP4 is
  open. On Rev 2.2/2.3 JP4 has no jumper. Run `firestarter info <chip>` for the setting that
  matches your shield.
- The firmware version and the app version.

The chip names are in the issue. If a name selects more than one row, use `PART@MANUFACTURER`
(for example `P28F010@INTEL`).

### Steps for each part

1. `firestarter read <chip> before.bin`. Keep the file.
2. `firestarter erase <chip> --blank-check`. The blank check must pass.
3. Make a known test image the size of the chip. `firestarter write <chip> test.bin`.
4. `firestarter read <chip> after.bin`. Compare `after.bin` with `test.bin` (`cmp`). They must be
   the same.
5. Run `firestarter dev test <chip>` and attach the report. (`dev test` is a pre-release or
   `FIRESTARTER_DEV_TOOLS=1` command.)

### Optional: probe pin 31 with an oscilloscope

Expected: WE# high during reads and status polls. WE# low during command and data cycles.

### Report

Post on #172: the chip, the shield revision, the firmware and app versions, the jumper settings,
the result of each step and the `dev test` report.

If a step fails, record which step failed and attach the complete terminal output. Label the
result `cause:firmware` or `cause:database`.

A community `dev test` PASS on any row in the issue list also counts as proof.

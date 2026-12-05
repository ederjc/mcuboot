- Swap upgrade modes and imgtool now accept a flash write alignment
  (`MCUBOOT_BOOT_MAX_ALIGN`, `--align`, `--max-align`) of up to 512 bytes,
  for devices such as Infineon PSoC 6 that program whole 512-byte rows.
- imgtool `sign` now rejects a `--max-align` smaller than `--align`, and the
  `MCUBOOT_BOOT_MAX_ALIGN` range check now also applies when swap-using-scratch
  is selected implicitly.

- Swap upgrade modes and imgtool now accept a flash write alignment
  (`MCUBOOT_BOOT_MAX_ALIGN`, `--align`, `--max-align`) of up to 512 bytes,
  for devices such as Infineon PSoC 6 that program whole 512-byte rows.

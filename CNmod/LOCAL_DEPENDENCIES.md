# Local regeneration dependencies

These files are required only for full data/texture regeneration and must remain untracked:

- A legally obtained Majora's Mask US ROM.
- Majora's Mask decomp headers under `.reference-mm-decomp/`.
- MM Reloaded source textures, including `nes_font_static` and Recomp pause-screen DDS files.
- `NotoSansCJKsc-Regular.otf` as the fallback font.
- Locally licensed project fonts used by the existing generators:
  - `华康黑体w7.ttf`
  - `华康新综艺体.ttf`
  - `MFHaoYing_Noncommercial-Regular.otf`
- LLVM/Clang 18 and `RecompModTool.exe`.

Do not commit ROMs, extracted commercial texture packs, or font binaries without explicit
redistribution permission.

# landstalker_disasm

Disassemblies of Landstalker ROMs.

## Build instructions

- Run the `build.bat` (Windows) or `build.sh` (Linux) script - this will assemble the previously disassembled files. If no changes have been made to the disassembly, you should end up with a file identical to the various release ROMs.
- The following command line parameters can be passed to the build script:
    - `-r`: Specify ROM region. Can be one of `JP`, `US`, `EUR`, `FR`, `DE` or `BETA`.
    - `-e`: Build a 4MByte expanded ROM. This increases the size of the ROM to 4 Megabytes, significantly increasing the available storage space for modifications.
    - `-o`: Specify the output ROM filename.
    - `-c`: Build with the open-source toolchain (see below) instead of the bundled `asm68k.exe` and `asw.exe`.

*Note:* Linux users will need to install `wine` in order to build the ROM with the bundled tools. Python is required for generating the ROM checksum.

### Open-source toolchain

With `-c`, the 68000 code is assembled with [clownassembler](https://github.com/Clownacy/clownassembler), an open-source reimplementation of `asm68k`, and the Z80 sound driver with the native [Macroassembler AS](http://john.ccac.rwth-aachen.de:8000/as/) (`asl` and `p2bin`). No `wine` is needed. Both produce ROMs identical to the bundled tools.

- Build clownassembler with CMake and put `clownassembler_asm68k` on your `PATH`.
- Build or install AS and put `asl` and `p2bin` on your `PATH`. On Windows, AS builds name the assembler `asw.exe`, which is what `build.bat` looks for. Prebuilt binaries for both are available from [asl-releases](https://github.com/flamewing/asl-releases/releases), which is what the CI builds use.
- Alternatively, set the `CLOWNASM`, `ASL` and `P2BIN` environment variables to the executables.

clownassembler does not support `module`/`modend`, so with `-c` the build script first writes a flattened copy of the source to `.clownasm/` (local labels inside a module are renamed `Module__label`), using `tools/build/clownasm_prep.py`. The source itself is unchanged, and both toolchains build from it. Symbol names in the `.sym` file therefore differ between the two toolchains.

clownassembler also does not implement the `op+`, `os+` and `ow+` optimisations, so code that must assemble the same with both toolchains should give explicit operand sizes rather than relying on them.

Enjoy!

## Credits

- [Wiz](https://github.com/wizardwhosaysni) for his excellent work on disassembling the Shining Force II audio driver. This project would have taken a lot longer to complete without his work.

## Notes on disassembly

- The [Landstalker Editor](https://github.com/lordmir/landstalker_editor) is designed to work on this disassembly. It can detect, decompress, edit and recompress the various assets.

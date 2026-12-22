# landstalker_disasm

Disassemblies of Landstalker ROMs.

## Build instructions

### Get the US ROM from an existing Steam purchase

[SEGA delisted Landstalker from Steam](https://support.sega.com/hc/articles/29776767664145) in December 2024. If you already own it on Steam, you can still download it from your library.

1. Install **SEGA Mega Drive & Genesis Classics** from your Steam library. If you own the games individually, make sure Landstalker is installed under **Properties → DLC**.
2. Right-click the collection in your library and select **Manage → Browse local files**.
3. Open the `uncompressed ROMs` folder and copy [`LandStalker_USA.SGD`](https://steamdb.info/depot/71118/) into a new `roms/` folder at the root of this repository. Leave the original in Steam's installation folder.
4. Rename the copy to `landstalker_us.bin`. If your file manager hides extensions, enable them first so you can replace `.SGD`.

Renaming only changes the filename. You can also pass the `.SGD` file directly to the extractor below. It checks the file contents against the supported US ROM before writing any assets.

### Extract the game assets

The disassembly includes the source code. Supply your own unmodified 2 MByte ROM for the region you want to build. From the repository root, run the following commands for a US build (the default).

```sh
python3 tools/build/extract_assets.py roms/landstalker_us.bin
./build.sh
```

On Windows, use `python` instead of `python3` and run `build.bat`. Keep input ROMs in the ignored `roms/` directory or outside the repository so the build cannot overwrite them with its default output.

The extractor identifies each ROM by SHA-256, regardless of filename. It reads offsets and sizes from [the asset manifest](metadata/rom_assets.csv) and writes to `assets_packed/`, which Git ignores. You can pass several ROMs at once or run it again to add another region. Existing files are preserved unless you specify `--force`, which overwrites local edits to the extracted files.

Each standard build needs only its matching ROM. The `BETA` target requires the matching prototype. Some expanded builds also use assets from another region.

| Expanded target | Additional ROM needed |
| --- | --- |
| US, EUR | None |
| JP | US, EUR, FR, DE or BETA |
| FR, DE | US, EUR or BETA |
| BETA | JP |

### Assemble the ROM

- Run `build.bat` (Windows) or `./build.sh` (Linux) from the repository root. With unmodified source and assets, the output should match the original ROM unless `-e` is used.
- The following command-line parameters can be passed to the build script:
    - `-r`: Specify ROM region. Can be one of `JP`, `US`, `EUR`, `FR`, `DE` or `BETA`.
    - `-e`: Build a 4MByte expanded ROM. This increases the size of the ROM to 4 Megabytes, significantly increasing the available storage space for modifications.
    - `-o`: Specify the output ROM filename.
    - `-c`: Build with the open-source toolchain (see below) instead of the bundled `asm68k.exe` and `asw.exe`.

*Note:* Linux users will need to install `wine` in order to build the ROM with the bundled tools (the open-source toolchain does not require `wine`). Python 3 is required for generating the ROM checksum.

### Open-source toolchain

With `-c`, the 68000 code is assembled with [clownassembler](https://github.com/Clownacy/clownassembler), an open-source reimplementation of `asm68k`, and the Z80 sound driver with the native [Macroassembler AS](http://john.ccac.rwth-aachen.de:8000/as/) (`asl` and `p2bin`). No `wine` is needed. Both produce ROMs identical to the bundled tools.

- Build clownassembler with CMake and put `clownassembler_asm68k` on your `PATH`.
- Build or install AS and put `asl` and `p2bin` on your `PATH`. On Windows, AS builds name the assembler `asw.exe`, which is what `build.bat` looks for. Prebuilt binaries for both are available from [asl-releases](https://github.com/flamewing/asl-releases/releases), which is what the CI builds use.
- Alternatively, set the `CLOWNASM`, `ASL` and `P2BIN` environment variables to the executables.

clownassembler does not support `module`/`modend`, so with `-c` the build script first writes a flattened copy of the source to `.clownasm/` (local labels inside a module are renamed `Module__label`), using `tools/build/clownasm_prep.py`. The source itself is unchanged, and both toolchains build from it. Symbol names in the `.sym` file therefore differ between the two toolchains.

clownassembler also does not implement the `op+`, `os+` and `ow+` optimisations, so code that must assemble the same with both toolchains should give explicit operand sizes rather than relying on them.

### GitHub Actions

All three workflows download `landstalker_roms.zip` from a release tagged `v1` in a private GitHub repository. Attach the ZIP as a release asset. If no matching attachment is found, CI also checks for the ZIP at the repository root in tag `v1`. Include all six original 2 MByte ROMs (US, JP, EUR, FR, DE and BETA) and keep the ZIP under 16 MBytes. CI verifies the ROMs in memory before extracting the assets.

Configure two Actions secrets in the disassembly repository.

- `CI_ROMS_REPO` holds the private repository name in `OWNER/REPOSITORY` format.
- `CI_ROMS_TOKEN` holds a fine-grained personal access token with read-only Contents access to that repository.

Forks must configure their own secrets. Pull requests from forks cannot use the upstream secrets, so run the push workflow in your fork to verify your changes. Without the secrets, the asset step fails before assembly.

Enjoy!

## Credits

- [Wiz](https://github.com/wizardwhosaysni) for his excellent work on disassembling the Shining Force II audio driver. This project would have taken a lot longer to complete without his work.

### Third-party build tools

- S.N. Systems Software Limited for `asm68k`, the bundled Motorola 68000 assembler.
- Alfred Arnold for [Macroassembler AS](http://john.ccac.rwth-aachen.de:8000/as/) and `p2bin`, used to assemble the Z80 sound driver and convert the assembled code to binary.
- [Clownacy](https://github.com/Clownacy) for [clownassembler](https://github.com/Clownacy/clownassembler), the open-source 68000 assembler used with `-c`.
- [flamewing](https://github.com/flamewing) for the [prebuilt AS tools](https://github.com/flamewing/asl-releases/releases) used by the Linux and Windows CI builds with `-c`.

## Disclaimer

AI code generation tools have been used to assist with this disassembly. I completed the core structure of the project and most of the analysis and reverse engineering work without AI assistance.

As the sole developer of this project, I have many other time commitments. Using AI tools helps me work more efficiently and allows for more frequent updates 😊

Please be aware that some documentation and source comments may contain errors due to AI hallucinations. I have corrected most of these, but some may remain.

## Related projects

- [Landstalker Editor](https://github.com/lordmir/landstalker_editor) is designed to work on this disassembly. It can detect, decompress, edit and recompress the various assets.
- [Landstalker Engine](https://github.com/lordmir/landstalker_engine) is a reimplementation of Landstalker's DDS520 engine for modern systems.
- [Cube Audio Driver](https://github.com/lordmir/cube_audio_driver) is a C++ reimplementation of the Cube/Iwadare audio driver, enabling playback of original music and sound effect binaries using emulated YM2612 and PSG sound chips.

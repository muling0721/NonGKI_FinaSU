# NonGKI_FinaSU_OnePlus9R

Automated Non-GKI kernel builds for the OnePlus 9R (`lemonades`), with **FinaSU** (built-in) and **SUSFS** integrated into the kernel.

Based on the build flow of [NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd), trimmed down to a single device.

中文说明: [README_CN.md](README_CN.md)

## Specs

| Item | Value |
| --- | --- |
| Device | OnePlus 9R (`lemonades`) |
| Kernel source | [muling0721/kernel_oneplus_sm8250_A17](https://github.com/muling0721/kernel_oneplus_sm8250_A17) (`enforcing-susfs` / `enforcing`) |
| Kernel version | 4.19.325 |
| ROM target | LineageOS 22.1 / Android 15 |
| Root | [FinaSU](https://github.com/LyraVoid/FinaSU) `v1.6.5` (built-in, `CONFIG_KSU=y`) |
| Hook | Tracepoint |
| SUSFS | v2.4.0 |
| Packaging | AnyKernel3 |
| Defconfig | `vendor/kona-perf_defconfig` |

## Usage

1. Fork this repository (or use it directly).
2. **Actions** → **Build OnePlus 9R (LineageOS 22.1 A15)** → **Run workflow**.
3. After a successful run, download `lemonades-lineageos22_a15-*-AnyKernel3.zip` and `FinaSU-manager.apk` from the run's artifacts. Select `release` only if you intend to publish a GitHub Release.

Builds run on GitHub Actions (`ubuntu-24.04`), including the weekly Friday 18:00 UTC build. Scheduled runs do not publish Releases.

## Notes

- FinaSU is compiled into the image (`CONFIG_KSU=y`). The manager signing certificate is aligned automatically through `KSU_EXPECTED_SIZE2 / KSU_EXPECTED_HASH2 / KSU_SECOND_SIGNATURE_RELEASE=1`.
- SUSFS applies the generic 4.19 patch plus [`Patches/OnePlus9R/susfs_fixed.patch`](Patches/OnePlus9R/susfs_fixed.patch).
- The AnyKernel3 installer checks for `lemonades`. A successful build is not proof that the kernel boots; boot compatibility has not been verified on hardware.
- When a build fails, rejects and error logs are uploaded as artifacts (`BUILD_DEBUGGER=true`).
- Flash at your own risk; back up your boot partition first.

## HyperOS 4 / Android 17 builds

A separate workflow targets [muling0721/kernel_oneplus_sm8250_A17](https://github.com/muling0721/kernel_oneplus_sm8250_A17) (OnePlus 9R / SM8250 / Linux 4.19.325) and leaves the A15 pipeline above untouched:

- Workflow: **Build OnePlus 9R (HyperOS 4 / Android 17) - FinaSU + SUSFS** (`.github/workflows/build-oneplus9r-hyperos4-a17.yml`)
- FinaSU `v2.3.0` (UAPI 7, ships its own 4.19 compat layer in `kernel/compat/legacy.mk`); the legacy `finasu_selinux_419.patch` / `oneplus9r_compat.py` steps are not used by this workflow
- Toolchain: Clang r416183b, `KERNELRELEASE=4.19.325-MuLing-perf+`
- Only required 4.19 fix kept: the `pud_sect()` / `pmd_sect()` block-mapping check in `kernel/hook/arm64/patch_memory.c` (`.github/scripts/finasu_a17_compat.py`)
- `headers_install` is run before `Image`, and the build passes `KSU_REQUIRE_PREINIT=1` so `preinit/runner.elf` is really produced
- Inputs: `kernel_branch` (`enforcing` = clean baseline, `enforcing-susfs` = SUSFS v2.4.0 kernel patch merged), `defconfig` (default `vendor/muling_a17_defconfig`), `susfs` (enables `CONFIG_KSU_SUSFS` and sub-options on the Tracepoint backend)
- Artifacts: `Image`, `System.map`, `kernel.config`, `preinit-runner.elf`, `dtb/`, `sha256sum.txt`, plus the matching `FinaSU-manager.apk`

## Credits

- [NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd) — build flow
- [NonGKI_Kernel_Patches](https://github.com/JackA1ltman/NonGKI_Kernel_Patches) — SUSFS fixed patches
- [FinaSU](https://github.com/LyraVoid/FinaSU) — root solution
- [SUSFS](https://gitlab.com/simonpunk/susfs4ksu) — @simonpunk
- [AnyKernel3](https://github.com/osm0sis/AnyKernel3) — @osm0sis

## License

[GPLv3](LICENSE)

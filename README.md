# NonGKI_FinaSU_OnePlus9R

Automated Non-GKI kernel builds for the OnePlus 9R (`lemonades`, SM8250), with **FinaSU** (built-in) and **SUSFS** integrated into the Linux 4.19.325 kernel for **HyperOS 4 / Android 17**.

Based on the build flow of [NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd), trimmed down to a single device.

中文说明: [README_CN.md](README_CN.md)

## Specs

| Item | Value |
| --- | --- |
| Device | OnePlus 9R (`lemonades`) |
| Kernel source | [muling0721/kernel_oneplus_sm8250_A17](https://github.com/muling0721/kernel_oneplus_sm8250_A17) (`enforcing` / `enforcing-susfs`) |
| Kernel version | 4.19.325-MuLing-perf+ (`#1 SMP PREEMPT ...`, `MuLing@OnePlus9R`) |
| ROM target | HyperOS 4 / Android 17 |
| Root | [FinaSU](https://github.com/LyraVoid/FinaSU) `v2.3.1` (built-in, `CONFIG_KSU=y`, preinit mode) |
| Hook | Tracepoint |
| SUSFS | v2.4.0 |
| Extra options | NoMount `v2.4.1`, BBR + FQ + IPSet + CIFS, ZRAM writeback |
| Defconfig | `vendor/muling_a17_defconfig` (default) / `vendor/le2100_stock_defconfig` |
| Packaging | boot.img repack / AnyKernel3 |

## Workflows

- **OnePlus 9R (HyperOS 4 / A17) 自定义内核构建** — `.github/workflows/build-oneplus9r-hyperos4-a17-custom.yml` (recommended)
  - Inputs: `ksu_mode` (FinaSU + SUSFS / FinaSU only / stock no-root), `defconfig`, `kernel_branch_override`, `finasu_ref` (`latest` = v2.3.1), `nomount_ref`, `use_nomount`, `use_net_enhance`, `use_zram_opt`, `use_rekernel`, `enable_ftrace_syscalls`, `use_ccache`, `artifact_upload_mode`, `publish_release`
  - Toolchain: Clang r416183b (LLVM=1 LLVM_IAS=1), `headers_install` before `Image`, `KSU_REQUIRE_PREINIT=1`
  - Compatibility script: `.github/scripts/finasu_a17_compat.py` (4.19 block-mapping check in `patch_memory.c`, tracepoint registration, SUSFS SID hook, setuid hook uid mapping, SUSFS reboot supercall via `task_work`; automatically skips upstream-fixed hunks on newer FinaSU)
  - Artifacts: `Image`, `kernel.config`, `preinit-runner.elf`, AnyKernel3 zip, and matching `FinaSU-manager.apk`
- **Build OnePlus 9R (HyperOS 4 / Android 17) - FinaSU + SUSFS** — `.github/workflows/build-oneplus9r-hyperos4-a17.yml`
  - Simpler build: inputs `kernel_branch`, `defconfig`, `susfs`; outputs `Image`, `System.map`, `kernel.config`, `preinit-runner.elf`, `dtb/`, `sha256sum.txt`, `FinaSU-manager.apk`

## Notes

- FinaSU is compiled into the image (`CONFIG_KSU=y`). The manager signing certificate is aligned automatically through `KSU_EXPECTED_SIZE2 / KSU_EXPECTED_HASH2 / KSU_SECOND_SIGNATURE_RELEASE=1`.
- SUSFS is merged in the `enforcing-susfs` kernel branch (v2.4.0).
- A successful build is not proof that the kernel boots; verify on hardware before relying on it.
- Flash at your own risk; back up your boot partition first.

## Credits

- [NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd) — build flow
- [NonGKI_Kernel_Patches](https://github.com/JackA1ltman/NonGKI_Kernel_Patches) — SUSFS fixed patches
- [FinaSU](https://github.com/LyraVoid/FinaSU) — root solution
- [SUSFS](https://gitlab.com/simonpunk/susfs4ksu) — @simonpunk
- [AnyKernel3](https://github.com/osm0sis/AnyKernel3) — @osm0sis

## License

[GPLv3](LICENSE)

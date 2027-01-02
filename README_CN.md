# NonGKI_FinaSU_OnePlus9R

一加 9R（`lemonades`，SM8250）Non-GKI 内核自动构建仓库，面向 **HyperOS 4 / Android 17**，内核内集成 **FinaSU**（内置）+ **SUSFS**（Linux 4.19.325）。

基于 [NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd) 的构建流程，只保留一加 9R 的构建配置。

## 信息

| 项目 | 值 |
| --- | --- |
| 机型 | OnePlus 9R（`lemonades`） |
| 内核源码 | [muling0721/kernel_oneplus_sm8250_A17](https://github.com/muling0721/kernel_oneplus_sm8250_A17)（`enforcing` / `enforcing-susfs`） |
| 内核版本 | 4.19.325-MuLing-perf+（`#1 SMP PREEMPT ...`，`MuLing@OnePlus9R`） |
| 目标系统 | HyperOS 4 / Android 17 |
| Root 方案 | [FinaSU](https://github.com/LyraVoid/FinaSU) `v2.3.1`（`CONFIG_KSU=y` 内置，preinit 模式） |
| Hook | Tracepoint |
| SUSFS | v2.4.0 |
| 可选增强 | NoMount `v2.4.1`、BBR + FQ + IPSet + CIFS、ZRAM writeback |
| Defconfig | `vendor/muling_a17_defconfig`（默认）/ `vendor/le2100_stock_defconfig` |
| 打包 | boot.img 重打 / AnyKernel3 |

## 工作流

- **OnePlus 9R (HyperOS 4 / A17) 自定义内核构建** — `.github/workflows/build-oneplus9r-hyperos4-a17-custom.yml`（推荐）
  - 输入项：`ksu_mode`（FinaSU + SUSFS / 仅 FinaSU / 纯净无 Root）、`defconfig`、`kernel_branch_override`、`finasu_ref`（`latest` = v2.3.1）、`nomount_ref`、`use_nomount`、`use_net_enhance`、`use_zram_opt`、`use_rekernel`、`enable_ftrace_syscalls`、`use_ccache`、`artifact_upload_mode`、`publish_release`
  - 工具链：Clang r416183b（`LLVM=1 LLVM_IAS=1`），先 `headers_install` 再编 `Image`，带 `KSU_REQUIRE_PREINIT=1`
  - 兼容脚本：`.github/scripts/finasu_a17_compat.py`（4.19 `patch_memory.c` 块映射判定、tracepoint 注册、SUSFS SID hook、setuid hook uid 映射、SUSFS reboot supercall 经 `task_work` 转发；新版本 FinaSU 已上游修复的补丁会自动跳过）
  - 产物：`Image`、`kernel.config`、`preinit-runner.elf`、AnyKernel3 zip 以及匹配签名的 `FinaSU-manager.apk`
- **Build OnePlus 9R (HyperOS 4 / Android 17) - FinaSU + SUSFS** — `.github/workflows/build-oneplus9r-hyperos4-a17.yml`
  - 简化版构建：输入 `kernel_branch`、`defconfig`、`susfs`；产物 `Image`、`System.map`、`kernel.config`、`preinit-runner.elf`、`dtb/`、`sha256sum.txt`、`FinaSU-manager.apk`

## 说明

- 内核以 Built-In（`CONFIG_KSU=y`）方式集成 FinaSU，管理器签名通过 `KSU_EXPECTED_SIZE2 / KSU_EXPECTED_HASH2 / KSU_SECOND_SIGNATURE_RELEASE=1` 自动对齐。
- SUSFS v2.4.0 已合入内核 `enforcing-susfs` 分支。
- 构建成功不代表能开机，刷机前请自行备份 boot 分区。

## 致谢

- [NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd) - 构建流程
- [NonGKI_Kernel_Patches](https://github.com/JackA1ltman/NonGKI_Kernel_Patches) - SUSFS 修正补丁
- [FinaSU](https://github.com/LyraVoid/FinaSU) - 内置 Root 方案
- [SUSFS](https://gitlab.com/simonpunk/susfs4ksu) - @simonpunk
- [AnyKernel3](https://github.com/osm0sis/AnyKernel3) - @osm0sis

## 许可

[GPLv3](LICENSE)

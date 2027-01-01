# NonGKI_FinaSU_OnePlus9R

一加 9R（`lemonades`）Non-GKI 内核自动构建仓库。

基于 [NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd) 的构建流程，
只保留一加 9R 的构建配置，内核内集成 **FinaSU**（内置）+ **SUSFS**。

## 信息

| 项目 | 值 |
| --- | --- |
| 机型 | OnePlus 9R（`lemonades`） |
| 内核源码 | [wcedla/android_kernel_oneplus_sm8250_los](https://github.com/wcedla/android_kernel_oneplus_sm8250_los)（`lineage-22.1`） |
| 内核版本 | 4.19.325 |
| 目标系统 | LineageOS 22.1 / Android 15 |
| Root 方案 | [FinaSU](https://github.com/LyraVoid/FinaSU) `v1.6.5`（`CONFIG_KSU=y` 内置） |
| Hook | Tracepoint |
| SUSFS | v2.4.0 |
| 打包 | AnyKernel3 |
| Defconfig | `vendor/kona-perf_defconfig` |

## 使用

1. Fork 或直接使用本仓库。
2. 打开 **Actions** → **Build OnePlus 9R (LineageOS 22.1 A15)** → **Run workflow**。
3. 构建成功后，在该次运行的 Artifacts 中下载 `lemonades-lineageos22_a15-*-AnyKernel3.zip` 和 `FinaSU-manager.apk`。仅在需要公开发布时勾选 `release`。

所有构建都在 GitHub Actions（`ubuntu-24.04`）上运行。每周五 18:00 (UTC) 定时构建，不自动发布 Release。

## 说明

- 内核以 **Built-In（`CONFIG_KSU=y`）** 方式集成 FinaSU；管理器签名通过
  `KSU_EXPECTED_SIZE2 / KSU_EXPECTED_HASH2 / KSU_SECOND_SIGNATURE_RELEASE=1`
  与 Release APK 的签名证书对齐（由 `finasu-manager` action 自动完成）。
- SUSFS 使用 4.19 通用补丁及本仓库的 [`Patches/OnePlus9R/susfs_fixed.patch`](Patches/OnePlus9R/susfs_fixed.patch)。
- AnyKernel3 安装脚本会检查设备代号 `lemonades`。构建成功不代表能开机，目前还没有实机启动验证。
- 构建失败时会把 `.rej` 与错误日志打进 Artifact（`BUILD_DEBUGGER=true`）。
- 刷机有风险，请先备份 boot 分区。


## HyperOS 4 / Android 17（A17）构建

分支 `main` 另带一个面向 [muling0721/kernel_oneplus_sm8250_A17](https://github.com/muling0721/kernel_oneplus_sm8250_A17)（一加 9R / SM8250 / Linux 4.19.325）的独立工作流，不影响上面的 A15 流水线：

- 工作流：**Build OnePlus 9R (HyperOS 4 / Android 17) - FinaSU + SUSFS**（`.github/workflows/build-oneplus9r-hyperos4-a17.yml`）
- FinaSU 升级到 `v2.3.0`（UAPI 7，自带 4.19 兼容层 `kernel/compat/legacy.mk`），旧 `finasu_selinux_419.patch` 与 `oneplus9r_compat.py` 不再参与该工作流
- 工具链：Clang r416183b，`KERNELRELEASE=4.19.325-MuLing-perf+`
- 仅保留必须的 4.19 修复：`kernel/hook/arm64/patch_memory.c` 的 `pud_sect()/pmd_sect()` 块映射判定（见 `.github/scripts/finasu_a17_compat.py`）
- 手动分两步：`headers_install` 导出 UAPI 头之后再编 `Image`，并带 `KSU_REQUIRE_PREINIT=1` 确保 `preinit/runner.elf` 真正生成
- 输入项：`kernel_branch`（`enforcing` 为纯净基线；`enforcing-susfs` 已合入 SUSFS v2.4.0 内核补丁）+ `defconfig`（默认 `vendor/wcedla_a17_defconfig`）+ `susfs`（开启 `CONFIG_KSU_SUSFS` 及子项，Tracepoint 后端）
- 产物：`Image`、`System.map`、`kernel.config`、`preinit-runner.elf`、`dtb/`、`sha256sum.txt`，另有匹配签名的 `FinaSU-manager.apk`

## 目录

```
.github/workflows/
├── build-oneplus9r-lineageos22-a15.yml   # 唯一构建入口
├── build-env/                            # 编译环境
├── build-ready/                          # 拉取内核、工具链、FinaSU
├── finasu-manager/                       # 下载 FinaSU 管理器并对齐签名
├── patch-susfs/                          # SUSFS 补丁
├── build-process/                        # 编译
├── pack-process/                         # AnyKernel3 打包
└── upload-files/                         # 上传产物
Bin/                                      # 构建脚本
Patches/                                  # SUSFS 等内核补丁
```

## 致谢

- [NonGKI_Kernel_Build_2nd](https://github.com/JackA1ltman/NonGKI_Kernel_Build_2nd) - 构建流程
- [NonGKI_Kernel_Patches](https://github.com/JackA1ltman/NonGKI_Kernel_Patches) - SUSFS 修正补丁
- [FinaSU](https://github.com/LyraVoid/FinaSU) - 内置 Root 方案
- [SUSFS](https://gitlab.com/simonpunk/susfs4ksu) - @simonpunk
- [AnyKernel3](https://github.com/osm0sis/AnyKernel3) - @osm0sis
- [wcedla/android_kernel_oneplus_sm8250_los](https://github.com/wcedla/android_kernel_oneplus_sm8250_los) - 内核源码

## 许可

[GPLv3](LICENSE)

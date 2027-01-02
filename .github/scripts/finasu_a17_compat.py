#!/usr/bin/env python3
"""OnePlus 9R (SM8250 / Linux 4.19.325) compatibility fixes for FinaSU v2.3.0 / v2.3.1.

Applies idempotent fixes on top of FinaSU v2.3.0 / v2.3.1:
1. kernel/hook/arm64/patch_memory.c:
   Add 4.19 ARM64 pud_sect()/pmd_sect() block-mapping checks before
   pud_bad()/pmd_bad() reject 2MB/1GB section descriptors covering .rodata.
2. kernel/hook/syscall_hook_manager.c:
   Keep __NR_setresuid registered in Tracepoint mode even when
   CONFIG_KSU_SUSFS=y (only skip when CONFIG_KSU_HOOK_SUSFS_INLINE=y),
   because non-inline SUSFS kernels do not call ksu_handle_setresuid() from
   kernel/sys.c.
3. kernel/selinux/rules.c:
   Call susfs_set_batch_sid() in the KSU_LEGACY_SELINUX (4.19) branch of
   apply_kernelsu_rules() so susfs_zygote_sid is populated at boot.
4. kernel/hook/setuid_hook.c:
   - Fix old_uid/new_uid mapping for Tracepoint + SUSFS (Tracepoint invokes
     ksu_handle_setresuid(old_uid, new_uid, new_uid) AFTER setresuid(),
     whereas Inline invokes it BEFORE with new ruid in arg1).
   - Call ksu_mark_task(current, true) for root-allowed UIDs in
     ksu_handle_susfs_setresuid() when not using SUSFS Inline.
5. kernel/supercall/supercall.c:
   Forward SUSFS_MAGIC (0xFAFAFAFA) reboot supercalls from the Tracepoint
   reboot kprobe to ksu_handle_sys_reboot() via task_work (process context),
   so FinaSU Manager and ksud can talk to the built-in SUSFS driver without
   requiring an inline hook in kernel/reboot.c.

Usage:
    python3 finasu_a17_compat.py --finasu /path/to/FinaSU
"""

from pathlib import Path
import argparse
import sys


def patch(path: Path, replacements):
    data = path.read_text(encoding="utf-8")
    original = data
    for old, new in replacements:
        if new in data:
            continue
        if old not in data:
            raise SystemExit(f"[compat] anchor not found in {path}: {old[:70]!r}")
        data = data.replace(old, new, 1)
    if data != original:
        path.write_text(data, encoding="utf-8")
        print(f"[compat] patched {path}")
    else:
        print(f"[compat] {path} already patched")


def patch_memory(finasu: Path):
    path = finasu / "kernel" / "hook" / "arm64" / "patch_memory.c"

    replacements = [
        (
            '#include "asm-generic/fixmap.h"\n',
            '#include "asm-generic/fixmap.h"\n'
            '#include <linux/version.h>\n',
        ),
        (
            "    pud = pud_offset(p4d, addr);\n"
            "    if (pud_none(*pud) || pud_bad(*pud))\n"
            "        goto fail;\n"
            "#if defined(pud_leaf)\n"
            "    if (pud_leaf(*pud)) {\n"
            "        return __pud_to_phys(*pud) + ((addr & ~PUD_MASK));\n"
            "    }\n"
            "#endif\n",
            "    pud = pud_offset(p4d, addr);\n"
            "#if LINUX_VERSION_CODE < KERNEL_VERSION(4, 20, 0)\n"
            "    if (pud_sect(*pud))\n"
            "        return __pud_to_phys(*pud) + (addr & ~PUD_MASK);\n"
            "#elif defined(pud_leaf)\n"
            "    if (pud_leaf(*pud)) {\n"
            "        return __pud_to_phys(*pud) + ((addr & ~PUD_MASK));\n"
            "    }\n"
            "#endif\n"
            "    if (pud_none(*pud) || pud_bad(*pud))\n"
            "        goto fail;\n",
        ),
        (
            "    pmd = pmd_offset(pud, addr);\n"
            "#if defined(pmd_leaf)\n"
            "    if (pmd_leaf(*pmd)) {\n"
            "        return __pmd_to_phys(*pmd) + ((addr & ~PMD_MASK));\n"
            "    }\n"
            "#endif\n"
            "\n"
            "    if (pmd_none(*pmd) || pmd_bad(*pmd))\n"
            "        goto fail;\n",
            "    pmd = pmd_offset(pud, addr);\n"
            "#if LINUX_VERSION_CODE < KERNEL_VERSION(4, 20, 0)\n"
            "    if (pmd_sect(*pmd))\n"
            "        return __pmd_to_phys(*pmd) + (addr & ~PMD_MASK);\n"
            "#elif defined(pmd_leaf)\n"
            "    if (pmd_leaf(*pmd)) {\n"
            "        return __pmd_to_phys(*pmd) + ((addr & ~PMD_MASK));\n"
            "    }\n"
            "#endif\n"
            "\n"
            "    if (pmd_none(*pmd) || pmd_bad(*pmd))\n"
            "        goto fail;\n",
        ),
    ]
    patch(path, replacements)

    final = path.read_text(encoding="utf-8")
    for needle in ("pud_sect(*pud)", "pmd_sect(*pmd)"):
        if needle not in final:
            raise SystemExit(f"[compat] {needle} missing after patching {path}")


def patch_syscall_hook_manager(finasu: Path):
    path = finasu / "kernel" / "hook" / "syscall_hook_manager.c"

    replacements = [
        (
            "#ifndef CONFIG_KSU_SUSFS\n"
            "    err = ksu_register_syscall_hook(__NR_setresuid, ksu_hook_setresuid);\n"
            "    if (err)\n"
            "        ret = err;\n"
            "#endif\n",
            "#ifndef CONFIG_KSU_HOOK_SUSFS_INLINE\n"
            "    err = ksu_register_syscall_hook(__NR_setresuid, ksu_hook_setresuid);\n"
            "    if (err)\n"
            "        ret = err;\n"
            "#endif\n",
        ),
        (
            "#ifndef CONFIG_KSU_SUSFS\n"
            "    ksu_unregister_syscall_hook(__NR_setresuid);\n"
            "#endif\n",
            "#ifndef CONFIG_KSU_HOOK_SUSFS_INLINE\n"
            "    ksu_unregister_syscall_hook(__NR_setresuid);\n"
            "#endif\n",
        ),
    ]
    patch(path, replacements)


def patch_selinux_rules(finasu: Path):
    path = finasu / "kernel" / "selinux" / "rules.c"
    data = path.read_text(encoding="utf-8")
    if "refresh_policy_caches(" in data and "susfs_set_batch_sid();" in data:
        print(f"[compat] {path} already refreshes SUSFS SIDs upstream (v2.3.1+), skipping")
        return

    replacements = [
        (
            "#ifdef KSU_LEGACY_SELINUX\n"
            "    if (!ret)\n"
            "        reset_avc_cache(ksu_legacy_policy_install(&transaction));\n"
            "    ksu_legacy_policy_end(&transaction);\n"
            "#else\n",
            "#ifdef KSU_LEGACY_SELINUX\n"
            "    if (!ret)\n"
            "        reset_avc_cache(ksu_legacy_policy_install(&transaction));\n"
            "    ksu_legacy_policy_end(&transaction);\n"
            "#ifdef CONFIG_KSU_SUSFS\n"
            "    if (!ret)\n"
            "        susfs_set_batch_sid();\n"
            "#endif\n"
            "#else\n",
        ),
    ]
    patch(path, replacements)


def patch_setuid_hook(finasu: Path):
    path = finasu / "kernel" / "hook" / "setuid_hook.c"

    replacements = [
        (
            "    if (ksu_is_allow_uid_for_current(new_uid)) {\n"
            "        if (current->seccomp.mode == SECCOMP_MODE_FILTER && current->seccomp.filter) {\n"
            "            spin_lock_irq(&current->sighand->siglock);\n"
            "            ksu_seccomp_allow_cache(current->seccomp.filter, __NR_reboot);\n"
            "            spin_unlock_irq(&current->sighand->siglock);\n"
            "        }\n"
            "        return;\n"
            "    }\n",
            "    if (ksu_is_allow_uid_for_current(new_uid)) {\n"
            "        if (current->seccomp.mode == SECCOMP_MODE_FILTER && current->seccomp.filter) {\n"
            "            spin_lock_irq(&current->sighand->siglock);\n"
            "            ksu_seccomp_allow_cache(current->seccomp.filter, __NR_reboot);\n"
            "            spin_unlock_irq(&current->sighand->siglock);\n"
            "        }\n"
            "#ifndef CONFIG_KSU_HOOK_SUSFS_INLINE\n"
            "        ksu_mark_task(current, true);\n"
            "#endif\n"
            "        return;\n"
            "    }\n",
        ),
        (
            "#ifdef CONFIG_KSU_SUSFS\n"
            "    uid_t old_uid = current_uid().val;\n"
            "\n"
            "    if (susfs_is_current_zygote_domain())\n"
            "        ksu_handle_susfs_setresuid(old_uid, ruid, false);\n"
            "    else if (susfs_is_current_zygote_next_domain())\n"
            "        ksu_handle_susfs_setresuid(old_uid, ruid, true);\n"
            "    else\n"
            "        return 0;\n"
            "\n"
            "    ksu_uts_view_on_setresuid(old_uid, ruid);\n"
            "    return 0;\n",
            "#ifdef CONFIG_KSU_SUSFS\n"
            "#ifdef CONFIG_KSU_HOOK_SUSFS_INLINE\n"
            "    uid_t old_uid = current_uid().val;\n"
            "    uid_t new_uid = ruid;\n"
            "#else\n"
            "    uid_t old_uid = ruid;\n"
            "    uid_t new_uid = euid;\n"
            "#endif\n"
            "\n"
            "    if (susfs_is_current_zygote_domain())\n"
            "        ksu_handle_susfs_setresuid(old_uid, new_uid, false);\n"
            "    else if (susfs_is_current_zygote_next_domain())\n"
            "        ksu_handle_susfs_setresuid(old_uid, new_uid, true);\n"
            "    else\n"
            "        return 0;\n"
            "\n"
            "    ksu_uts_view_on_setresuid(old_uid, new_uid);\n"
            "    return 0;\n",
        ),
    ]
    patch(path, replacements)

    final = path.read_text(encoding="utf-8")
    for needle in ("uid_t new_uid = euid;", "#ifndef CONFIG_KSU_HOOK_SUSFS_INLINE"):
        if needle not in final:
            raise SystemExit(f"[compat] {needle} missing after patching {path}")


def patch_supercall(finasu: Path):
    path = finasu / "kernel" / "supercall" / "supercall.c"

    replacements = [
        (
            '#include "klog.h" // IWYU pragma: keep\n',
            '#include "klog.h" // IWYU pragma: keep\n'
            '#ifdef CONFIG_KSU_SUSFS\n'
            '#include <linux/cred.h>\n'
            '#include <linux/susfs_def.h>\n'
            'extern int ksu_handle_sys_reboot(int magic1, int magic2, unsigned int cmd, void __user **arg);\n'
            '#endif\n',
        ),
        (
            "struct ksu_install_fd_tw {\n"
            "    struct callback_head cb;\n"
            "    int __user *outp;\n"
            "};\n",
            "struct ksu_install_fd_tw {\n"
            "    struct callback_head cb;\n"
            "    int __user *outp;\n"
            "};\n"
            "\n"
            "#if defined(CONFIG_KSU_SUSFS) && !defined(CONFIG_KSU_HOOK_SUSFS_INLINE)\n"
            "struct ksu_susfs_tw {\n"
            "    struct callback_head cb;\n"
            "    int magic1;\n"
            "    int magic2;\n"
            "    unsigned int cmd;\n"
            "    void __user *arg;\n"
            "};\n"
            "\n"
            "static void ksu_susfs_tw_func(struct callback_head *cb)\n"
            "{\n"
            "    struct ksu_susfs_tw *tw = container_of(cb, struct ksu_susfs_tw, cb);\n"
            "    ksu_handle_sys_reboot(tw->magic1, tw->magic2, tw->cmd, &tw->arg);\n"
            "    kfree(tw);\n"
            "}\n"
            "#endif\n",
        ),
        (
            "        if (task_work_add(current, &tw->cb, TWA_RESUME)) {\n"
            "            kfree(tw);\n"
            "            pr_warn(\"install fd add task_work failed\\n\");\n"
            "        }\n"
            "    }\n"
            "\n"
            "    return 0;\n",
            "        if (task_work_add(current, &tw->cb, TWA_RESUME)) {\n"
            "            kfree(tw);\n"
            "            pr_warn(\"install fd add task_work failed\\n\");\n"
            "        }\n"
            "    }\n"
            "#ifdef CONFIG_KSU_SUSFS\n"
            "    else if (magic1 == KSU_INSTALL_MAGIC1 && magic2 == SUSFS_MAGIC && current_uid().val == 0) {\n"
            "        struct ksu_susfs_tw *tw;\n"
            "\n"
            "        tw = kzalloc(sizeof(*tw), GFP_ATOMIC);\n"
            "        if (!tw)\n"
            "            return 0;\n"
            "\n"
            "        tw->magic1 = magic1;\n"
            "        tw->magic2 = magic2;\n"
            "        tw->cmd = (unsigned int)PT_REGS_PARM3(real_regs);\n"
            "        tw->arg = (void __user *)PT_REGS_SYSCALL_PARM4(real_regs);\n"
            "        tw->cb.func = ksu_susfs_tw_func;\n"
            "\n"
            "        if (task_work_add(current, &tw->cb, TWA_RESUME)) {\n"
            "            kfree(tw);\n"
            "            pr_warn(\"susfs supercall add task_work failed\\n\");\n"
            "        }\n"
            "    }\n"
            "#endif\n"
            "\n"
            "    return 0;\n",
        ),
    ]
    patch(path, replacements)

    final = path.read_text(encoding="utf-8")
    if "ksu_susfs_tw_func" not in final:
        raise SystemExit(f"[compat] ksu_susfs_tw_func missing after patching {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--finasu", type=Path, required=True, help="FinaSU checkout")
    args = parser.parse_args()
    if not (args.finasu / "kernel" / "hook" / "arm64" / "patch_memory.c").exists():
        print(f"[compat] not a FinaSU checkout: {args.finasu}", file=sys.stderr)
        return 1
    patch_memory(args.finasu)
    patch_syscall_hook_manager(args.finasu)
    patch_selinux_rules(args.finasu)
    patch_setuid_hook(args.finasu)
    patch_supercall(args.finasu)
    return 0


if __name__ == "__main__":
    sys.exit(main())
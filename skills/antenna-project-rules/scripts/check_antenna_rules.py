#!/usr/bin/env python3
"""Read-only audit of HFSS projects, result directory pairs, and locks in 01_src."""

import argparse
import os
import re
import stat
import sys
from collections import Counter
from pathlib import Path

SLUG = r"[A-Za-z0-9]+(?:[_-][A-Za-z0-9]+)*"
SLOT_NAME = re.compile(
    rf"(?P<prefix>{SLUG}_{SLUG})_"
    r"(?P<slot>01_Initial|02_Working|03_Final)\.aedt"
)
AD_HOC_SUFFIX = re.compile(
    r"(?:[_-](?:opt\d*|test\d*|backup\d*|copy\d*|v\d+)|\(\d+\))$",
    re.IGNORECASE,
)


def scan_source(source):
    projects = []
    locks = []

    def raise_scan_error(error):
        raise error

    for folder, directories, files in os.walk(source, onerror=raise_scan_error):
        directory = Path(folder)
        # Avoid following nested symlinks or Windows junctions into other trees.
        for name in sorted(directories):
            metadata = (directory / name).lstat()
            if stat.S_ISLNK(metadata.st_mode) or (
                getattr(metadata, "st_reparse_tag", 0)
                == stat.IO_REPARSE_TAG_MOUNT_POINT
            ):
                directories.remove(name)
        directories.sort()
        for name in sorted(files):
            path = directory / name
            lower_name = name.lower()
            if lower_name.endswith(".aedt"):
                projects.append(path)
            elif lower_name.endswith(".aedt.lock"):
                locks.append(path)
    return projects, locks


def audit(source, entrypoint, legacy, legacy_files):
    projects, locks = scan_source(source)
    counts = Counter()
    slots = {}
    legacy_count = 0
    pairs = 0

    def report(level, code, detail):
        counts[level] += 1
        print(f"[{level}] {code} {detail}")

    print(f"审计 01_src: {source.resolve()}")
    print(f"HFSS 执行入口: {entrypoint}")
    if not str(entrypoint).isascii():
        report("ERROR", "PATH", "执行目录含非 ASCII 字符。请提供已核对的 ASCII 目录联接。")
    elif not entrypoint.is_dir() or not entrypoint.samefile(source):
        report("ERROR", "PATH", "执行目录不存在或未指向被审计的 01_src。")

    if not projects:
        report("WARN", "EMPTY", "01_src 内无 .aedt 工程。")

    for project in projects:
        relative = project.relative_to(source)
        if project.parent != source:
            report("ERROR", "LAYOUT", f"工程必须直接放在 01_src: {relative}")
        if not str(relative).isascii():
            report("ERROR", "PATH_FILE", f"工程相对路径含非 ASCII 字符: {relative}")
        if project.with_suffix(".aedtresults").is_dir():
            pairs += 1
        else:
            report("ERROR", "RESULTS", f"缺少同名 .aedtresults 目录: {relative}")

        match = SLOT_NAME.fullmatch(project.name)
        prefix = match["prefix"] if match else project.stem
        ad_hoc = AD_HOC_SUFFIX.search(prefix)
        if not match or ad_hoc:
            if legacy or project.name.casefold() in legacy_files:
                legacy_count += 1
                report("WARN", "LEGACY", f"存量命名，保留原名: {relative}")
            else:
                code = "AD_HOC" if ad_hoc else "SLOT_NAME"
                report("ERROR", code, f"文件名不符合三槽位规则: {relative}")
            continue

        key = (prefix.casefold(), match["slot"])
        if key in slots:
            report("ERROR", "DUPLICATE_SLOT", f"同一结构槽位重复: {slots[key]} / {relative}")
        else:
            slots[key] = relative

    for lock in locks:
        report("ERROR", "LOCK", f"发现 .aedt.lock: {lock.relative_to(source)}")

    structures = {prefix for prefix, _ in slots}
    print(
        f"工程 {len(projects)} | 结果目录配对 {pairs}/{len(projects)} | "
        f"HFSS 锁文件 {len(locks)} | 三槽位结构 {len(structures)} | "
        f"存量命名 {legacy_count}"
    )
    print(f"ERROR {counts['ERROR']} | WARN {counts['WARN']}")
    return 1 if counts["ERROR"] else 0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")

    parser = argparse.ArgumentParser(description="只读检查 01_src 的 HFSS 项目规则。")
    parser.add_argument("project", help="项目根目录")
    parser.add_argument("--hfss-entrypoint", help="指向同一 01_src 的 ASCII 执行目录")
    legacy = parser.add_mutually_exclusive_group()
    legacy.add_argument("--legacy", action="store_true", help="将存量非标准命名报告为告警")
    legacy.add_argument("--legacy-file", action="append", default=[], metavar="NAME",
                        help="单独豁免已确认的存量文件名，可重复指定")
    args = parser.parse_args()

    try:
        source = Path(args.project).expanduser().absolute() / "01_src"
        if not source.is_dir():
            print(f"[ERROR] INPUT 缺少 01_src 目录: {source}")
            return 2
        entrypoint = source
        if args.hfss_entrypoint:
            entrypoint = Path(args.hfss_entrypoint).expanduser().absolute()
        legacy_files = {name.casefold() for name in args.legacy_file}
        return audit(source, entrypoint, args.legacy, legacy_files)
    except (OSError, RuntimeError, ValueError) as error:
        print(f"[ERROR] IO 无法完成只读检查: {error}")
        return 2


if __name__ == "__main__":
    sys.exit(main())

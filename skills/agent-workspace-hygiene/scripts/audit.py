#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工作区卫生审计。

只报告，不删除任何文件。用于任务收尾时自查项目目录是否符合
agent-workspace-hygiene 规范。

用法:
    python audit.py "D:\\work\\20_AI与Agent\\某项目"
    python audit.py "D:\\work\\20_AI与Agent\\某项目" --init
"""

import argparse
import hashlib
import os
import re
import stat
import sys
from pathlib import Path

SKELETON = ["01_src", "02_results", "03_input", "04_docs", "_tmp"]
ALLOWED_ROOT = {
    "MANIFEST.md", "README.md", "CHANGELOG.md", "LICENSE",
    ".gitignore", ".gitattributes", ".git",
}
SKIP_DIRS = {
    ".git", ".venv", "venv", "node_modules", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".idea", ".vscode",
}
CACHE_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".pytest_cache", ".mypy_cache"}
JUNK_NAMES = {"thumbs.db", ".ds_store", "desktop.ini", "ehthumbs.db"}
JUNK_RE = [
    (re.compile(r"^~\$"), "Office 临时锁文件"),
    (re.compile(r"\.(tmp|bak|pyc|crdownload|part)$", re.I), "临时/半成品扩展名"),
]
BAD_NAME_RE = [
    (re.compile(r"_v\d+$", re.I), "_vN 版本后缀"),
    (re.compile(r"[_\-\s]final$", re.I), "final 版本后缀"),
    (re.compile(r"[_\-\s]?(?:最终版|最终稿)$"), "最终版后缀"),
    (re.compile(r"(?:[_\-\s]copy|副本)$", re.I), "副本后缀"),
    (re.compile(r"\(\d+\)$"), "(1) 括号副本"),
    (re.compile(r"^新建"), "新建xx"),
    (re.compile(r"未命名|无标题"), "未命名"),
]

BIG_DUP_MIN = 10 * 1024 * 1024
HUGE_FILE = 200 * 1024 * 1024
BIG_LOG = 20 * 1024 * 1024

findings = []  # (level, code, message)


def add(level, code, message):
    findings.append((level, code, message))


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.1f}{unit}" if unit != "B" else f"{int(n)}B"
        n /= 1024.0


def rel(path, root):
    try:
        return str(path.relative_to(root))
    except ValueError:
        return str(path)


def is_redirect(path):
    try:
        metadata = path.lstat()
    except OSError:
        return False
    return stat.S_ISLNK(metadata.st_mode) or getattr(metadata, "st_reparse_tag", 0) in {
        stat.IO_REPARSE_TAG_MOUNT_POINT,
        stat.IO_REPARSE_TAG_SYMLINK,
    }


def walk_tree(root, *, skip_dirs=()):
    if is_redirect(root):
        return
    for dirpath, dirnames, filenames in os.walk(root):
        directory = Path(dirpath)
        dirnames[:] = [
            name for name in dirnames
            if name.lower() not in skip_dirs and not is_redirect(directory / name)
        ]
        yield directory, dirnames, filenames


def walk_files(root, *, skip_dirs=SKIP_DIRS):
    for directory, _, filenames in walk_tree(root, skip_dirs=skip_dirs):
        for name in filenames:
            path = directory / name
            if not is_redirect(path):
                yield path


def check_structure(root):
    for d in SKELETON:
        if not (root / d).is_dir():
            add("ERROR", "S001", f"缺少骨架目录: {d}\\")
    if not (root / "MANIFEST.md").is_file():
        add("ERROR", "S002", "缺少 MANIFEST.md（项目索引）")


def check_root_entries(root):
    for entry in sorted(root.iterdir()):
        name = entry.name
        if name in SKELETON or name in ALLOWED_ROOT:
            continue
        kind = "目录" if entry.is_dir() else "文件"
        add("WARN", "R001", f"项目根出现骨架外的{kind}: {name}")


SIM_EXTS = {".aedt", ".cst", ".prj", ".hsp", ".adsn"}
RESULT_EXTS = {".png", ".jpg", ".jpeg", ".svg", ".pdf", ".csv", ".xlsx", ".docx", ".pptx"}


def check_results(root):
    results = root / "02_results"
    if not results.is_dir():
        return
    for directory, dirnames, filenames in walk_tree(results):
        for d in list(dirnames):
            if d.lower() in CACHE_DIRS:
                add("ERROR", "O001", f"结果目录里混入缓存或版本控制目录: {rel(directory / d, root)}")
                dirnames.remove(d)
            elif len((directory / d).relative_to(results).parts) > 1:
                add("ERROR", "O003", f"结果分组超过一层: {rel(directory / d, root)}")
                dirnames.remove(d)
        for name in filenames:
            if name.lower() == ".git":
                add("ERROR", "O001", f"结果目录里混入版本控制文件: {rel(directory / name, root)}")
            elif name.lower().endswith(".pyc"):
                add("WARN", "O002", f"结果目录里有字节码: {rel(directory / name, root)}")


def check_sim_projects(root):
    for f in walk_files(root):
        if f.suffix.lower() in SIM_EXTS:
            parts = f.relative_to(root).parts
            if parts and parts[0] != "01_src":
                add("WARN", "M001", f"仿真工程不在 01_src 下: {rel(f, root)}")
            elif len(parts) > 2:
                add("INFO", "M002", f"仿真工程埋得较深，建议直接放 01_src: {rel(f, root)}")


def check_results_in_tmp(root):
    tmp = root / "_tmp"
    if not tmp.is_dir():
        return
    for f in walk_files(tmp):
        if f.suffix.lower() in RESULT_EXTS:
            add("WARN", "T003", f"_tmp 里有疑似结果文件，应移到 02_results: {rel(f, root)}")


def check_tmp(root):
    tmp = root / "_tmp"
    if not tmp.is_dir():
        return
    files = list(walk_files(tmp, skip_dirs=()))
    if files:
        total = sum(f.stat().st_size for f in files if f.exists())
        add("WARN", "T001", f"_tmp 未清空: {len(files)} 个文件, {human(total)}")
    else:
        subdirs = [p for p, _, _ in walk_tree(tmp) if p != tmp]
        if subdirs:
            add("INFO", "T002", f"_tmp 有 {len(subdirs)} 个空目录待清")


def check_junk(root):
    hits = 0
    for f in walk_files(root):
        low = f.name.lower()
        if low in JUNK_NAMES:
            add("WARN", "J001", f"系统垃圾文件: {rel(f, root)}")
            hits += 1
            continue
        for rx, label in JUNK_RE:
            if rx.search(f.name):
                add("WARN", "J002", f"{label}: {rel(f, root)}")
                hits += 1
                break
        else:
            if low.endswith(".log"):
                try:
                    if f.stat().st_size >= BIG_LOG:
                        add("WARN", "J003", f"超大日志({human(f.stat().st_size)}): {rel(f, root)}")
                except OSError:
                    pass
        if hits >= 30:
            add("INFO", "J099", "垃圾文件过多，已截断显示")
            break


def check_names(root):
    hits = 0
    targets = ["01_src", "02_results", "04_docs"]
    for sub in targets:
        base = root / sub
        if not base.is_dir():
            continue
        for f in walk_files(base):
            stem = f.stem
            for rx, label in BAD_NAME_RE:
                if rx.search(stem):
                    add("WARN", "N001", f"{label}: {rel(f, root)}")
                    hits += 1
                    break
            if sub == "01_src" and " " in f.name:
                add("WARN", "N002", f"源码文件名含空格: {rel(f, root)}")
                hits += 1
            if hits >= 30:
                add("INFO", "N099", "命名问题过多，已截断显示")
                return


def check_empty_dirs(root):
    for p, _, _ in walk_tree(root, skip_dirs=SKIP_DIRS):
        if p == root or p.name in SKELETON:
            continue
        try:
            if not any(p.iterdir()):
                add("INFO", "E001", f"空目录: {rel(p, root)}")
        except OSError:
            pass


def sha1(path, chunk=1024 * 1024):
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def check_duplicates(root):
    buckets = {}
    for f in walk_files(root):
        try:
            size = f.stat().st_size
        except OSError:
            continue
        if size >= BIG_DUP_MIN:
            buckets.setdefault(size, []).append(f)
    for size, files in buckets.items():
        if len(files) < 2:
            continue
        seen = {}
        for f in files:
            try:
                digest = sha1(f)
            except OSError:
                continue
            if digest in seen:
                add("WARN", "D001", f"重复大文件({human(size)}): {rel(f, root)} == {rel(seen[digest], root)}")
            else:
                seen[digest] = f


def check_huge(root):
    for f in walk_files(root):
        try:
            size = f.stat().st_size
        except OSError:
            continue
        if size >= HUGE_FILE:
            add("INFO", "H001", f"超大文件({human(size)}): {rel(f, root)}")


def check_c_temp(root):
    seen = set()
    for key in ("TEMP", "TMP"):
        value = os.environ.get(key)
        if not value:
            continue
        try:
            base = Path(value).resolve()
            if base.drive.lower() != "c:" or base in seen:
                continue
            seen.add(base)
            candidate = base / root.name
            if candidate.exists():
                add("INFO", "C001", f"C 盘临时目录有同名项，请核实是否为项目残留: {candidate}")
        except OSError:
            pass


def do_init(root):
    created = []
    for d in SKELETON:
        p = root / d
        if not p.is_dir():
            p.mkdir(parents=True, exist_ok=True)
            created.append(str(p))
    manifest = root / "MANIFEST.md"
    if not manifest.is_file():
        manifest.write_text(
            f"# {root.name}\n\n"
            "- 用途：一句话说明\n"
            "- 状态：进行中\n"
            "- 主结果：02_results\\<主文件>\n"
            f"- 最后更新：{__import__('datetime').date.today().isoformat()}\n\n"
            "## 结果与交付物\n"
            "| 文件 | 说明 | 日期 | 可否删除 |\n|---|---|---|---|\n\n"
            "## 待办 / 已知问题\n- \n",
            encoding="utf-8",
        )
        created.append(str(manifest))
    if created:
        print("已创建:")
        for c in created:
            print(f"  + {c}")
    else:
        print("骨架已完整，无需创建。")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    ap = argparse.ArgumentParser(description="工作区卫生审计（只报告，不删除）")
    ap.add_argument("path", help="项目目录")
    ap.add_argument("--init", action="store_true", help="按骨架创建缺失目录和 MANIFEST")
    args = ap.parse_args()

    requested = Path(args.path).expanduser().absolute()
    root = requested.resolve()
    if args.init:
        projects = Path(r"D:\work")
        if requested != root or root.parent.parent != projects or not projects.is_dir():
            print(f"[ERROR] 初始化目标必须是 D:\\work\\<分类>\\<项目> 下的真实目录: {root}")
            return 2
        if root.exists() and not root.is_dir():
            print(f"[ERROR] 初始化目标不是目录: {root}")
            return 2
        for name in [*SKELETON, "MANIFEST.md"]:
            entry = root / name
            expected = entry.is_file() if name == "MANIFEST.md" else entry.is_dir()
            if entry.resolve() != entry or (entry.exists() and not expected):
                print(f"[ERROR] 初始化目标包含链接或类型不符的骨架项: {entry}")
                return 2
        root.mkdir(parents=True, exist_ok=True)
        do_init(root)
        print("")
    elif not root.is_dir():
        print(f"[ERROR] 目录不存在: {root}")
        return 2

    check_structure(root)
    check_root_entries(root)
    check_results(root)
    check_sim_projects(root)
    check_tmp(root)
    check_results_in_tmp(root)
    check_junk(root)
    check_names(root)
    check_empty_dirs(root)
    check_duplicates(root)
    check_huge(root)
    check_c_temp(root)

    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    findings.sort(key=lambda x: (order[x[0]], x[1]))

    print(f"审计目录: {root}")
    print("-" * 60)
    if not findings:
        print("未发现问题。")
    else:
        for level, code, msg in findings:
            print(f"[{level}] {code} {msg}")
    counts = {k: sum(1 for f in findings if f[0] == k) for k in order}
    print("-" * 60)
    print(f"ERROR {counts['ERROR']} | WARN {counts['WARN']} | INFO {counts['INFO']}")
    if counts["ERROR"]:
        print("结论: 不合规，收尾前必须修复 ERROR 项。")
        return 1
    print("结论: 通过（WARN 项建议处理，INFO 项可忽略）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())

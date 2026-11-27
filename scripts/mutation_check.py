#!/usr/bin/env python3
"""变异自证：证明 AC1 的核对真能抓住“某项没写期限”的回归。

- A 相：原样跑核对器 + 全量 pytest，全过。
- B 相：复制一份仓，只删掉手机号章节里的“保存期限”那一行（只改这一处），
  跑核对器必须 FAIL，且变红原因必须是 AC1 手机号缺少保存期限；
  再跑 tests/test_ac1_items.py，必须变红。
- C 相：原样全量 pytest 再跑一遍，全过；并核对指引文本 SHA256 变异
  前后一致（变异只在临时目录里做，不改本仓任何文件）。
"""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE_REL = os.path.join("docs", "privacy-guide.md")
REMOVED_LINE = "- 保存期限：会员有效期内保存；会员注销后 30 天内删除。"

SKIP_DIRS = {".venv", "__pycache__", ".pytest_cache", ".git", "evidence"}


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def run(cmd: list[str], cwd: str) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    return proc.returncode, proc.stdout + proc.stderr


def copy_tree(dst: str) -> None:
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        rel = os.path.relpath(dirpath, ROOT)
        target = dst if rel == "." else os.path.join(dst, rel)
        os.makedirs(target, exist_ok=True)
        for name in filenames:
            src = os.path.join(dirpath, name)
            shutil.copy2(src, os.path.join(target, name))


def main() -> int:
    before = sha256(os.path.join(ROOT, GUIDE_REL))
    print(f"guide sha256 before: {before}")

    print("=== PHASE A: 原样核对 + 全量 pytest ===")
    code_a1, out_a1 = run([sys.executable, "scripts/check_privacy_guide.py"], cwd=ROOT)
    print(out_a1, end="")
    print(f"PHASE A checker exit={code_a1}")
    if code_a1 != 0:
        print("MUTATION CHECK: FAIL（A 相核对器未通过）")
        return 1
    code_a2, out_a2 = run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT)
    print(out_a2, end="")
    print(f"PHASE A pytest exit={code_a2}")
    if code_a2 != 0:
        print("MUTATION CHECK: FAIL（A 相原样测试未全过）")
        return 1

    print("=== PHASE B: 变异（删手机号章节的保存期限行） ===")
    with tempfile.TemporaryDirectory(prefix="3001-mutation-") as tmp:
        copy_tree(tmp)
        guide_path = os.path.join(tmp, GUIDE_REL)
        text = open(guide_path, encoding="utf-8").read()
        assert REMOVED_LINE in text, "变异目标行不存在"
        text = text.replace(REMOVED_LINE + "\n", "", 1)
        open(guide_path, "w", encoding="utf-8").write(text)
        code_b1, out_b1 = run([sys.executable, "scripts/check_privacy_guide.py"], cwd=tmp)
        print(out_b1, end="")
        print(f"PHASE B checker exit={code_b1}")
        if code_b1 == 0:
            print("MUTATION CHECK: FAIL（B 相核对器未变红）")
            return 1
        if "AC1" not in out_b1 or "手机号" not in out_b1 or "保存期限" not in out_b1:
            print("MUTATION CHECK: FAIL（B 相变红原因不是 AC1 手机号缺少保存期限）")
            return 1
        code_b2, out_b2 = run(
            [sys.executable, "-m", "pytest", "-q", "tests/test_ac1_items.py"], cwd=tmp
        )
        print(out_b2, end="")
        print(f"PHASE B test_ac1 exit={code_b2}")
        if code_b2 == 0:
            print("MUTATION CHECK: FAIL（B 相 AC1 测试未变红）")
            return 1

    print("=== PHASE C: 原样全量 pytest 再跑一遍 + 指引 SHA 核对 ===")
    code_c, out_c = run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT)
    print(out_c, end="")
    print(f"PHASE C pytest exit={code_c}")
    if code_c != 0:
        print("MUTATION CHECK: FAIL（C 相原样测试未全过）")
        return 1
    after = sha256(os.path.join(ROOT, GUIDE_REL))
    print(f"guide sha256 after: {after}")
    if after != before:
        print("MUTATION CHECK: FAIL（指引文本 SHA256 变异前后不一致）")
        return 1

    print("MUTATION CHECK: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

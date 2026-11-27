"""隐私保护指引核对器（#3001，S4-REV-001）。

对照三条验收标准，逐项核对指引文本与数据表：
  AC1 每项个人信息都写明目的、方式与期限
  AC2 对照表中每个调用的隐私接口都有对应的信息项
  AC3 文本中的联系方式与主体名称使用占位

只读标准库；不连真实服务；只用虚构测试数据。
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GUIDE = ROOT / "docs" / "privacy-guide.md"
ITEMS_JSON = ROOT / "data" / "privacy-items.json"
MAPPING_JSON = ROOT / "data" / "api-mapping.json"

REQUIRED_PLACEHOLDERS = ["（主体名称）", "（联系电话）", "（联系邮箱）", "（联系地址）"]
REQUIRED_FIELDS = ["收集目的：", "使用方式：", "存储地点：", "保存期限："]
MOBILE_RE = re.compile(r"1[3-9]\d{9}")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


def load() -> tuple[str, dict, dict]:
    guide = GUIDE.read_text(encoding="utf-8")
    items = json.loads(ITEMS_JSON.read_text(encoding="utf-8"))
    mapping = json.loads(MAPPING_JSON.read_text(encoding="utf-8"))
    return guide, items, mapping


def section_of(guide: str, name: str) -> str:
    """取指引文本中以该信息项为标题的章节（到下一 ## 标题为止）。"""
    parts = guide.split("## ")
    for part in parts:
        if part.startswith(name + "\n"):
            return part
    return ""


def check_ac1(guide: str, items: dict) -> list[str]:
    fails = []
    for item in items["items"]:
        name = item["name"]
        section = section_of(guide, name)
        if not section:
            fails.append(f"AC1：指引中缺少信息项章节「{name}」")
            continue
        for field in REQUIRED_FIELDS:
            if field not in section:
                fails.append(f"AC1：「{name}」章节缺少「{field}」")
        for word in ("目的", "方式", "期限"):
            if word not in section:
                fails.append(f"AC1：「{name}」章节未写明{word}")
    return fails


def check_ac2(guide: str, items: dict, mapping: dict) -> list[str]:
    fails = []
    item_names = {item["name"] for item in items["items"]}
    mapped_items = set()
    for row in mapping["mapping"]:
        api = row.get("api", "")
        item = row.get("item", "")
        if not api:
            fails.append("AC2：对照表存在未写接口的行")
        if not item:
            fails.append(f"AC2：接口 {api} 没有对应的信息项")
        elif item not in item_names:
            fails.append(f"AC2：接口 {api} 对应的信息项「{item}」不在信息项表里")
        else:
            mapped_items.add(item)
        if api and item:
            if api not in guide or item not in guide:
                fails.append(f"AC2：对照表行 {api} / {item} 未出现在指引文本的对照表里")
    for name in sorted(item_names - mapped_items):
        fails.append(f"AC2：信息项「{name}」没有对应的调用接口")
    return fails


def check_ac3(guide: str) -> list[str]:
    fails = []
    for ph in REQUIRED_PLACEHOLDERS:
        if ph not in guide:
            fails.append(f"AC3：指引中缺少占位「{ph}」")
    for hit in MOBILE_RE.findall(guide):
        fails.append(f"AC3：指引中出现真实手机号样式：{hit}")
    for hit in EMAIL_RE.findall(guide):
        if not hit.endswith("@example.com"):
            fails.append(f"AC3：指引中出现真实邮箱样式：{hit}")
    for word in ("有限公司", "股份有限公司"):
        if word in guide:
            fails.append(f"AC3：指引中出现真实主体名称样式：{word}")
    return fails


def run_checks() -> tuple[list[str], dict]:
    guide, items, mapping = load()
    fails = []
    fails += check_ac1(guide, items)
    fails += check_ac2(guide, items, mapping)
    fails += check_ac3(guide)
    summary = {
        "items": len(items["items"]),
        "mapping_rows": len(mapping["mapping"]),
        "placeholders": len(REQUIRED_PLACEHOLDERS),
        "fails": len(fails),
    }
    return fails, summary


def main() -> int:
    fails, summary = run_checks()
    print(f"items={summary['items']} mapping_rows={summary['mapping_rows']} "
          f"placeholders={summary['placeholders']} fails={summary['fails']}")
    if fails:
        for fail in fails:
            print("FAIL: " + fail)
        print("PRIVACY GUIDE CHECK: FAIL")
        return 1
    print("PRIVACY GUIDE CHECK: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())

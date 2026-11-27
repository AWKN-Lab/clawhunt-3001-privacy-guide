"""AC1：每项个人信息都写明目的、方式与期限。"""

import json
from pathlib import Path

import pytest

from privacy_guide.checker import REQUIRED_FIELDS, check_ac1, load, section_of

GUIDE, ITEMS, _MAPPING = load()
NAMES = [item["name"] for item in ITEMS["items"]]


@pytest.mark.parametrize("name", NAMES)
def test_item_section_has_purpose_method_retention(name):
    section = section_of(GUIDE, name)
    assert section, f"缺少信息项章节「{name}」"
    assert "目的" in section, f"「{name}」未写明目的"
    assert "方式" in section, f"「{name}」未写明方式"
    assert "期限" in section, f"「{name}」未写明期限"


@pytest.mark.parametrize("name", NAMES)
def test_item_section_has_all_four_fields(name):
    section = section_of(GUIDE, name)
    assert section, f"缺少信息项章节「{name}」"
    for field in REQUIRED_FIELDS:
        assert field in section, f"「{name}」缺少「{field}」"


def test_item_count_is_four():
    assert len(NAMES) == 4
    assert set(NAMES) == {
        "手机号",
        "微信昵称与头像",
        "位置（只用于资源地图且只到街道级）",
        "相册与相机（用于上传名片与图片）",
    }


def test_checker_ac1_passes():
    assert check_ac1(GUIDE, ITEMS) == []


def test_items_json_matches_guide_sections():
    raw = json.loads(
        (Path(__file__).resolve().parents[1] / "data" / "privacy-items.json").read_text(
            encoding="utf-8"
        )
    )
    for item in raw["items"]:
        for key in ("purpose", "method", "storage", "retention"):
            assert item[key].strip(), f"「{item['name']}」的 {key} 为空"

"""AC2：对照表中每个调用的隐私接口都有对应的信息项。"""

from privacy_guide.checker import check_ac2, load

GUIDE, ITEMS, MAPPING = load()


def test_every_api_has_item():
    for row in MAPPING["mapping"]:
        assert row["api"], "对照表存在未写接口的行"
        assert row["item"], f"接口 {row['api']} 没有对应的信息项"
        assert row["item"] in {i["name"] for i in ITEMS["items"]}, (
            f"接口 {row['api']} 对应的信息项「{row['item']}」不在信息项表里"
        )


def test_every_item_has_api():
    mapped = {row["item"] for row in MAPPING["mapping"]}
    for item in ITEMS["items"]:
        assert item["name"] in mapped, f"信息项「{item['name']}」没有对应的调用接口"


def test_mapping_table_in_guide():
    table_section = GUIDE.split("## 接口与信息项对照表", 1)[1].split("## ", 1)[0]
    for row in MAPPING["mapping"]:
        assert row["api"] in table_section, f"对照表里缺少接口 {row['api']}"
        assert row["item"] in table_section, f"对照表里缺少信息项 {row['item']}"


def test_mapping_row_count_is_four():
    assert len(MAPPING["mapping"]) == 4


def test_checker_ac2_passes():
    assert check_ac2(GUIDE, ITEMS, MAPPING) == []

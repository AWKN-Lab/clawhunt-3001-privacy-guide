"""指引结构：章节齐全、共享声明与用户权利。"""

from privacy_guide.checker import load

GUIDE, _ITEMS, _MAPPING = load()


def test_guide_has_all_sections():
    for heading in (
        "## 适用范围",
        "## 手机号",
        "## 微信昵称与头像",
        "## 位置（只用于资源地图且只到街道级）",
        "## 相册与相机（用于上传名片与图片）",
        "## 接口与信息项对照表",
        "## 共享与委托处理",
        "## 你的权利与行使方式",
        "## 联系方式",
    ):
        assert heading in GUIDE, f"指引缺少章节「{heading}」"


def test_sharing_statement():
    assert "不会向任何第三方共享你的个人信息" in GUIDE


def test_user_rights_present():
    for word in ("查阅", "复制", "更正", "删除", "撤回授权", "注销账号"):
        assert word in GUIDE, f"用户权利缺少「{word}」"


def test_non_collecting_apis_noted():
    assert "wx.getPrivacySetting" in GUIDE
    assert "不收集个人信息" in GUIDE

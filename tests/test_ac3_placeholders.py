"""AC3：文本中的联系方式与主体名称使用占位。"""

import re

from privacy_guide.checker import REQUIRED_PLACEHOLDERS, check_ac3, load

GUIDE, _ITEMS, _MAPPING = load()


def test_placeholders_present():
    for ph in REQUIRED_PLACEHOLDERS:
        assert ph in GUIDE, f"指引中缺少占位「{ph}」"


def test_no_real_phone_number():
    assert not re.findall(r"1[3-9]\d{9}", GUIDE), "指引中出现真实手机号样式"


def test_no_real_email_or_company_name():
    assert not re.findall(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", GUIDE
    ), "指引中出现真实邮箱样式"
    assert "有限公司" not in GUIDE, "指引中出现真实主体名称样式"
    assert "股份有限公司" not in GUIDE, "指引中出现真实主体名称样式"


def test_checker_ac3_passes():
    assert check_ac3(GUIDE) == []

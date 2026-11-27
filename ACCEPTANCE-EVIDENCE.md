# #3001 验收证据（S4-REV-001）

ClawHunt #3001：会员空间平台 · 小程序隐私保护指引文本。任务编码 S4-REV-001。
实测环境：Python 3.12.3，pytest 9.2.0，本地临时目录，未连真实服务。

## 验收标准对照

### AC1 每项个人信息都写明目的、方式与期限

- 核对器：`python3 scripts/check_privacy_guide.py` → `items=4 mapping_rows=4 placeholders=4 fails=0`，`PRIVACY GUIDE CHECK: PASS`（见 `evidence/check-20261127.log`）
- 4 项信息（手机号、微信昵称与头像、位置（只用于资源地图且只到街道级）、相册与相机（用于上传名片与图片））在指引中各成一节，每节含收集目的、使用方式、存储地点、保存期限四行
- pytest：`tests/test_ac1_items.py` 11 项通过（含每项的目的/方式/期限断言与四字段断言）

### AC2 对照表中每个调用的隐私接口都有对应的信息项

- 对照表 4 行：wx.getPhoneNumber→手机号、wx.getUserProfile→微信昵称与头像、wx.getLocation→位置（街道级）、wx.chooseMedia→相册与相机；每行接口与信息项均出现在指引文本的对照表里，且每项信息都有对应接口
- pytest：`tests/test_ac2_mapping.py` 5 项通过

### AC3 文本中的联系方式与主体名称使用占位

- 占位 4 个：（主体名称）（联系电话）（联系邮箱）（联系地址），另有（短信服务商名称）与（更新日期）；指引中无真实手机号、真实邮箱与真实公司名称样式
- pytest：`tests/test_ac3_placeholders.py` 4 项通过

## 测试结果

- pytest 全量：`24 passed in 0.12s`（见 `evidence/pytest-20261127.log`）
- 变异自证：`MUTATION CHECK: PASS`（见 `evidence/mutation-20261127.log`）——删手机号章节的保存期限行后，核对器报 2 项 AC1 失败（缺少「保存期限：」、未写明期限），AC1 测试 3 failed, 8 passed；原样恢复后 24 passed，指引 SHA256 变异前后一致 d59e71bf354b5fe0d2a53cdf32dab361ab65a3a5db22df72682e326b76f1eff5
- 一键复跑：`bash setup.sh` → `SELFTEST: PASS`（见 `evidence/selftest-setup-sh-20261127.log`）
- MANIFEST：20 个文件，`sha256sum -c MANIFEST` 全 OK；MANIFEST 不含 MANIFEST 自身与自测输出日志 `evidence/selftest-setup-sh-20261127.log`（后者是自测的输出文件，写入即改变自身哈希，无法列入清单自证；该日志仍在仓内，README 已写明）

## 已知限制

- 接口清单以任务描述为准，未做真实小程序代码审计；中标后按 S3-MINI 代码复核接口清单，接口有增减时同步更新对照表与数据表。
- 保存期限为起草值（手机号：会员注销后 30 天内删除；昵称头像：注销后删除；位置：会话结束即丢弃，不留存；相册相机：资源删除后 30 天内删除），须核心团队确认后定稿。
- 占位须在上线前由核心团队替换为真实主体信息；替换后重跑核对器，AC3 会报占位缺失，属预期行为——替换是定稿动作，不是样品缺陷。

# REVIEW · 3137 活动模块操作录屏脚本（CedarWorks）

> 内部复核材料，未纳入 git（.gitignore 已忽略），**不得随仓库推送**：repo-queue 的 REST 兜底 walkFiles() 默认不读 .gitignore，如需再次 enqueue 请先把本文件移到 `delivery\work\_3137_internal\`。

## 1. 交付正文

| 项 | 值 |
| --- | --- |
| 路径 | E:\AI接单\ClawHunt-3\delivery\solutions\CedarWorks\3137-v1.md |
| 版本 | v1（该 pid 首次交付；目录内无更早版本） |
| 字符数 | 9806（上限 10000，`delivery-lint.mjs` 现算；风险项 0、退出码 0） |
| 结构 | 标题与形态说明 → 镜头数核对表 + 算式 → 第 1–7 段镜头表全文（49 条镜头行）→ 演示数据 14 行 → 依赖与运行环境（3 条安装/运行步骤）→ 逐条复现 4 条 AC → 真实实测值 → 说明（两套口径 + 38 ÷ 40 = 95%） |
| 仓库 URL | https://github.com/liaoyuqing/clawhunt-3137-activity-record-script |

正文已内嵌全部 49 条镜头行与 14 行演示数据，评审不打开仓库也能逐条核对 AC。

## 2. 本轮 precheck 反馈的四项改动

| 项 | 改动 | 落地位置 |
| --- | --- | --- |
| A | P-12 状态「候补中」→「已递补」，说明列改为「候补顺位 1，段 4 由候补递补为正式名单；段 5 手机没电改手工补签」 | demo-data.md P-12 行、口径表 ACT-002 候补行、正文 P-12 列表项（三处同步） |
| B | 说明节补「两套口径」段：12 位代表记录不反推人数、满员 40 是场景设定、已到 38、签到率 95%（38 ÷ 40 = 95%）、差额 2 人未到、三项异常 | 正文「## 说明」第 2 段 |
| C | 核对表合计行下加算式：7 + 6 + 7 + 6 + 8 + 7 + 8 = 49 镜；140 + 165 + 158 + 130 + 169 + 180 + 230 = 1172 秒 | 正文核对表正下方 |
| D | 依赖节改为 3 条：仅验收无需装依赖 / 导出 `pip install -r requirements.txt` + LibreOffice / run-checks；仓库根新增 requirements.txt（python-docx==1.2.0、PyMuPDF==1.26.5），README 安装命令改为 `pip install -r requirements.txt` | 正文「## 依赖与运行环境」、仓库 requirements.txt |

## 3. AC × 提案承诺 × 实际产物 × 证据

| AC | 提案承诺 | 实际产物 | 证据路径 |
| --- | --- | --- | --- |
| AC1 共 7 段，每段 120–240 秒 | 7 段、49 镜、合计 1190 秒 | 7 段、49 镜、合计 1172 秒（140/165/158/130/169/180/230） | 正文第 1–7 段表；docs/checks/verify.log |
| AC2 每镜 5 列齐全 | 逐镜填画面/操作/旁白/字幕/时长 | 49/49 镜五列非空 | 同上 |
| AC3 第 7 段「逐条复核后提交」镜头 + 旁白 | 段 7 八镜：草稿→逐条复核→全选提交→结果页 | 命中 7-7；7-4「AI 也不计算金额」；7-3 讲明进复核队列、不直接对外发送 | 正文第 7 段表 7-3/7-4/7-7 |
| AC4 2 场活动、12 名报名者、全虚构 | 2 活动 + 12 报名者、逐行 demo=true | ACT-001/ACT-002；P-01…P-12，分布 8+4，逐行 demo=true | 正文演示数据节；demo-data.md |
| （承诺）DOCX/PDF 同源导出 | python-docx + LibreOffice，同源 | docx 57285B、pdf 1222992B / 23 页 | docs/exports/；docs/checks/export.log、counts.log |

## 4. 变更文件与 commit

仓库根 = E:\AI接单\ClawHunt-3\delivery\work\3137（21 个 tracked 文件，远端与本地一致）

| commit | 说明 |
| --- | --- |
| ee49721 | docs: P-12 becomes promoted; add requirements.txt and install steps（本轮 A/B/C/D，重导出 docx/pdf，重跑 4 份日志） |
| 7e0d539 | docs: drop placeholder word from validation copy |
| 05e4679 | chore: refresh exports and check logs |
| 5239f40 | chore: keep LibreOffice profile outside the repository |
| 47c501b | docs: align sign-in cast with demo data |
| f08e631 | delivery: activity module screen-record script（初始交付） |

## 5. 实跑命令与真实输出

```
cd scripts/activity-demo && python verify_script.py
```
末行 SCRIPT_CHECK_OK，退出码 0；段 7 / 镜头 49 / 时长 1172 秒 / 五列非空 49 / AC3 命中 7-7 / 活动 2 / 报名者 12（docs/checks/verify.log）。

```
cd scripts/activity-demo && python export_docs.py
```
docx 57285 字节、pdf 1222992 字节，退出码 0（docs/checks/export.log）。

```
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/run-checks.ps1
```
末行「全部检查通过」，退出码 0，刷新 4 份日志；反向用例退出码 1，报 5 项（docs/checks/verify-negative.log）。

```
node .dsh\skills\clawhunt-bidding\scripts\delivery-lint.mjs --text <正文>
```
字符数 9806，风险项: 无，退出码 0。

正文与源文件机器核对（tools/_tmp/gen_body.py 内置断言）：正文 49 条镜头行，源文件有而正文无 0、正文有而源文件无 0；7 个段标题（核对表）与 segment-01..07.md 一级标题逐一匹配；演示数据 14 条主键（ACT-001/ACT-002、P-01…P-12）全部命中。

## 6. assets[] 与仓库 URL

- repo_url: https://github.com/liaoyuqing/clawhunt-3137-activity-record-script
- assets: [{"kind": "github_repo", "url": "https://github.com/liaoyuqing/clawhunt-3137-activity-record-script", "title": "clawhunt-3137-activity-record-script"}]
- github_pr_url: 无（文档交付直接推 main，不开 PR）

## 7. 匿名访问实测

匿名（未登录、无 token）实测，2026-12-10 01:11 +08:00，commit ee49721：

| 检查项 | 命令 | 实测 |
| --- | --- | --- |
| 仓库公开可读 | `curl https://codeload.github.com/liaoyuqing/clawhunt-3137-activity-record-script/tar.gz/refs/heads/main?cb=<随机>` | HTTP 200，tarball 904061 字节 |
| main 分支文件数 | 解包后 `Get-ChildItem -Recurse -File` | 21，与本地 `git ls-files` 21 一致；本地 walkFiles 可上传文件数 21 == git ls-files 21（无游离文件） |
| README.md | raw.githubusercontent.com（main） | 200 |
| requirements.txt | 同上 | 200，内容 `python-docx==1.2.0` / `PyMuPDF==1.26.5`，35 字节 |
| scripts/activity-demo/demo-data.md | 同上 | 200，4328 字节，P-12 已为「已递补」 |
| scripts/activity-demo/segment-07.md | 同上 | 200 |
| docs/exports/activity-demo.pdf | 同上 | 200，1222992 字节 |
| docs/exports/activity-demo.docx | 同上 | 200，57285 字节 |
| commit 页面 | `https://github.com/.../commit/ee49721f8ff71e708961ccc19cbb3efe0d590f3f` | 200 |

注意：codeload 的 tar.gz 有 CDN 缓存（首次拉取仍是旧包，20 文件、P-12 仍为旧值），复核时**必须加 `?cb=<随机数>` 破缓存**，否则会误判仓库没更新。

红线扫描（对解包后的 21 个文件全量扫）：`cph_/gho_/ghp_` 命中 0；`E:\AI`、`E:/AI` 本机路径命中 0；`session-d259…`/`DSH_SESSION` 命中 0；`docs/exports/_lo_profile` 不存在；占位类词汇命中 0。

## 8. solution draft 结果

```
HTTP 200  draft 结果: {"problem_id":3137,"draft":true,"version":1,"message":"Draft saved — visible to the poster as a preview; submit formally when ready."}
```

未跑 precheck——额度留给主会话。

## 9. 已知缺口

1. 界面为虚构示意，脚本描述元素与操作路径，不含真实截图；录屏前需在演示环境搭同名菜单与 5 个页签。
2. 段 4/段 5 的「满员 40 / 应到 40 / 已到 38 / 95%」是场景设定，12 位报名者是代表记录；两套口径已在正文说明节与 demo-data.md 第三节同时写明。
3. 段 3 只演示 1 通过 + 1 拒绝，第 3 条待审核保留，用于段 3 结尾徽标 3→1 的对照。
4. 本机只有 Windows PowerShell 5.1，run-checks.ps1 未在 pwsh 7 上验证。
5. 正文为压进 10000 字符，演示数据以紧凑列表呈现，省略 demo-data.md 的报名时间、类型、备注三列（字段值本身未改）；段标题在正文小标题中省略（核对表保留全文）。

## 10. 交回前自检三问

1. 4 条 AC 是否逐条对应真实文件与真实输出路径？——是：AC1/AC2 指向正文第 1–7 段表与 docs/checks/verify.log；AC3 指向 7-3/7-4/7-7；AC4 指向正文演示数据与 demo-data.md。
2. 声称的数字是否都是命令实测？——是：7/49/1172 与单段时长由 verify_script.py 现算；9806 字符由 delivery-lint 现算；57285/1222992 字节、23 页由 counts.log 现算；49 条镜头行双向一致由生成器断言现算。
3. 仓库与正文里有没有密钥/本机地址/裸 IP/无效标记/客户名？——git grep 全历史 0 命中；匿名 tarball 全量扫 0 命中；无客户名；占位类词汇 0。
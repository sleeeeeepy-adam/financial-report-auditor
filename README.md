# Financial Report Auditor

**报告算对了，来源和假设也站得住吗？** 先用一份合成案例复算报价差、市值和四档估值，再逐项审阅来源、同业与尾部风险。

Audit investment research against primary evidence. The offline checker recomputes a declared single-currency positive-EPS snapshot, including quote differences, market capitalization, scenario targets and weighted sensitivity. It cannot fetch filings, confirm source independence or assess investment merit.

**试用提示词**

> 请独立核查这份报告的来源和计算，把算术错误、证据不足和假设分歧分开说明。

将仓库内容放进名为 financial-report-auditor 的技能目录，确保 [SKILL.md](SKILL.md) 位于该目录第一层。参见 [输入口径](references/model.md) 与 [审计工作表](references/review.md)。示例完全虚构，阈值仅作演示。工具用于质量核对，不构成投资建议。

## 快速验证 / Quick start

在仓库根目录运行以下命令。需要 Python 3.12 或更高版本，仅使用标准库，无需账号或 API 密钥。根据本机安装方式，可将 `python` 替换为 `python3` 或 `py -3.12`。直接使用脚本无需安装技能。若安装为技能，保留子目录结构，重载客户端后核对技能名。

Run from the repository root with Python 3.12+. No package install is required. The first command should return PASS. Tests include failing inputs. For agent use, keep the skill folder and its supporting files together.

```sh
python -B scripts/check.py examples/case.json
python -B -m unittest discover -s tests -v
```

示例主价为 40，股数为 25 百万股，市值为 1000 百万。四档情景按权重求和为 `16 × 0.05 + 30 × 0.20 + 48 × 0.55 + 70 × 0.20 = 47.20`。

将 `examples/case.json` 复制到仓库外，把副本中的 `shares_millions` 从 `"25"` 改为 `"2500"`。使用副本路径重新运行，预期退出 1。应报告市值计算为 100000，披露为 1000，差额为 99000。

In a copy of the case, change the share count from `"25"` to `"2500"` and rerun the checker. Expect a market cap mismatch and exit 1. The synthetic inputs demonstrate arithmetic only. A pass does not validate the market data or assumptions.

查看输出中 `timezone_name` 的状态。缺少时区数据库时仅检查名称格式，需人工确认时区。示例只核对单币种、正盈利的 P/E 模型，来源真实性与权重的合理性另行审阅。

|退出码 / Exit|含义 / Meaning|
|---|---|
|0 PASS|已配置的检查通过 / configured checks passed|
|1 FAIL|发现不一致或未满足条件 / discrepancy or unmet condition|
|2 INVALID|输入、路径、格式或运行错误 / invalid input or execution error|

使用可信的本地 UTF-8 JSON 文件。脚本不联网、不执行输入中的命令、不改写源文件。终端和调用工具可能记录输出，公开前请核查标识符、文件名、数字和指纹。

## 贡献与安全 / Contributing safely

反馈请附版本、最小合成样本、命令、预期和实际退出码。修改规则时补充正反测试。不要在公开 Issue、日志或提交记录中放入凭据、真实报告或客户数据。安全问题优先通过仓库启用的私下报告渠道联系维护者。

Use synthetic reproductions and include expected and actual results. Keep private inputs outside the checkout. Report sensitive issues privately.

[MIT](LICENSE) 适用于本仓库可授权的代码与文档。使用者需自行确认输入和第三方材料的权利。

# Financial Report Auditor

[English](README.en.md) · [下载完整 ZIP](https://github.com/sleeeeeepy-adam/financial-report-auditor/archive/refs/heads/main.zip) · [版本记录](https://github.com/sleeeeeepy-adam/financial-report-auditor/releases)

**一处股数单位错误，会把市值放大多少倍？** 用两组报价和一份估值快照，复算报价差、市值、四档目标价及加权结果。再用审计工作表追溯来源和估值假设。

适合发布前复核研报的分析师、审稿人、个人投资者和金融学习者。准备结构化的报价、股数、每股收益和市盈率假设。示例全部虚构，仅供质量核对，不构成投资建议。

![股价 40 美元。股数从 25 百万股改成 2500 百万股后，复算市值变为披露值的 100 倍。恢复后通过。](docs/demo.svg)

## 30 秒试用

解压完整仓库，在能看到 `demo.py` 的目录打开终端。需要 Python 3.12 或更高版本，仅用标准库。无需账号、API 密钥、模型或 Agent。按本机情况可将 `python` 换成 `python3` 或 `py -3.12`。

```sh
python -B demo.py
```

[合成示例](examples/case.json) 以百万股为单位。演示把 `shares_millions` 从 `"25"` 改成 `"2500"`，报告市值仍为 10 亿美元。复算得到 1,000 亿美元，相差 990 亿美元。输出中 `market cap (millions)` 以百万美元显示，差额是 `99000.00`。

演示在临时副本上运行真实检查器，预期为 **PASS → FAIL → PASS**，检查器分别退出 `0 → 1 → 0`。三次符合预期时，演示程序本身退出 `0`。恢复操作只针对示例副本，原文件保持不变。

## 适用范围

|你想核对什么|怎样做|
|---|---|
|报价、股本单位与期末市值|在 [输入说明](references/model.md) 指定的口径下复算，确认时点与股权单位一致|
|极端下行、悲观、基准、乐观四档情景|检查每股收益乘市盈率、情景排序、权重和加权目标。示例结果为 `47.20`|
|来源可信度、同业选择和风险假设|用 [审计工作表](references/review.md) 对照原始披露人工审阅。不同来源标签未必代表独立数据|

脚本限单币种、正每股收益的市盈率模型。亏损公司、跨币种估值和现金流折现需要另行建模。它不读取整份 PDF，也不会抓取行情或给出交易建议。

## 换成自己的材料

先在完整仓库根目录直接检查示例，查看 JSON 输出。

```sh
python -B scripts/check.py examples/case.json
```

将 [case.json](examples/case.json) 复制到仓库外，用自己的十进制字符串替换报价、股数、情景和权重。独立确定容差，示例阈值仅用于教学。把命令最后一个参数换成副本路径。

先看 `timezone_name`。本机缺时区数据库时，检查器只能核对名称格式。复算通过仍需核实交易日、来源独立性和假设是否合理。

检查器退出码为 `0 PASS` 时表示已配置的检查通过，`1 FAIL` 表示发现不一致，`2 INVALID` 表示输入、路径或运行有问题。

## 适用模型和 Agent

**模型**　检查器只需要本机 Python。GPT、Claude、Gemini、DeepSeek、Qwen 等模型可参考文字流程。纯文本聊天只能分析你提供的材料。需要实际验收时，客户端还要能读指定文件、运行 Python 并返回结果。没有逐一测试各模型的效果或自动触发。

**安装**　把 [SKILL.md](SKILL.md)、`scripts/`、`references/` 和 `examples/` 放进名为 `financial-report-auditor/` 的技能目录。先比对同名技能，避免覆盖。不要复制 `.git`，也不要多套一层解压后的版本目录。

|客户端|项目内应看到的路径|怎样找到技能|
|---|---|---|
|[Codex CLI](https://learn.chatgpt.com/docs/build-skills)|`.agents/skills/financial-report-auditor/SKILL.md`|`/skills` 或 `$financial-report-auditor`|
|[Claude Code](https://code.claude.com/docs/en/skills)|`.claude/skills/financial-report-auditor/SKILL.md`|`/financial-report-auditor`|
|[Gemini CLI](https://geminicli.com/docs/cli/skills/)|`.gemini/skills/financial-report-auditor/SKILL.md`|`/skills reload` 后用 `/skills list`|

**验证范围**　Windows 上的 Codex CLI `0.180.0-alpha.5.1` 在隔离项目中通过 [skills/list](https://learn.chatgpt.com/docs/app-server) 识别了此技能。Python 命令另行实测。Claude Code 和 Gemini CLI 的路径依据官方文档。它们与 Cursor、Trae 均未在本项目做端到端测试。Gemini CLI 也能读取 `.agents/skills/`，两处选一处即可。

**安装到 Codex CLI 后**，从试用项目根目录运行下面的命令。

```sh
python -B .agents/skills/financial-report-auditor/scripts/check.py .agents/skills/financial-report-auditor/examples/case.json
```

试用提示词

> $financial-report-auditor 请用合成的 case.json 复算市值和四档估值，给出实际命令、退出码和差额。把发现的计算错误、待核实的来源和需要讨论的假设分开列出。

## 隐私与反馈

仅使用可信的本地 UTF-8 JSON。检查器不联网、不改写源文件、不执行输入中的命令。Agent 可能将上下文发给模型服务，只授权需要读取的文件。真实材料放在仓库外。日志可能包含文件名、标识符、数字和指纹。

完整仓库可运行 `python -B -m unittest discover -s tests -v`。改规则时补充正反测试。反馈请附版本、最小合成样例、命令、预期与实际退出码。不要在公开 Issue、日志或提交中放凭据、真实报告或客户数据。安全问题请[私下报告](https://github.com/sleeeeeepy-adam/financial-report-auditor/security/advisories/new)。

[MIT](LICENSE) 适用于本仓库可授权的代码与文档。输入和第三方材料的权利需另行确认。

# HFSS 天线工作流 · Codex Skill

把天线任务分为论文与方案分析、建模、几何复查、扫频和报告配置、已有结果分析、授权求解及受控优化。技能根据当前请求选择交付终点，并记录模型、求解与数据的对应关系。

## 安装

在 Codex 里发送这句话。

```text
用 $skill-installer 从 GitHub 安装 ZZH163/hfss-antenna-workflow。分支 main，技能路径 .，安装名称 hfss-antenna-workflow。
```

安装后打开新会话，输入 `$hfss-antenna-workflow`。也可以从 [GitHub Releases](https://github.com/ZZH163/hfss-antenna-workflow/releases) 选择版本，下载 ZIP，将解压目录改名为 `hfss-antenna-workflow` 后放入 Codex 的 skills 目录。保留 `SKILL.md` 和 `references/` 的相对位置。使用安装器安装指定版本时，把提示中的 `main` 换成发布标签。

### Windows PowerShell 手动安装

```powershell
$codexDir = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
$skillPath = Join-Path $codexDir 'skills/hfss-antenna-workflow'
git clone https://github.com/ZZH163/hfss-antenna-workflow.git $skillPath
```

## 使用

> $hfss-antenna-workflow 检查这份 HFSS 工程的结构尺寸、端口和边界，只做复查。

文档分析可以直接使用此技能。执行 AEDT 操作时，需要 Windows 上的 HFSS 2024 R1 和 [HFSS MCP 连接器](https://github.com/ZZH163/hfss-connector)。涉及印刷正交双 Y 馈线可加装 [printed-dual-y-feed](https://github.com/ZZH163/printed-dual-y-feed)。

[MIT 许可证](LICENSE)

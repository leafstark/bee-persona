# Bee Persona

[简体中文](#中文) · [English](#english)

## 中文

Bee Persona 是一个 Codex 技能。它从 Bee 手环转写中找出你本人说的话，逐步建立一份带来源的档案，记录你的表达习惯、做决定时考虑的因素，以及仍待验证的观察。你可以用这份档案模拟自己在新情境下会怎么回答。

### 安装

你需要能调用 Bee MCP 的 Codex、Python 3.9 或更高版本，以及 macOS 或 Linux。先确认 Codex 能列出 Bee 对话，然后把这个仓库克隆到个人技能目录：

```sh
git clone https://github.com/leafstark/bee-persona.git ~/.codex/skills/bee-persona
```

如果已经安装过这个技能，请先确认现有目录里的版本和改动。在 Codex 里用 `$bee-persona` 调用技能。如果当前聊天里还没出现技能，可以新开一个聊天再试。

### 使用

| 你想做什么 | 在 Codex 里输入 |
| --- | --- |
| 建立档案 | `$bee-persona 用最近两周的 Bee 对话建立我的分身档案。` |
| 增量更新 | `$bee-persona 更新档案，告诉我新增了哪些观察。` |
| 试用分身 | `$bee-persona 如果我刚试了一个号称能帮我开会的 AI，我下一句可能会问什么？` |
| 纠正归属 | `$bee-persona 这条观察引用的是同事说的话，请撤回并更新档案。` |

每次更新默认扫描最近 14 个本地日历日，最多处理 8 段此前未处理、已完成的对话。技能用说话人标签和上下文共同判断归属，区分「有这个想法」「打算这样做」和「实际做了」。已处理的对话会去重，暂时读取失败的对话可以下次再试。样本足够时，技能会留出一部分对话，用来对照模拟回答和你的真实回答。

### 一个虚构示例

假设转写里有三句话：

- 你在试用一个助手时说「先拿我今天的会试试，能看出最后谁负责吗？」
- 同事说「我一般先看价格。」
- 会场广播说「请带好随身物品。」

技能可以为第一句保存一条**待验证**的观察：「试用新工具时，会先用手头的实际任务检验它的能力。」其他两句属于同事和广播。等其他场景里出现相同做法，技能才会把这条观察升级为稳定习惯。

### 数据和验证

相关转写会通过 Bee MCP 提供给当前 Codex 会话，供模型分析。技能的本地状态脚本只保存提炼后的观察、来源 ID、确认过的纠正和档案文本，默认路径是 `~/Documents/Codex/bee-persona/state.json`。来源 ID 和档案仍包含与你有关的信息，请将状态文件留在自己的设备上。仓库里的演示样本是虚构的。

增量保存、重复运行、读取失败后重试和留出隔离已用模拟数据验证。已在真实账户上单独验证 Bee 的对话列表和逐句转写读取。完整的建档流程仍待真实账户端到端验证。

更多细节见[技能说明](SKILL.md)、[Bee 数据读取](references/bee.md)和[状态文件说明](references/state.md)。

## English

Bee Persona is a Codex skill that builds a source-linked profile from what you said in Bee wearable transcripts. The profile captures how you express yourself, what you consider when making decisions, and which observations still need more evidence. You can use it to simulate how you might respond in a new situation.

### Installation

You need Codex with access to Bee MCP, Python 3.9 or later, and macOS or Linux. First check that Codex can list your Bee conversations, then clone this repository into your personal skills directory.

```sh
git clone https://github.com/leafstark/bee-persona.git ~/.codex/skills/bee-persona
```

If you already have a copy, check its version and local edits first. Invoke the skill as `$bee-persona` in Codex. If the current chat hasn't picked it up, try a new chat.

### Usage

| What you want to do | Prompt in Codex |
| --- | --- |
| Build a profile | `$bee-persona Build my profile from the last two weeks of Bee conversations.` |
| Update it | `$bee-persona Update my profile and tell me which observations were added.` |
| Try the persona | `$bee-persona I just tried an AI that claims it can help with meetings. What would I ask next?` |
| Correct an attribution | `$bee-persona A colleague said the line behind this observation. Please retract it and update my profile.` |

By default, each update scans the last 14 calendar days in your local time zone and processes up to eight completed conversations it hasn't already handled. The skill uses speaker labels and context together to attribute remarks. It distinguishes what you considered, what you intended to do, and what you actually did. It skips previously processed conversations and can retry temporary read failures on a later run. When enough conversations are available, it holds some back to compare simulated answers with what you actually said.

### Fictional example

Imagine a transcript contains three remarks.

- While testing an assistant, you say, “Try it on my meeting from today. Can it tell who ended up owning each action item?”
- A colleague says, “I usually check the price first.”
- A venue announcement says, “Please keep your belongings with you.”

The skill can record one **tentative** observation from your remark. You use a task that's already on your plate to test what a new tool can do. The other remarks belong to your colleague and the venue announcement. The skill looks for the same behavior in other situations before treating it as a consistent habit.

### Data and validation

Relevant transcripts are sent through Bee MCP into the current Codex chat for model analysis. The local state helper stores distilled observations, source IDs, confirmed corrections, and the profile text. Its default path is `~/Documents/Codex/bee-persona/state.json`. Source IDs and the profile still carry information about you, so keep the state file on your own device. The examples in this repository are fictional.

Incremental saves, repeat runs, retry behavior, and holdout isolation have been tested with synthetic data. Bee conversation listing and timestamped transcript retrieval were verified separately on a live account. The full profile-building workflow is still awaiting end-to-end validation on a live account.

See the [skill instructions](SKILL.md), [Bee retrieval notes](references/bee.md), and [state file reference](references/state.md) for implementation details.

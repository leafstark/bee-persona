# 增量状态

使用技能目录的 `scripts/persona_state.py`。默认状态位置为 `~/Documents/Codex/bee-persona/state.json`，所以新开聊天可以继续使用同一档案。用户指定其他档案路径时，在子命令前传 `--state PATH`。

```sh
python3 <skill-dir>/scripts/persona_state.py read
python3 <skill-dir>/scripts/persona_state.py profile
python3 <skill-dir>/scripts/persona_state.py commit --base-revision 0 < batch.json
```

`read` 返回状态快照，包含 `revision`、以 Bee 对话 ID 为键的 `sources`、`feedback` 和 `profile`。首次为 revision 0。默认跳过 `sources` 里已有的对话。对一个批次只提交一次，使用读取时的 revision。若有并发更新，重读状态并仅合并仍适用的观察。

提交 JSON 格式如下。示例中的标识和内容仅用于说明结构。

```json
{
  "sources": {
    "1234": {
      "date": "2026-12-03",
      "status": "used",
      "evidence": [
        {
          "utterance_ids": ["5678"],
          "kind": "style",
          "observation": "在工具演示时用一个自己的任务追问它能做到哪一步",
          "confidence": "supported"
        }
      ]
    },
    "1235": {"date": "2026-12-03", "status": "holdout"},
    "1236": {"date": "2026-12-03", "status": "excluded", "reason": "无法可靠区分本人和现场广播"}
  },
  "profile": "## 表达习惯\n- 在试工具的场景会用自己的任务追问能力范围。暂定。[Bee 1234 / 5678]\n\n## 决策方式\n目前缺少明确的选择和理由。"
}
```

- `kind` 取 `style` 或 `decision`。 `confidence` 取 `supported` 或 `tentative`，表示这条观察的证据强度。说话人归属仍不可靠的记录不写进 evidence。
- `profile` 是完整的最新分身档案 Markdown，涵盖有来源的表达习惯、决策规则和待验证观察。用 `[Bee 对话ID / 发言ID]` 标出证据。使用新证据时一并更新档案。单独新增反馈时可以只提交反馈和修订后的档案。
- `feedback` 为可选的新增反馈字符串数组。仅保留用户本人明确确认的归属、偏好和修正；反馈可直接成为规则依据，标为「本人确认」。用户要求重新归属或修订已有对话时传 `--revise`，并以修订后的完整条目替换旧条目。留出样本持续留出。
- 批次文件放在工作目录，提交后可删除。用户需要导出时，用 `profile` 将档案导出到其指定文件，无需复制状态文件。

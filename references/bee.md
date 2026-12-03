# Bee 列表读取

Bee 的列表可能把 `summary` 和 `short_summary` 一起返回。为避免泄漏留出答案，在支持 JavaScript 编排的 Codex 中通过工具包装调用，只输出分页和筛选需要的字段。

```javascript
const cursor = undefined; // 后续页使用上一页的 next_cursor。
const result = await tools.mcp__bee__bee_list_conversations({
  limit: 20,
  ...(cursor ? { cursor } : {}),
});
const raw = result.content?.find((part) => part.type === "text")?.text;
if (result.isError || !raw) throw new Error("Bee 对话列表读取失败");
const page = JSON.parse(raw);
if (!Array.isArray(page.conversations)) throw new Error("Bee 对话列表格式异常");
text({
  conversations: page.conversations.map(({ id, start_time, state }) => ({
    id,
    start_time,
    state,
  })),
  next_cursor: page.next_cursor,
});
```

直接调用列表会在上下文中显示摘要时，把已见过的候选视为已暴露资料，另选未暴露的资料做盲测。一个失败的分页、空转写或无法解析的工具响应不代表已读完。传输故障时可以跳过该段并报告；连续故障使本轮无法取得新样本时，保留现有档案并报告卡在哪一步。

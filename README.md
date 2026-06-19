# Learn From Session

将一次 AI 编程会话转化为交互式 HTML 学习工作簿，帮助用户掌握 Agent 的调试、设计、实现与验证方法，而不只拿到最终代码。

## 核心体验

- 从 Bug 修复、需求澄清、方案选择、功能实现、重构和 Review 中识别高价值学习事件。
- 还原“假设 → 检查 → 证据 → 更新”的问题解决过程。
- 区分会话证据、合理重建和事后改进建议，避免美化随机试错。
- 先让用户预测和作答，再渐进揭示专家路径。
- 立即生成可离线阅读的单文件 HTML，并支持复制回答回到 Agent 获取反馈。
- 只有用户产生理解或迁移证据后才提升掌握状态。

## 安装

仓库中的 `learn-from-session/` 是标准 Skill 目录。

### Codex

复制到用户级 Skill 目录：

```powershell
Copy-Item -Recurse -Force .\learn-from-session "$HOME\.agents\skills\learn-from-session"
```

也可以将它放入项目的 `.agents/skills/learn-from-session/`。

### Claude Code

复制到用户级 Skill 目录：

```powershell
Copy-Item -Recurse -Force .\learn-from-session "$HOME\.claude\skills\learn-from-session"
```

也可以将它放入项目的 `.claude/skills/learn-from-session/`。

## 使用

任务达到可复盘的里程碑后调用：

```text
$learn-from-session
```

在 Claude Code 中也可以使用：

```text
/learn-from-session
```

自然语言请求同样适用，例如“复盘这次 Bug 排查过程”。

Skill 默认把工作簿写入当前工作区的 `learning-reviews/`。初始工作簿会保持参考路径折叠，并将掌握状态限制为 `exposed`。

## 独立生成 HTML

渲染器只依赖 Python 标准库：

```powershell
python .\learn-from-session\scripts\render_workbook.py `
  .\tests\fixtures\debug-session.json `
  --output .\learning-reviews\debug-session.html
```

JSON 字段见 [`workbook-schema.md`](learn-from-session/references/workbook-schema.md)。

## 验证

```powershell
python -m unittest discover -s tests -v
python "$HOME\.codex\skills\.system\skill-creator\scripts\quick_validate.py" .\learn-from-session
```

产品设计和实施计划位于 [`docs/design`](docs/design/learn-from-session-design.md) 与 [`docs/plans`](docs/plans/2026-06-19-implementation-plan.md)。

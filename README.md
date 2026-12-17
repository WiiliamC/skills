# Codex Skills

## 文档改进

- [`improve-docs`](improve-docs/SKILL.md)：仅显式调用，通常用于开发收尾。根据当前对话和实际改动评审项目文档、各级 `AGENTS.md`、相关 skill，以及需要落盘的新契约或约定；按不更新的后果和修复紧迫性分为 P0–P3，待确认项另列。先展示有证据的发现和具体建议，单独调用时经批准后更新。worktree 验收通过后可直接同步本次文档，新增长期规则须单独确认，无必要更新时直接说明。调用示例：`使用 $improve-docs 评审本次开发需要更新或补充的文档和约定。`

## 提交技能

- [quick-commit](quick-commit/SKILL.md) 默认只提交本次任务的改动，保留无关改动及其暂存状态。可指定文件、功能、仅暂存或全部改动。范围不清时先集中询问。当前 agent 直接提交，不额外审查或测试。
- [review-and-commit](review-and-commit/SKILL.md) 默认审查全部未提交改动，工作区干净时审查当前分支。可指定范围和基线。主 agent 编排独立子代理审查和修复，复核通过后按已审查范围调用 quick-commit。提交前发现内容变化需重新审查，提交后发现未审查差异需报告并补审。

两者默认使用简洁的英文提交信息。除非用户或仓库另有规定，新增或修改的文件达到 1 MiB 时使用 Git LFS。正常执行 Git hooks 和签名，未经明确要求不 amend 或 push。

## 实现与权限

review-and-commit 需要独立子代理和可读取的 review-changes、simplify-changes、quick-commit。quick-commit 由当前 agent 直接执行 Git，无需额外的 Codex CLI 会话。Git 写入遵循当前环境的权限设置。

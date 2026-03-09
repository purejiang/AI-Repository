---
name: sdk-integration-sop
description: 通用第三方 Android SDK 接入标准流程技能。用于按 sop_checklist.md 落地依赖（本地/远程/仓库）、Manifest、资源/混淆、适配器代码，实现自检与可复现的编译验证；不包含 Fusion 聚合框架的专用约束与交付整理。
---

# SDK 接入标准流程（通用）

# 资源索引
- [SOP](references/integration_sop.md)：清单 → 实现 → 自检 → 编译验证

## 工作方式
1. 若用户已提供 `sop_checklist.md`：以清单为唯一施工依据（补充缺口必须注明来源）
2. 若未提供：先根据文档/Demo/SDK 包产出 `sop_checklist.md`，再进入实现
3. 完成改动后必须执行编译验证，并在输出里给出完整命令与摘要结论

## 强制门禁
- 未产出 `sop_checklist.md` 前，不开始编码与改动结论输出
- 未完成“编译验证通过”前，不输出“接入已完成”的结论

---
name: sdk-doc-demo-analysis
description: 面向第三方 Android SDK 的“文档 + Demo 预研分析”技能。用于在接入前解析文档/Demo/SDK 包，梳理本地与远程依赖、Gradle 仓库配置、Manifest 组件/权限、资源与占位符、核心调用链与回调，并产出可执行的 sop_checklist.md（后续交给接入流程技能按清单施工）。
---

# 文档与 Demo 预研分析（产出接入清单）

## 目标产出
必须产出并保存 `sop_checklist.md`，用于后续“SDK 接入标准流程”逐项落地。

## 输入材料（尽量一次性收齐）
- SDK 文档（PDF/网页/Word）
- 官方 Demo（源码或 apk + 反编译结果）
- SDK 包（aar/jar/so/资源包）
- 用户指定的 SDK 版本号（如有，原样使用）

## 分析方法（按顺序）
1. 从 Demo 反推“最小可跑通链路”：初始化 → 登录 → 支付 → 角色/事件上报 → 生命周期
2. 用文档补齐边界条件：参数含义、错误码、必传字段、默认值规则、兼容性要求
3. 用 SDK 包验证真实性：核对类名/包名/方法签名/资源文件是否与文档一致
4. 汇总冲突与风险：文档与 Demo 不一致处、缺失信息、需要用户确认的点

## `sop_checklist.md` 必备结构（模板）
```text
# <渠道名> SDK 接入清单

## 1. 依赖与构建
- 本地依赖（jar/aar/so/assets）：路径、用途、是否需要拆分/合并
- 远程依赖（group:name:version）：版本要求、冲突点、是否需要 exclude/force
- Gradle 仓库（repositories）：需要新增的 maven 地址、优先级、是否需要账号/镜像
- minSdk/targetSdk/compileSdk 与 AGP/Kotlin 版本要求（如有）

## 2. Manifest 与系统配置
- permissions
- activities/services/receivers/providers（含 exported、process、configChanges、theme 等关键属性）
- application/meta-data（是否需要资源引用与占位符）
- 是否要求自定义 Application / Splash Activity（如有，给出继承关系与入口跳转要求）

## 3. 资源与占位符
- res/assets/jniLibs 的新增与合并策略
- 需要占位符的 KEY 列表（${KEY}）与落点文件路径
- 资源命名冲突风险与规避策略

## 4. 接口映射（以 Demo 为准）
- init：调用时机、入参来源、回调、失败分支
- login：入参/回调/账号切换/登出处理
- pay：订单号/金额/商品ID/notify_url/角色信息字段映射与优先级
- role/event：字段清单与上报触发点
- lifecycle：需要接入的生命周期与对应 SDK 调用

## 5. 混淆与权限校验
- proguard 规则（原文/文件路径）
- 必要的运行时权限与动态申请策略（如有）

## 6. 验证与回归
- Demo 可复现步骤
- 接入后验证用例（成功/失败/取消/切后台/旋转/多 Activity）

## 7. 未决问题（需要用户确认）
- ...
```

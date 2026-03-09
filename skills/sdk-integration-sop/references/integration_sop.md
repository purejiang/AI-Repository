# SDK 接入标准流程 (SOP)

## 摘要
本文档是 Android SDK 接入的唯一权威指南。它规定了从预研分析到代码落地的完整作业流（Workflow）以及编码规范。所有接入工作必须严格遵循本 SOP 执行。

---

## 第一部分：标准作业流 (Standard Integration Workflow)
*接入过程必须严格遵循以下四个阶段，严禁跳步。*

### Phase 1: 分析与蓝图 (Analysis & Blueprinting)
**核心任务**: 在编写任何业务代码前，必须输出并保存 `sop_checklist.md`。

**Checklist 必须包含以下内容**:
1.  **环境配置 (Environment Setup)**:
    *   依赖梳理与接入（本地依赖 jar/aar + 远程依赖 coordinates + Gradle 仓库 repositories 配置）
    *   资源文件处理 (assets/res/jniLibs)
    *   混淆规则 (Proguard Rules)
2.  **清单文件配置 (Manifest Configuration)**:
    *   权限声明 (Permissions)
    *   Application 元数据 (Meta-data)
    *   Application 继承链 (Application Name)：若渠道SDK要求宿主Application继承其基类，需在渠道模块提供继承类并在渠道Manifest声明。
    *   组件注册 (Activity/Service/Provider)，关注 `configChanges`, `theme`, `exported` 等属性。
3.  **适配器实现规划 (Adapter Implementation Steps)**:
    *   **日志规划**: 确认 TAG 及关键打点位置。
    *   **接口映射**:
        *   Init: 调用时机、参数来源、回调处理。
        *   Login: 登录接口、参数封装 (`getLoginParam`) 逻辑。
        *   Pay: 支付接口、金额/SKU/订单号映射逻辑。
        *   Lifecycle: 必须覆盖的生命周期方法。

### Phase 2: 按图施工 (Execution)
**核心任务**: 读取 `sop_checklist.md`，逐项执行编码。
*   每完成一个大项，需进行自我确认。
*   输出中需标注引用来源（文档章节、Demo 文件路径与行号），例如 `Ref: Demo/MainActivity.java#L45`。

### Phase 3: 核对与自检 (Verification)
**核心任务**: 对照 Checklist 和 SOP 进行最终验收。
*   Manifest 权限是否完整？
*   是否严格遵循了 **日志与可观测性规范**？
*   是否通过了 **代码健壮性** 检查（空指针、弱引用）？
*   **生命周期完整性**: 是否实现了基类所有抽象生命周期方法？
*   **数据源准确性**: 是否核实了外部类的方法和返回类型（不凭经验臆测）？
*   将验收结果（checklist 完成情况、关键验证步骤与结论）提交用户确认。

### Phase 4: 编译验证 (Build Verification)
**核心任务**: 在项目真实构建方式下完成编译验证，并产出可复现的命令与结论。
*   执行编译检查：确认工程在当前集成状态下能正常编译。
*   编译命令以项目实际构建方式为准，并在结果中记录使用的命令与输出摘要。
*   若编译失败：根据编译日志定位问题并修复，重复编译检查直至通过。
*   将编译结论（成功/失败、关键报错与修复点）一并提交用户确认。

---

## 第二部分：通用接入规范 (General Integration Standards)
*适用于所有Android SDK集成的通用原则和最佳实践。*

### 1. 预集成分析
*   **Demo优先**: 除非指定，否则始终以渠道官方Demo为最高准则。文档与Demo冲突时，以Demo代码为准。
*   **依赖梳理**: 明确列出本地依赖（`.jar`/`.aar`/`libs`/`flatDir`）、远程依赖（group:name:version 等坐标与版本约束）、以及 Gradle 仓库配置（`repositories` 中的 maven 地址/优先级/镜像策略）；同时列出 `AndroidManifest.xml` 所需权限、组件。

### 2. 代码健壮性与防御性编程
*   **空指针防护**: 在调用任何回调接口或使用成员变量前，必须进行判空检查 (`if (listener != null)`).
*   **参数校验**: 解析JSON或Map参数时，使用 `has()` 或 `containsKey()` 检查键是否存在。
*   **默认值严谨性**: 
    *   **严禁随意默认**: 严禁使用未在文档中明确指出的默认值。
    *   **严格遵循文档**: 若文档要求空值传 "-1"，必须传 "-1"；若要求不传该字段，则不应添加到参数Map中。
*   **异常捕获**: 对可能抛出运行时异常的第三方API调用进行 `try-catch` 处理，防止Crash扩散。

### 3. 内存管理
*   **弱引用 (WeakReference)**: 对于需要被SDK回调长时间持有的 `Activity` 或 `Context` 引用，**必须**使用 `WeakReference` 包装。
    ```java
    private WeakReference<Activity> mActivityRef;
    // 在 init 或 login 中赋值
    mActivityRef = new WeakReference<>(activity);
    // 使用时
    Activity act = mActivityRef.get();
    if (act != null && !act.isFinishing()) { ... }
    ```
*   **资源释放**: 在 `onDestroy` 中显式调用SDK的销毁/清理方法，并将监听器置空。

### 4. 错误处理原则
*   **信息透传**: 优先透传第三方SDK返回的原始错误码和错误信息。
*   **兜底机制**: 仅在第三方未返回有效错误信息时，使用通用的默认错误码。

### 5. 资源冲突管理
*   **资源冲突**: 确保引入的SDK资源ID不与宿主工程冲突。建议为资源名添加 SDK 前缀。

### 6. 日志与可观测性规范 (Logging & Observability)
*   **统一 TAG**: 类首必须定义 `private static final String TAG = "[类名]";` (例如 `Sdkdapter`)。
*   **关键节点必打点**:
    *   **API 入口**: `init`, `login`, `pay` 等方法被调用时，必须使用 `Log.d` 打印入参。
    *   **SDK 回调**: 第三方 SDK 的 `onSuccess`, `onFailure` 回调必须使用 `Log.i` 或 `Log.e` 打印原始返回数据。
    *   **参数转换**: 参数组装方法，必须打印最终生成的 JSON 字符串。
*   **格式规范**: `Log.d(TAG, "[MethodName] State: [Start/Success/Fail] | Data: " + data);`
*   **拒绝静默失败**: 严禁吞掉异常。所有 `catch` 块必须包含 `Log.e` 打印堆栈。

---

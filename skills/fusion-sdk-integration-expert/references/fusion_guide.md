# Fusion SDK专用实现指南 (Fusion SDK Implementation Guide)
*针对 Fusion SDK 架构的特定实现要求。*

### 1. 配置 (Configuration)
*   **Properties文件**: 推荐使用 `assets/channel.properties` 存放渠道特定配置（如需运行时读取）。
*   **渠道资产配置**: 若渠道SDK使用 `assets/*.ini` 或类似文件（例如 `game_config.ini`）承载启动/域名/闪屏等配置，需随渠道模块一并交付，并确保其中引用的类全名与渠道代码、Manifest保持一致。
*   **Manifest参数**:
        *   **规范**: 若 Manifest 中需要动态参数，**必须**使用资源引用（如 `@string/app_id`）。
        *   **实现**: 在 `res/values/` 目录下创建 `<SDK标识>_params.xml` 文件（例如 `res/values/zhiquzkb_params.xml`），在其中定义对应的字符串资源。
        *   **打包处理**: 在最终提交的代码中，这些资源的值应修改为占位符格式 `${KEY}`（例如 `${ZHIQU_APP_ID}`），以便打包工具在构建时进行动态替换。
        *   **示例**:
            *   Manifest: `<meta-data android:name="app_id" android:value="@string/zhiqu_app_id" />`
            *   XML (开发时): `<string name="zhiqu_app_id">123456</string>`
            *   XML (提交时): `<string name="zhiqu_app_id">${ZHIQU_APP_ID}</string>`

### 2. 核心架构与继承
*   **基类继承**: 所有渠道接入类必须继承 `ThridPartyPlatform` 抽象类。
*   **类命名**: 格式为 `[ChannelName]SdkPlatform.java` (例如 `MaiyouzkbSdkPlatform.java`)。
*   **类所在的目录**：类所在的目录和包名必须为`com.leniu.sdk.platform`。

### 3. 功能模块实现

#### 3.0 Application 与闪屏 (Application & Splash)
*   **Application**: 若渠道SDK要求宿主Application继承其基类（如 `XXCommonApplication`），在渠道模块提供 `FusionApplication extends XXCommonApplication`，并在渠道 `AndroidManifest.xml` 的 `<application android:name="...">` 声明该类。
*   **闪屏**: 若渠道SDK要求提供“CP闪屏Activity”（如必须继承 `XXSplashActivity`），在渠道模块实现该Activity，并在闪屏结束回调里跳转聚合启动Activity（通常为 `com.leniu.activity.SplashActivity`）。

#### 3.1 初始化 (Initialization)
*   **成功回调**: 渠道SDK初始化成功后，**必须**调用聚合SDK提供的成功回调。
    ```java
    if (mOnInitListener != null) {
        mOnInitListener.onSuccess();
    }
    ```
*   **失败回调**: 必须在渠道SDK初始化失败的回调中，通知聚合SDK。
    ```java
    if (mOnInitListener != null) {
        mOnInitListener.onFailure(SDKErrorCode.THIRD_INIT_FAIL, "Init Failure");
    }
    ```
*   **监听器注册时机**: 若SDK要求注册全局监听器（如登出、切换账号），通常应在 **初始化** 或 **登录成功** 后立即注册，**切勿**仅在 `logout()` 方法中注册。

#### 3.2 登录 (Login)
*   **方法调用**: 渠道SDK登录成功后，**必须**调用聚合SDK提供的 `doFusionSdkLogin()` 方法，而不是直接回调监听器。
    *   `doFusionSdkLogin(Activity activity, String ...params)`
*   **参数封装 (`getLoginParam`)**:
    *   **必须重写** `getLoginParam` 方法，将 `doFusionSdkLogin` 传入的参数封装为服务端要求的 `JSONObject` 格式。
    *   ```java
        @Override
        protected JSONObject getLoginParam(String... params) throws JSONException {
            JSONObject jsonObject = new JSONObject();
            // params 对应 doFusionSdkLogin 传入参数的顺序
            jsonObject.put("token", params[0]);
            // jsonObject.put("uid", params[1]);
            return jsonObject;
        }
        ```
*   **回调处理**: 仅在渠道SDK明确返回登录失败时，调用 `CallbackHandler.onLoginFailure()`。

#### 3.3 支付 (Pay)
*   **参数获取与优先级**:
    *   **优先级原则**: `ThridPartyPlatform` 常量 (JSON) > `Config` (JSON) > 缓存的 `GameRoleBean` > 渠道文档默认值。
    *   **直接解析**: 直接操作 `JsonObject` 获取参数。
    *   **缓存回退**: 若支付参数中缺失角色信息（如 `roleId`, `serverId`），应优先使用 `setRoleData` 阶段缓存的 `mGameRoleBean` 数据。
    *   **默认值规范**: 
        *   严禁使用硬编码的 "1" 或 "unknown" 等无意义值。
        *   **必须查阅渠道文档**：若文档指定默认值为 "-1"，则必须使用 "-1"。
*   **商品ID (SKU)**:
    *   固定从 `ThridPartyPlatform.CONFIG` 获取 `sku` 字段。
    *   **空值处理**: 若配置中无 SKU，需根据渠道文档决定是传空字符串 `""` 还是 **不传递该Key**。
*   **通知地址 (Notify URL)**:
    *   必须使用 `ThridPartyPlatform.NOTIFY_URL` ("notify_url") 作为Key从 外层 `JsonObject` (`order_id`同级) 中获取，而不是 `config`。
*   **成功回调**: 支付成功时，必须传递 `PayResult` 对象，可以不设置参数：
    ```java
    PayResult result = new PayResult();
    mOnChargeListener.onSuccess(result);
    ```
*   **失败回调**: 使用 `SDKErrorCode` 定义的错误码（如 `SDKErrorCode.THIRD_PAY_ERROR`），优先附带渠道返回的错误描述。

#### 2.4 退出 (Exit)
*   **监听器管理**:
    *   **必须**将 `exit` 方法传入的 `onExitListener` 赋值给类成员变量（如 `mOnExitListener`）。
*   **逻辑区分**:
    *   **无UI退出**: 若渠道SDK无退出确认框（直接退出或仅回调），调用 `onExitListener.onGameExit()`。
    *   **有UI退出**: 若渠道SDK提供退出确认框，且用户点击了“确认退出”，调用 `onExitListener.onChannelExit()`。

#### 3.5 角色上报 (Role Data)
*   **方法签名**: `public void setRoleData(Context context, GameRoleBean gameRoleBean)`。
    *   **类型安全**: 若必须使用 `Activity`，请先进行 `instanceof` 检查和类型转换。
*   **数据源**: 使用 `GameRoleBean` 对象获取角色数据。
*   **类型区分**: 根据 `gameRoleBean.getType()` 区分上报场景（如 `1`:创建, `2`:升级, `3`:登录/进入游戏），适配渠道SDK的不同接口。
*   **字段完整性**: 确保映射所有可用字段（如 `Balance`, `PartyName`, `Power`, `Vip`, `Level` 等），注意 `GameRoleBean` 的Getter方法名可能为小写（如 `getRoleid()`, `getRolename()`）。
*   **父类调用**: 除非基类有明确的通用业务逻辑需要继承，否则建议直接实现渠道特定的上报逻辑，**不强制**调用 `super.setRoleData`。

### 4. 生命周期扩展
*   **完整实现**: 必须重写 `ThridPartyPlatform` 中定义的所有抽象生命周期方法（包括 `onCreate`, `onStart`, `onResume`, `onPause`, `onStop`, `onRestart`, `onNewIntent`, `onActivityResult`），即使方法体为空，以符合框架继承规范。
*   **悬浮窗管理**: 对于要求管理悬浮窗的渠道，通常在 `onResume` 中显示，`onStop` 中隐藏。
*   **资源回收**: 在 `onDestroy` 中调用渠道的 `recycle` 或 `destroy` 方法。

# SDK 接入文件整理流程 (自动化脚本)

## 1. 简介
本流程描述如何使用 [整理脚本](../scripts/organize_sdk_files.py)，将开发完成的渠道 SDK 模块自动整理为聚合 SDK 所需的标准目录结构。

前置条件：渠道接入改动已完成，编译验证通过，且进入交付阶段（用户要求整理/交付/产物）。

## 2. 脚本功能
脚本会自动执行以下任务：
1.  **提取平台代码**：将 `com.leniu.sdk.platform` 包下的代码移动到指定位置，并自动修正 `PlatformCreater.java`。
2.  **构建库项目**：将除平台代码外的业务代码、资源文件、依赖库、Manifest 和 Gradle 配置打包成独立的库项目结构。
3.  **生成配置**：生成聚合 SDK 所需的 JSON 配置文件。

## 3. 使用方法

### 3.1 运行命令
在项目根目录下，使用 Python 运行脚本：

```bash
python <脚本路径> <Module路径> <SDK标识> <SDK版本>
```

### 3.2 参数说明
| 参数 | 说明 | 示例 |
| :--- | :--- | :--- |
| `<Module路径>` | 渠道 SDK 模块的路径（相对或绝对） | `channels/yiyuan` |
| `<SDK标识>` | 渠道的唯一标识（用于命名目录和类） | `yiyuan` |
| `<SDK版本>` | SDK 的版本号 | `1.0.0` |

### 3.3 示例
```bash
python scripts/organize_sdk_files.py channels/yiyuan yiyuan 1.0.0
```

## 4. 输出产物结构

脚本运行成功后，将在 `<Module路径>/bin` 目录下生成以下结构：

```text
<Module路径>/bin/
├── channel_platform/                 # [1] 渠道平台代码
│   └── <SDK标识>/
│       └── <SDK版本>/
│           └── src/                  # 直接包含 Java 文件，无包名目录
│               ├── PlatformCreater.java  (已自动修正返回值)
│               └── <SDK标识>SdkPlatform.java
│
├── lib_projects/                     # [2] SDK 库项目
│   └── <SDK标识>Sdk_Lib/
│       └── <SDK版本>/
│           ├── src/                  # 业务 Java 代码 (已排除 platform)
│           ├── libs/                 # jar/aar 依赖
│           ├── assets/               # 资源文件
│           ├── res/                  # UI 资源 (可包含 <SDK标识>_params.xml)
│           ├── AndroidManifest.xml   # 从 main 目录复制
│           └── gradle_build_channel.gradle  # 原 build.gradle 重命名
│
└── channel_config/                   # [3] 配置文件
    └── <SDK标识>.json
```

## 5. 关键逻辑说明

### PlatformCreater 自动修正
脚本会自动检查生成的 `PlatformCreater.java`。如果存在，会将其 `createPlatform()` 方法的返回值修改为当前渠道的 Platform 类。

**修改前 (示例)**:
```java
public static ThridPartyPlatform createPlatform() {
    return new TouTiaoLogPlatform();
}
```

**修改后 (示例 - yiyuan)**:
```java
public static ThridPartyPlatform createPlatform() {
    return new YiyuanSdkPlatform();
}
```

### 配置文件内容
生成的 JSON 配置文件 (`channel_config/<SDK标识>.json`) 格式如下。脚本会扫描输出目录中的 `AndroidManifest.xml`、`res/**`、`assets/**`，如果发现 `${KEY}` 形式的占位符，会将对应文件路径写入 `placeholder` 列表中（便于后续打包工具做动态替换）。

```json
{
  "lib": {
    "official": "LeNiuSdkOffical",
    "sdk": "<SDK标识>Sdk_Lib"
  },
  "config": {},
  "placeholder": [
    "<SDK标识>Sdk_Lib/res/values/<SDK标识>_params.xml"
  ]
}
```

## 6. 常见问题
*   **PlatformCreater 未修改**：请确保源目录 `com/leniu/sdk/platform` 下存在 `PlatformCreater.java` 文件。
*   **路径错误**：请确保 `<Module路径>` 指向的是包含 `src`, `libs`, `build.gradle` 的模块根目录。

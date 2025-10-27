# 🚀 快速开始

## 📌 当前状态

✅ **项目已完成**：完整的 Android 双屏显示应用源代码
❌ **APK 未生成**：需要 Android SDK 才能构建 APK 文件

---

## 🎯 两种使用方式

### 方式 1️⃣：获取 APK 文件（推荐给用户）

如果您只是想**使用**这个应用，需要先构建 APK：

#### 选项 A：自己构建（需要 Android 开发环境）

```bash
# 1. 安装 Android SDK（参考 HOW_TO_BUILD_AND_RUN.md）
# 2. 配置 SDK 路径
echo "sdk.dir=/path/to/android-sdk" > local.properties

# 3. 运行构建脚本
./build.sh

# 4. APK 文件将生成在：
# app/build/outputs/apk/debug/app-debug.apk
```

#### 选项 B：使用 GitHub Actions 在线构建（无需本地环境）

1. 将代码推送到 GitHub
2. 配置 GitHub Actions（见 HOW_TO_BUILD_AND_RUN.md）
3. 从 Actions 标签下载构建的 APK

#### 选项 C：寻求开发者帮助

将此项目提供给 Android 开发者，他们可以快速构建 APK。

---

### 方式 2️⃣：开发和修改（推荐给开发者）

如果您是开发者，想**修改**或**学习**代码：

```bash
# 1. 使用 Android Studio 打开项目
# File → Open → 选择项目根目录

# 2. Android Studio 会自动：
#    - 下载依赖
#    - 同步 Gradle
#    - 准备开发环境

# 3. 点击"Run"按钮即可构建并运行
```

---

## 📦 APK 文件说明

### APK 在哪里？

**简短回答**：还没有生成，需要先构建。

**详细说明**：

1. **源代码 ≠ APK**
   - 此仓库包含的是源代码（Java、XML、配置文件）
   - APK 是编译后的可执行文件
   - 就像 C++ 源代码需要编译成 .exe 一样

2. **为什么不直接提供 APK？**
   - 安全性：预构建 APK 可能有安全风险
   - 透明性：用户可以审查源代码
   - 灵活性：可以根据需要修改代码
   - 版本控制：APK 文件不适合放在 Git 中

3. **生成 APK 的位置**
   ```
   构建前：app/build/ 目录不存在
   构建后：app/build/outputs/apk/debug/app-debug.apk
   ```

---

## 🛠️ 构建 APK 的最简方式

### 前提条件检查

```bash
# 检查 Java（应该已安装）
java -version
# ✅ 如果显示版本号，则已安装

# 检查 Android SDK（可能未安装）
echo $ANDROID_HOME
# ❌ 如果为空，需要安装
```

### 安装 Android SDK（最简单方法）

1. **下载 Android Studio**
   - 访问：https://developer.android.com/studio
   - 下载并安装

2. **打开 SDK Manager**
   - 启动 Android Studio
   - 点击 Tools → SDK Manager
   - 安装：
     * ✅ Android SDK Platform 25
     * ✅ Android SDK Build-Tools 25.0.3

3. **记录 SDK 路径**
   - SDK 路径通常是：
     * Linux: `~/Android/Sdk`
     * macOS: `~/Library/Android/sdk`
     * Windows: `C:\Users\你的用户名\AppData\Local\Android\Sdk`

4. **配置项目**
   ```bash
   cd /home/engine/project
   
   # 创建 local.properties
   echo "sdk.dir=/home/你的用户名/Android/Sdk" > local.properties
   ```

5. **构建 APK**
   ```bash
   ./build.sh
   
   # 或直接使用 Gradle
   ./gradlew assembleDebug
   ```

6. **获取 APK**
   ```bash
   # APK 文件在这里
   ls -lh app/build/outputs/apk/debug/app-debug.apk
   
   # 复制到当前目录
   cp app/build/outputs/apk/debug/app-debug.apk ./
   ```

---

## 📱 运行应用的步骤

### 1. 构建 APK（见上方说明）

### 2. 安装到 Android 设备

**方法 A：使用 USB 连接**

```bash
# 1. 在手机上启用"开发者选项"和"USB 调试"
# 2. 用 USB 线连接手机和电脑
# 3. 运行命令
adb devices  # 确认设备已连接
adb install app/build/outputs/apk/debug/app-debug.apk
```

**方法 B：手动安装**

```bash
# 1. 将 APK 复制到手机
# 2. 在手机上打开文件管理器
# 3. 找到 APK 文件并点击安装
```

### 3. 运行应用

1. 在手机上找到"双屏播放器"应用
2. 首次启动会请求存储权限，点击"允许"
3. 添加视频或图片到播放列表
4. 连接外接显示器（HDMI/无线投屏）
5. 应用会自动检测副屏并开始双屏播放

---

## 🎬 演示视频（构建过程）

如果您想直观了解构建过程，可以参考以下步骤的演示：

```bash
# 完整构建流程
./build.sh

# 预期输出：
# ✅ Java 版本: openjdk version "17.0.16"
# ✅ Android SDK: /path/to/android-sdk
# 🧹 清理旧构建...
# 🔨 开始构建 Debug APK...
# ...（Gradle 构建日志）...
# ✅ 构建成功！
# 📦 APK 文件: app/build/outputs/apk/debug/app-debug.apk
```

---

## 📚 文档导航

- **[HOW_TO_BUILD_AND_RUN.md](HOW_TO_BUILD_AND_RUN.md)** ⭐ - **详细构建说明**（推荐阅读）
- [README.md](README.md) - 项目功能介绍
- [BUILD_INSTRUCTIONS.md](BUILD_INSTRUCTIONS.md) - 详细技术文档
- [VERIFICATION_CHECKLIST.md](VERIFICATION_CHECKLIST.md) - 功能验收清单
- [CHANGELOG.md](CHANGELOG.md) - 版本更新日志

---

## ❓ 常见问题

### Q1: 为什么没有 APK 文件？
**A**: 这是源代码项目，需要编译才能生成 APK。就像买了食材（源代码），还需要烹饪（编译）才能吃（运行）。

### Q2: 我不是开发者，怎么办？
**A**: 
- 选项 1：使用 GitHub Actions 在线构建（无需本地环境）
- 选项 2：请有 Android 开发环境的朋友帮忙构建
- 选项 3：发布到 GitHub，等待其他开发者贡献预构建版本

### Q3: 构建需要多长时间？
**A**: 
- 首次构建：5-10 分钟（需要下载依赖）
- 后续构建：1-2 分钟

### Q4: 构建失败怎么办？
**A**: 
1. 检查 Android SDK 是否正确安装
2. 检查 `local.properties` 配置
3. 查看错误日志：`./gradlew assembleDebug --info`
4. 参考 HOW_TO_BUILD_AND_RUN.md 的故障排除部分

### Q5: 可以在 Windows 上构建吗？
**A**: 可以！使用 `gradlew.bat` 代替 `./gradlew`：
```cmd
gradlew.bat assembleDebug
```

---

## 🎯 总结

### 对于普通用户
1. ✅ 项目代码完整
2. ❌ 需要构建才能生成 APK
3. 📖 查看 **HOW_TO_BUILD_AND_RUN.md** 获取详细步骤

### 对于开发者
1. ✅ 代码完整，可以直接开发
2. ✅ 使用 Android Studio 打开即可
3. ✅ 所有依赖都已配置好

---

## 🚀 一键命令（需要 Android SDK）

如果您已经安装了 Android SDK：

```bash
# 设置 SDK 路径（替换为您的实际路径）
echo "sdk.dir=$HOME/Android/Sdk" > local.properties

# 构建
./build.sh

# 安装到设备
adb install app/build/outputs/apk/debug/app-debug.apk

# 完成！
```

---

**需要帮助？** 查看 [HOW_TO_BUILD_AND_RUN.md](HOW_TO_BUILD_AND_RUN.md) 获取完整指南！

# 📱 如何获取 APK 文件

## ⚡ 快速回答

**APK 文件还没有生成**，需要先构建。构建后的位置：
```
app/build/outputs/apk/debug/app-debug.apk
```

---

## 🎯 三种获取方式

### 1️⃣ 最简单：GitHub Actions 在线构建（推荐）✨

**优点**：无需安装任何开发工具，GitHub 自动构建

**步骤**：
1. 将代码推送到 GitHub
2. 添加以下文件 `.github/workflows/android.yml`：

```yaml
name: Build APK

on:
  push:
    branches: [ main, feature-android-dual-screen-presentation-api25 ]

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - uses: actions/setup-java@v3
      with:
        java-version: '8'
        distribution: 'temurin'
    - uses: android-actions/setup-android@v2
    - run: chmod +x gradlew
    - run: ./gradlew assembleDebug
    - uses: actions/upload-artifact@v3
      with:
        name: app-debug
        path: app/build/outputs/apk/debug/app-debug.apk
```

3. 推送代码，GitHub 自动构建
4. 在 Actions 页面下载 APK

---

### 2️⃣ 本地构建（需要 Android SDK）

**前提条件**：
- ✅ Java JDK（已安装）
- ❌ Android SDK（需要安装）

**步骤**：

```bash
# 1. 下载并安装 Android Studio
# https://developer.android.com/studio

# 2. 在 Android Studio 的 SDK Manager 中安装：
#    - Android SDK Platform 25
#    - Android SDK Build-Tools 25.0.3

# 3. 配置 SDK 路径
cd /home/engine/project
echo "sdk.dir=$HOME/Android/Sdk" > local.properties

# 4. 构建 APK
./build.sh

# 5. APK 生成在
# app/build/outputs/apk/debug/app-debug.apk
```

---

### 3️⃣ 请朋友帮忙（如果您不是开发者）

将项目文件夹发给有 Android 开发环境的朋友：

```bash
# 他们只需运行
./build.sh

# 或
./gradlew assembleDebug

# APK 就会生成
```

---

## 📏 APK 大小预估

- Debug 版本：约 12-18 MB
- Release 版本：约 8-12 MB

---

## 🚀 构建时间

- 首次构建：5-10 分钟（下载依赖）
- 后续构建：1-2 分钟

---

## 📱 安装 APK

构建完成后：

### 方法 A：ADB 安装（电脑连接手机）
```bash
adb install app/build/outputs/apk/debug/app-debug.apk
```

### 方法 B：手动安装
1. 将 APK 复制到手机
2. 打开文件管理器
3. 点击 APK 安装

---

## 🎮 运行应用

1. 打开"双屏播放器"
2. 授予存储权限
3. 添加媒体文件
4. 连接外接显示器（HDMI/无线投屏）
5. 开始双屏播放！

---

## 📚 更多信息

- **[QUICK_START.md](QUICK_START.md)** - 快速开始
- **[HOW_TO_BUILD_AND_RUN.md](HOW_TO_BUILD_AND_RUN.md)** - 详细教程
- **[使用说明.txt](使用说明.txt)** - 中文说明

---

## ❓ 为什么没有预构建的 APK？

1. **安全性**：预构建 APK 可能有风险
2. **透明性**：从源码构建更可信
3. **灵活性**：可以修改后重新构建
4. **体积**：APK 不适合放在 Git 仓库

---

## 🆘 遇到问题？

查看 [HOW_TO_BUILD_AND_RUN.md](HOW_TO_BUILD_AND_RUN.md) 的故障排除部分。

---

**提示**：如果您不熟悉 Android 开发，强烈推荐使用 **GitHub Actions** 方式！

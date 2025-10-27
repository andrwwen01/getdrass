# 如何构建和运行 APK

## 📱 快速说明

此项目是一个完整的 Android 应用源代码，**需要 Android 开发环境才能构建成 APK 文件**。

### APK 文件位置

APK 文件在构建后会生成在以下位置：
- **Debug 版本**: `app/build/outputs/apk/debug/app-debug.apk`
- **Release 版本**: `app/build/outputs/apk/release/app-release.apk`

---

## 🚀 方法一：在本地环境构建（推荐）

### 前提条件
1. ✅ **Java JDK 8 或更高版本** - 已安装
2. ❌ **Android SDK (API Level 25)** - 需要安装
3. ✅ **Gradle** - 项目已包含 Gradle Wrapper

### 步骤

#### 1. 安装 Android SDK

**选项 A：使用 Android Studio（最简单）**

```bash
# 1. 下载 Android Studio
# 访问: https://developer.android.com/studio

# 2. 安装并启动 Android Studio

# 3. 打开 SDK Manager (Tools → SDK Manager)

# 4. 安装以下组件：
#    - Android SDK Platform 25
#    - Android SDK Build-Tools 25.0.3
#    - Android SDK Platform-Tools
```

**选项 B：只安装命令行工具**

```bash
# 1. 下载 Android Command Line Tools
wget https://dl.google.com/android/repository/commandlinetools-linux-9477386_latest.zip

# 2. 解压
mkdir -p ~/android-sdk/cmdline-tools
unzip commandlinetools-linux-9477386_latest.zip -d ~/android-sdk/cmdline-tools
mv ~/android-sdk/cmdline-tools/cmdline-tools ~/android-sdk/cmdline-tools/latest

# 3. 安装 SDK
~/android-sdk/cmdline-tools/latest/bin/sdkmanager "platform-tools" "platforms;android-25" "build-tools;25.0.3"

# 4. 设置环境变量
export ANDROID_HOME=~/android-sdk
export PATH=$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH
```

#### 2. 配置项目

```bash
cd /home/engine/project

# 复制并编辑 local.properties
cp local.properties.sample local.properties

# 编辑 local.properties，设置 SDK 路径
# 例如：sdk.dir=/home/username/android-sdk
nano local.properties
```

#### 3. 构建 APK

```bash
# 构建 Debug 版本（用于测试）
./gradlew assembleDebug

# 或构建 Release 版本（用于发布）
./gradlew assembleRelease

# 构建成功后，APK 文件位于：
# app/build/outputs/apk/debug/app-debug.apk
# app/build/outputs/apk/release/app-release.apk
```

#### 4. 安装到设备

**方法 A：使用 Gradle**
```bash
./gradlew installDebug
```

**方法 B：使用 ADB**
```bash
# 连接 Android 设备（启用 USB 调试）
adb devices

# 安装 APK
adb install app/build/outputs/apk/debug/app-debug.apk
```

**方法 C：手动安装**
```bash
# 将 APK 文件复制到手机
# 在手机上打开文件管理器，点击 APK 文件安装
```

---

## 🌐 方法二：使用在线构建服务

如果您没有本地 Android 开发环境，可以使用以下在线服务：

### GitHub Actions（推荐）

1. **推送代码到 GitHub**
```bash
# 如果还没有推送到 GitHub
git remote add origin https://github.com/您的用户名/DualScreenPlayer.git
git push -u origin feature-android-dual-screen-presentation-api25
```

2. **创建 GitHub Actions 工作流**

在项目根目录创建 `.github/workflows/android.yml`：

```yaml
name: Android CI

on:
  push:
    branches: [ main, feature-android-dual-screen-presentation-api25 ]
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Set up JDK 8
      uses: actions/setup-java@v3
      with:
        java-version: '8'
        distribution: 'temurin'
    
    - name: Setup Android SDK
      uses: android-actions/setup-android@v2
      
    - name: Grant execute permission for gradlew
      run: chmod +x gradlew
      
    - name: Build Debug APK
      run: ./gradlew assembleDebug
      
    - name: Upload APK
      uses: actions/upload-artifact@v3
      with:
        name: app-debug
        path: app/build/outputs/apk/debug/app-debug.apk
```

3. **下载构建的 APK**
   - 访问 GitHub 仓库的 Actions 标签
   - 点击最新的构建
   - 下载 Artifacts 中的 APK

---

## 💻 方法三：使用 Docker 构建

创建一个 Dockerfile：

```dockerfile
FROM ubuntu:20.04

# 安装依赖
RUN apt-get update && apt-get install -y \
    openjdk-8-jdk \
    wget \
    unzip \
    git

# 安装 Android SDK
ENV ANDROID_HOME=/opt/android-sdk
RUN mkdir -p ${ANDROID_HOME}/cmdline-tools && \
    wget https://dl.google.com/android/repository/commandlinetools-linux-9477386_latest.zip && \
    unzip commandlinetools-linux-9477386_latest.zip -d ${ANDROID_HOME}/cmdline-tools && \
    mv ${ANDROID_HOME}/cmdline-tools/cmdline-tools ${ANDROID_HOME}/cmdline-tools/latest

ENV PATH=${ANDROID_HOME}/cmdline-tools/latest/bin:${ANDROID_HOME}/platform-tools:$PATH

# 安装 Android SDK 组件
RUN yes | sdkmanager --licenses && \
    sdkmanager "platform-tools" "platforms;android-25" "build-tools;25.0.3"

# 设置工作目录
WORKDIR /app

# 复制项目文件
COPY . .

# 构建 APK
RUN ./gradlew assembleDebug

# APK 输出位置
RUN cp app/build/outputs/apk/debug/app-debug.apk /app-debug.apk
```

使用方法：
```bash
# 构建 Docker 镜像
docker build -t dualscreen-builder .

# 从容器中复制 APK
docker create --name temp-container dualscreen-builder
docker cp temp-container:/app-debug.apk ./app-debug.apk
docker rm temp-container

# APK 文件现在在当前目录
ls -lh app-debug.apk
```

---

## 📦 预构建 APK 说明

由于构建环境限制，此仓库**不包含**预构建的 APK 文件。

### 为什么？
1. **安全性**：预构建的 APK 可能包含安全风险
2. **版本控制**：APK 文件是二进制文件，不适合 Git 管理
3. **大小**：APK 文件会增加仓库大小
4. **透明性**：从源代码构建确保代码透明

### 获取 APK 的方式
1. ✅ **推荐**：按照上述步骤自行构建
2. ✅ 使用 GitHub Actions 自动构建
3. ✅ 使用 Docker 容器构建
4. ❌ **不推荐**：下载第三方预构建的 APK

---

## 🔍 验证构建成功

构建完成后，您应该看到：

```bash
BUILD SUCCESSFUL in Xs

# 检查 APK 文件
ls -lh app/build/outputs/apk/debug/app-debug.apk
# 输出类似：
# -rw-r--r-- 1 user user 15M Oct 27 14:00 app-debug.apk
```

---

## 🐛 常见问题

### 问题 1: "SDK location not found"
**解决方案**：
```bash
# 创建或编辑 local.properties
echo "sdk.dir=/path/to/your/android-sdk" > local.properties
```

### 问题 2: "Failed to find Build Tools revision 25.0.3"
**解决方案**：
```bash
# 使用 SDK Manager 安装
sdkmanager "build-tools;25.0.3"
```

### 问题 3: "Execution failed for task ':app:processDebugResources'"
**解决方案**：
```bash
# 清理并重新构建
./gradlew clean
./gradlew assembleDebug
```

### 问题 4: OutOfMemoryError
**解决方案**：
```bash
# 编辑 gradle.properties，增加内存
echo "org.gradle.jvmargs=-Xmx4096m" >> gradle.properties
```

---

## 📱 运行应用

### 在真实设备上运行

1. **启用开发者选项**
   - 设置 → 关于手机 → 连续点击"版本号" 7 次

2. **启用 USB 调试**
   - 设置 → 开发者选项 → USB 调试（开启）

3. **连接设备并安装**
   ```bash
   adb devices
   adb install app/build/outputs/apk/debug/app-debug.apk
   ```

4. **授予权限**
   - 首次启动时授予存储权限

5. **连接副屏**
   - 使用 HDMI、MHL 或无线投屏连接外接显示器
   - 应用会自动检测并启用双屏显示

### 在模拟器上运行

⚠️ **注意**：双屏功能需要外接显示器，在标准 Android 模拟器上可能无法完全测试。

```bash
# 创建 AVD（Android Virtual Device）
avdmanager create avd -n test_device -k "system-images;android-25;google_apis;x86"

# 启动模拟器
emulator -avd test_device

# 安装 APK
adb install app/build/outputs/apk/debug/app-debug.apk
```

---

## 📊 构建统计

- **项目类型**: Android Application
- **最小 SDK**: API 25 (Android 7.1.2)
- **目标 SDK**: API 25
- **语言**: Java 8
- **代码行数**: ~1,236 行
- **预计 APK 大小**: ~12-18 MB (Debug), ~8-12 MB (Release)

---

## 🔗 相关资源

- [BUILD_INSTRUCTIONS.md](BUILD_INSTRUCTIONS.md) - 详细构建说明
- [README.md](README.md) - 项目说明
- [VERIFICATION_CHECKLIST.md](VERIFICATION_CHECKLIST.md) - 验收清单
- [Android Developer Guide](https://developer.android.com/guide)

---

## 💡 快速命令参考

```bash
# 清理项目
./gradlew clean

# 构建 Debug APK
./gradlew assembleDebug

# 构建 Release APK
./gradlew assembleRelease

# 安装到设备
./gradlew installDebug

# 卸载应用
adb uninstall com.dualscreen.player

# 查看日志
adb logcat | grep DualScreen

# 检查 APK 信息
aapt dump badging app/build/outputs/apk/debug/app-debug.apk
```

---

## ⚡ 一键构建脚本（需要 Android SDK）

创建 `build.sh`：

```bash
#!/bin/bash

echo "🚀 开始构建 Android 双屏播放器..."

# 检查 Android SDK
if [ -z "$ANDROID_HOME" ]; then
    echo "❌ 错误: ANDROID_HOME 未设置"
    echo "请设置 Android SDK 路径："
    echo "export ANDROID_HOME=/path/to/android-sdk"
    exit 1
fi

# 检查 local.properties
if [ ! -f "local.properties" ]; then
    echo "📝 创建 local.properties..."
    echo "sdk.dir=$ANDROID_HOME" > local.properties
fi

# 清理旧构建
echo "🧹 清理旧构建..."
./gradlew clean

# 构建 Debug APK
echo "🔨 构建 Debug APK..."
./gradlew assembleDebug

if [ $? -eq 0 ]; then
    echo "✅ 构建成功！"
    echo "📦 APK 位置: app/build/outputs/apk/debug/app-debug.apk"
    ls -lh app/build/outputs/apk/debug/app-debug.apk
else
    echo "❌ 构建失败"
    exit 1
fi
```

使用方法：
```bash
chmod +x build.sh
./build.sh
```

---

## 📞 需要帮助？

如果在构建过程中遇到问题：

1. 查看 [BUILD_INSTRUCTIONS.md](BUILD_INSTRUCTIONS.md) 中的详细说明
2. 检查 Android SDK 是否正确安装
3. 确认 `local.properties` 配置正确
4. 查看构建日志获取详细错误信息：`./gradlew assembleDebug --info`

---

**最后更新**: 2024-10-27

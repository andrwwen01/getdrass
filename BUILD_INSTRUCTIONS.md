# 构建说明 / Build Instructions

本文档提供详细的构建和打包说明。

## 环境准备

### 1. 安装 Java Development Kit (JDK)

#### Windows
1. 下载 [Oracle JDK 8](https://www.oracle.com/java/technologies/javase/javase-jdk8-downloads.html) 或 [OpenJDK 8](https://adoptopenjdk.net/)
2. 运行安装程序
3. 配置环境变量：
   - 添加 `JAVA_HOME` 指向 JDK 安装目录
   - 将 `%JAVA_HOME%\bin` 添加到 `PATH`

#### macOS
```bash
# 使用 Homebrew
brew install openjdk@8

# 或下载安装包
# https://www.oracle.com/java/technologies/javase/javase-jdk8-downloads.html
```

#### Linux
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install openjdk-8-jdk

# CentOS/RHEL
sudo yum install java-1.8.0-openjdk-devel

# Arch Linux
sudo pacman -S jdk8-openjdk
```

验证安装：
```bash
java -version
javac -version
```

### 2. 安装 Android SDK

#### 方法一：使用 Android Studio（推荐）
1. 下载并安装 [Android Studio](https://developer.android.com/studio)
2. 启动 Android Studio
3. 打开 SDK Manager（Tools → SDK Manager）
4. 安装以下组件：
   - Android SDK Platform 25
   - Android SDK Build-Tools 25.0.3
   - Android SDK Platform-Tools
   - Android SDK Tools

SDK 默认安装路径：
- **Windows**: `C:\Users\<username>\AppData\Local\Android\Sdk`
- **macOS**: `/Users/<username>/Library/Android/sdk`
- **Linux**: `/home/<username>/Android/Sdk`

#### 方法二：使用命令行工具
1. 下载 [Android Command Line Tools](https://developer.android.com/studio#command-tools)
2. 解压到目标目录（例如：`/opt/android-sdk`）
3. 使用 sdkmanager 安装所需组件：

```bash
cd /opt/android-sdk/cmdline-tools/bin
./sdkmanager "platform-tools" "platforms;android-25" "build-tools;25.0.3"
```

### 3. 配置项目

1. 克隆或下载项目：
```bash
git clone <repository-url>
cd DualScreenPlayer
```

2. 创建 `local.properties` 文件：
```bash
# 复制示例文件
cp local.properties.sample local.properties

# 编辑文件，设置 SDK 路径
# Windows 示例：
sdk.dir=C:\\Users\\YourUsername\\AppData\\Local\\Android\\Sdk

# macOS/Linux 示例：
sdk.dir=/Users/YourUsername/Library/Android/sdk
```

3. 验证 Gradle Wrapper（项目已包含）：
```bash
./gradlew --version  # macOS/Linux
gradlew --version    # Windows
```

## 构建项目

### Debug 版本（开发测试）

```bash
# macOS/Linux
./gradlew assembleDebug

# Windows
gradlew.bat assembleDebug
```

生成的 APK 位置：
```
app/build/outputs/apk/debug/app-debug.apk
```

### Release 版本（生产发布）

```bash
# macOS/Linux
./gradlew assembleRelease

# Windows
gradlew.bat assembleRelease
```

生成的 APK 位置：
```
app/build/outputs/apk/release/app-release.apk
```

### 清理项目

```bash
./gradlew clean
```

## 安装到设备

### 方法一：使用 Gradle

```bash
# 安装 Debug 版本
./gradlew installDebug

# 安装 Release 版本
./gradlew installRelease
```

### 方法二：使用 ADB

1. 启用 USB 调试：
   - 设置 → 关于手机 → 连续点击"版本号" 7 次启用开发者选项
   - 设置 → 开发者选项 → 启用"USB 调试"

2. 连接设备并安装：
```bash
# 验证设备连接
adb devices

# 安装 APK
adb install app/build/outputs/apk/debug/app-debug.apk

# 强制重新安装（覆盖已安装版本）
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

### 方法三：手动安装

1. 将 APK 文件复制到设备
2. 在设备上打开文件管理器
3. 点击 APK 文件进行安装
4. 如提示"未知来源"，需在设置中允许安装未知来源应用

## 签名配置

### Debug 签名（开发测试）

项目已包含 `app/debug.keystore`，配置信息：
- **Store Password**: android
- **Key Alias**: androiddebugkey
- **Key Password**: android
- **有效期**: 27 年

### Release 签名（生产发布）

**重要**：不要使用 debug.keystore 发布生产版本！

#### 创建发布密钥库

```bash
keytool -genkey -v -keystore release.keystore \
  -alias release \
  -keyalg RSA \
  -keysize 2048 \
  -validity 10000
```

系统会提示输入：
- 密钥库密码
- 密钥密码
- 组织信息

#### 配置 Release 签名

编辑 `app/build.gradle`：

```groovy
android {
    signingConfigs {
        release {
            storeFile file("release.keystore")
            storePassword "your_store_password"
            keyAlias "release"
            keyPassword "your_key_password"
        }
    }
    
    buildTypes {
        release {
            signingConfig signingConfigs.release
            minifyEnabled true
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
}
```

**安全提示**：
- 不要将密钥库文件提交到版本控制
- 妥善保管密钥库文件和密码
- 考虑使用环境变量或密钥管理服务

#### 使用环境变量（推荐）

```groovy
android {
    signingConfigs {
        release {
            storeFile file(System.getenv("RELEASE_KEYSTORE_PATH") ?: "release.keystore")
            storePassword System.getenv("RELEASE_KEYSTORE_PASSWORD")
            keyAlias System.getenv("RELEASE_KEY_ALIAS")
            keyPassword System.getenv("RELEASE_KEY_PASSWORD")
        }
    }
}
```

设置环境变量：
```bash
export RELEASE_KEYSTORE_PATH=/path/to/release.keystore
export RELEASE_KEYSTORE_PASSWORD=your_password
export RELEASE_KEY_ALIAS=release
export RELEASE_KEY_PASSWORD=your_key_password
```

## 常见问题

### 1. Gradle 同步失败

**问题**: Could not resolve dependencies

**解决方案**:
```bash
# 清理 Gradle 缓存
./gradlew clean
rm -rf ~/.gradle/caches/

# 使用镜像源（中国大陆用户）
# 编辑 build.gradle，替换仓库：
repositories {
    maven { url 'https://maven.aliyun.com/repository/google' }
    maven { url 'https://maven.aliyun.com/repository/jcenter' }
    maven { url 'https://maven.aliyun.com/repository/central' }
}
```

### 2. SDK 未找到

**问题**: SDK location not found

**解决方案**:
1. 确认 Android SDK 已正确安装
2. 检查 `local.properties` 文件中的 `sdk.dir` 路径
3. 确保路径使用正确的分隔符（Windows 使用 `\\`）

### 3. 构建工具版本不匹配

**问题**: Failed to find Build Tools revision 25.0.3

**解决方案**:
```bash
# 使用 Android Studio SDK Manager 安装
# 或使用命令行：
$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager "build-tools;25.0.3"
```

### 4. OutOfMemoryError

**问题**: Java heap space

**解决方案**:
编辑 `gradle.properties`：
```properties
org.gradle.jvmargs=-Xmx4096m -Dfile.encoding=UTF-8
```

### 5. ADB 无法识别设备

**问题**: device offline / no permissions

**解决方案**:
```bash
# 重启 ADB 服务
adb kill-server
adb start-server

# Linux 权限问题
sudo usermod -aG plugdev $USER

# 检查 USB 调试授权
# 设备上会弹出授权提示，点击"允许"
```

### 6. 无法安装 APK

**问题**: INSTALL_FAILED_UPDATE_INCOMPATIBLE

**解决方案**:
```bash
# 先卸载旧版本
adb uninstall com.dualscreen.player

# 重新安装
adb install app/build/outputs/apk/debug/app-debug.apk
```

## Gradle 常用命令

```bash
# 查看所有任务
./gradlew tasks

# 查看项目依赖
./gradlew dependencies

# 运行测试
./gradlew test

# 生成测试报告
./gradlew testDebugUnitTest

# 检查代码风格（需配置 Lint）
./gradlew lint

# 清理并重新构建
./gradlew clean build

# 查看构建信息
./gradlew build --info

# 调试构建过程
./gradlew build --debug
```

## 性能优化

### 加速构建

编辑 `gradle.properties`：
```properties
# 启用 Gradle 守护进程
org.gradle.daemon=true

# 配置并行构建
org.gradle.parallel=true

# 按需配置
org.gradle.configureondemand=true

# 增加堆内存
org.gradle.jvmargs=-Xmx4096m
```

### 启用构建缓存

```properties
org.gradle.caching=true
```

## 持续集成 (CI)

### GitHub Actions 示例

创建 `.github/workflows/android.yml`：

```yaml
name: Android CI

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up JDK 8
      uses: actions/setup-java@v2
      with:
        java-version: '8'
        distribution: 'adopt'
        
    - name: Grant execute permission for gradlew
      run: chmod +x gradlew
      
    - name: Build with Gradle
      run: ./gradlew build
      
    - name: Upload APK
      uses: actions/upload-artifact@v2
      with:
        name: app
        path: app/build/outputs/apk/debug/app-debug.apk
```

## 版本发布流程

1. **更新版本号**
   
   编辑 `app/build.gradle`：
   ```groovy
   defaultConfig {
       versionCode 2
       versionName "1.1.0"
   }
   ```

2. **更新变更日志**
   
   在 `CHANGELOG.md` 中记录更新内容

3. **构建 Release 版本**
   ```bash
   ./gradlew assembleRelease
   ```

4. **测试 APK**
   
   在实际设备上完整测试

5. **创建 Git 标签**
   ```bash
   git tag -a v1.1.0 -m "Release version 1.1.0"
   git push origin v1.1.0
   ```

6. **发布到应用商店**
   
   上传到 Google Play、华为应用市场等

## 技术支持

如遇到其他问题：

1. 查看 [Android 开发者文档](https://developer.android.com/docs)
2. 搜索 [Stack Overflow](https://stackoverflow.com/questions/tagged/android)
3. 提交 GitHub Issue

## 相关资源

- [Android Developer Guide](https://developer.android.com/guide)
- [Gradle User Manual](https://docs.gradle.org/current/userguide/userguide.html)
- [ExoPlayer Documentation](https://exoplayer.dev/)
- [Glide Documentation](https://bumptech.github.io/glide/)

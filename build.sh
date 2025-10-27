#!/bin/bash

echo "============================================"
echo "  Android 双屏播放器 - 构建脚本"
echo "============================================"
echo ""

# 检查 Java
if ! command -v java &> /dev/null; then
    echo "❌ 错误: 未找到 Java"
    echo "请安装 Java JDK 8 或更高版本"
    exit 1
fi

echo "✅ Java 版本:"
java -version 2>&1 | head -1
echo ""

# 检查 Android SDK
if [ -z "$ANDROID_HOME" ]; then
    echo "⚠️  警告: ANDROID_HOME 环境变量未设置"
    echo ""
    echo "请按照以下步骤设置 Android SDK:"
    echo ""
    echo "1. 安装 Android Studio 或 Android Command Line Tools"
    echo "2. 设置环境变量:"
    echo "   export ANDROID_HOME=/path/to/android-sdk"
    echo "   export PATH=\$ANDROID_HOME/platform-tools:\$PATH"
    echo ""
    echo "3. 安装 SDK 组件:"
    echo "   \$ANDROID_HOME/cmdline-tools/latest/bin/sdkmanager \"platform-tools\" \"platforms;android-25\" \"build-tools;25.0.3\""
    echo ""
    echo "详细说明请查看: HOW_TO_BUILD_AND_RUN.md"
    echo ""
    exit 1
fi

echo "✅ Android SDK: $ANDROID_HOME"
echo ""

# 检查 local.properties
if [ ! -f "local.properties" ]; then
    echo "📝 创建 local.properties..."
    echo "sdk.dir=$ANDROID_HOME" > local.properties
    echo "✅ local.properties 已创建"
else
    echo "✅ local.properties 已存在"
fi
echo ""

# 赋予 gradlew 执行权限
chmod +x gradlew

# 清理旧构建
echo "🧹 清理旧构建..."
./gradlew clean > /dev/null 2>&1
echo ""

# 构建 Debug APK
echo "🔨 开始构建 Debug APK..."
echo "   这可能需要几分钟时间..."
echo ""

./gradlew assembleDebug

if [ $? -eq 0 ]; then
    echo ""
    echo "============================================"
    echo "  ✅ 构建成功！"
    echo "============================================"
    echo ""
    echo "📦 APK 文件位置:"
    echo "   app/build/outputs/apk/debug/app-debug.apk"
    echo ""
    
    if [ -f "app/build/outputs/apk/debug/app-debug.apk" ]; then
        echo "📊 文件大小:"
        ls -lh app/build/outputs/apk/debug/app-debug.apk | awk '{print "   " $5}'
        echo ""
        echo "📱 安装到设备:"
        echo "   adb install app/build/outputs/apk/debug/app-debug.apk"
        echo ""
        echo "或使用 Gradle 直接安装:"
        echo "   ./gradlew installDebug"
    fi
    echo ""
else
    echo ""
    echo "============================================"
    echo "  ❌ 构建失败"
    echo "============================================"
    echo ""
    echo "请查看上方错误信息"
    echo "或运行以下命令查看详细日志:"
    echo "   ./gradlew assembleDebug --info"
    echo ""
    exit 1
fi

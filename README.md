# Android 双屏显示播放器

一个支持双屏显示的 Android 媒体播放应用，专为 Android 7.1.2 (API Level 25) 设计。

## 功能特性

### 双屏支持
- **主屏（上屏）**：横屏显示，提供触摸交互界面
- **副屏（下屏）**：竖屏显示，独立播放内容
- 使用 Android Presentation API 实现双屏显示
- 自动检测外接显示器连接状态

### 媒体播放
- **支持的视频格式**：MP4, AVI, MKV, MOV, 3GP, WEBM
- **支持的图片格式**：JPG, JPEG, PNG, GIF, BMP, WEBP
- 使用 ExoPlayer 2.8.4 进行高性能视频播放
- 使用 Glide 4.8.0 进行图片加载和缓存
- 自动循环播放（可在设置中关闭）
- 视频播放完毕自动切换到下一个媒体
- 图片默认显示 5 秒（可在设置中调整）

### 播放列表管理
- 从本地存储浏览和添加媒体文件
- 支持拖拽排序播放列表
- 实时显示缩略图预览
- 独立管理主屏和副屏播放列表
- 持久化存储播放列表配置

### 播放控制
- 播放/暂停按钮
- 上一个/下一个媒体切换
- 实时播放进度显示

## 技术架构

### 核心技术栈
- **开发语言**：Java 8
- **最低 SDK 版本**：25 (Android 7.1.2)
- **目标 SDK 版本**：25 (Android 7.1.2)
- **构建工具**：Gradle 7.5
- **Android Gradle Plugin**：7.4.2

### 主要依赖库
- `com.android.support:appcompat-v7:25.4.0` - Android 支持库
- `com.android.support:design:25.4.0` - Material Design 组件
- `com.android.support:recyclerview-v7:25.4.0` - 列表视图
- `com.android.support:cardview-v7:25.4.0` - 卡片视图
- `com.google.android.exoplayer:exoplayer:2.8.4` - 视频播放引擎
- `com.github.bumptech.glide:glide:4.8.0` - 图片加载库
- `com.google.code.gson:gson:2.8.5` - JSON 序列化

### 核心组件

#### MainActivity
主活动，负责：
- 管理主屏播放器
- 检测和管理副屏连接
- 协调播放列表管理界面
- 处理用户交互

#### SecondaryDisplayPresentation
副屏显示类，负责：
- 在副屏显示内容
- 管理副屏媒体播放器
- 保持竖屏显示方向

#### MediaPlayerController
媒体播放控制器，负责：
- 视频和图片播放切换
- 播放列表管理
- 循环播放逻辑
- 播放状态控制

#### PlaylistManager
播放列表管理器，负责：
- 持久化存储播放列表
- 管理用户设置（图片时长、循环模式）
- 使用 SharedPreferences 和 GSON 存储数据

#### PlaylistFragment
播放列表片段，负责：
- 显示播放列表
- 支持拖拽排序
- 添加和删除媒体项

## 构建说明

### 环境要求
- JDK 8 或更高版本
- Android SDK 25 或更高版本
- Gradle 7.5 或更高版本（项目已包含 Gradle Wrapper）

### 构建步骤

#### 1. 克隆项目
```bash
git clone <repository-url>
cd DualScreenPlayer
```

#### 2. 构建 Debug APK
```bash
./gradlew assembleDebug
```
生成的 APK 位于：`app/build/outputs/apk/debug/app-debug.apk`

#### 3. 构建 Release APK
```bash
./gradlew assembleRelease
```
生成的 APK 位于：`app/build/outputs/apk/release/app-release.apk`

#### 4. 安装到设备
```bash
./gradlew installDebug
```
或使用 adb：
```bash
adb install app/build/outputs/apk/debug/app-debug.apk
```

### 签名配置
项目已配置使用 `debug.keystore` 进行签名：
- **Keystore 文件**：`app/debug.keystore`
- **Store Password**：android
- **Key Alias**：androiddebugkey
- **Key Password**：android

**注意**：生产环境请使用正式的签名密钥。

## 使用说明

### 首次运行
1. 安装应用后，首次启动会请求存储权限
2. 授予权限后即可开始使用

### 添加媒体
1. 在主界面右侧选择"主屏播放列表"或"副屏播放列表"标签
2. 点击"添加媒体"按钮
3. 从文件管理器选择视频或图片文件
4. 文件将添加到当前选中的播放列表

### 管理播放列表
- **排序**：长按并拖拽列表项进行重新排序
- **删除**：点击列表项右侧的删除按钮
- **预览**：列表项显示媒体文件的缩略图

### 播放控制
- **播放/暂停**：点击播放按钮切换播放状态
- **上一个/下一个**：使用导航按钮切换媒体
- **自动播放**：添加媒体后可自动开始播放

### 设置
1. 点击工具栏右上角的设置图标
2. 调整图片显示时长（秒）
3. 开启或关闭循环播放模式
4. 点击保存按钮应用设置

### 双屏显示
- 连接外接显示器后，应用会自动检测并启用副屏显示
- 主屏和副屏独立播放各自的播放列表
- 断开外接显示器后，副屏显示会自动停止

## 项目结构

```
DualScreenPlayer/
├── app/
│   ├── src/
│   │   └── main/
│   │       ├── java/com/dualscreen/player/
│   │       │   ├── MainActivity.java              # 主活动
│   │       │   ├── SecondaryDisplayPresentation.java  # 副屏显示
│   │       │   ├── SettingsActivity.java          # 设置界面
│   │       │   ├── MediaPlayerController.java     # 媒体播放控制
│   │       │   ├── PlaylistManager.java           # 播放列表管理
│   │       │   ├── PlaylistFragment.java          # 播放列表片段
│   │       │   ├── PlaylistPagerAdapter.java      # ViewPager 适配器
│   │       │   ├── MediaAdapter.java              # RecyclerView 适配器
│   │       │   ├── MediaItem.java                 # 媒体项数据模型
│   │       │   └── FileUtils.java                 # 文件工具类
│   │       ├── res/
│   │       │   ├── layout/                        # 布局文件
│   │       │   ├── values/                        # 资源值
│   │       │   ├── menu/                          # 菜单
│   │       │   ├── xml/                           # XML 配置
│   │       │   └── mipmap-*/                      # 应用图标
│   │       └── AndroidManifest.xml
│   ├── build.gradle                               # 应用级构建配置
│   ├── proguard-rules.pro                         # ProGuard 规则
│   └── debug.keystore                             # Debug 签名密钥
├── gradle/                                         # Gradle 配置
├── build.gradle                                    # 项目级构建配置
├── settings.gradle                                 # Gradle 设置
├── gradle.properties                               # Gradle 属性
└── README.md                                       # 项目文档
```

## 权限说明

应用需要以下权限：
- `READ_EXTERNAL_STORAGE`：读取本地媒体文件
- `WRITE_EXTERNAL_STORAGE`：保存播放列表配置

## 已知限制

1. **API 版本限制**：仅支持 Android 7.1.2 (API 25)
2. **外接显示器**：需要设备支持外接显示器（通过 HDMI、MHL 或无线投屏）
3. **媒体格式**：某些特殊编码的媒体文件可能无法播放
4. **性能**：同时播放两个高清视频可能对设备性能有较高要求

## 故障排除

### 副屏无法显示
- 确保外接显示器已正确连接
- 检查设备是否支持外接显示器
- 重启应用后重新连接显示器

### 媒体无法播放
- 确认文件格式是否支持
- 检查存储权限是否已授予
- 确认文件路径是否正确

### 应用崩溃
- 清除应用数据后重试
- 检查 Android 版本是否为 7.1.2
- 查看 logcat 日志获取详细错误信息

## 开发者信息

### 调试
```bash
# 查看日志
adb logcat | grep DualScreenPlayer

# 清除应用数据
adb shell pm clear com.dualscreen.player

# 卸载应用
adb uninstall com.dualscreen.player
```

### 代码风格
- 遵循 Google Java Style Guide
- 使用 4 空格缩进
- 类和方法添加必要的注释

## 版本历史

### v1.0.0 (2024)
- 初始版本
- 支持双屏显示
- 支持视频和图片播放
- 支持播放列表管理
- 支持循环播放
- 支持可配置的图片显示时长

## 许可证

本项目仅供学习和参考使用。

## 联系方式

如有问题或建议，请提交 Issue 或 Pull Request。

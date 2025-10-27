# 更新日志 / Changelog

本文档记录项目的所有重要更改。

格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.0.0/)，
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2024-10-27

### 新增 (Added)
- 双屏显示支持，使用 Android Presentation API
- 主屏横屏显示，副屏竖屏显示
- 视频播放功能，支持 MP4, AVI, MKV, MOV, 3GP, WEBM 格式
- 图片显示功能，支持 JPG, JPEG, PNG, GIF, BMP, WEBP 格式
- 播放列表管理界面，支持主屏和副屏独立播放列表
- 拖拽排序播放列表功能
- 媒体缩略图预览
- 播放控制（播放/暂停、上一个/下一个）
- 循环播放模式
- 可配置的图片显示时长（默认 5 秒）
- 设置界面，可调整图片时长和循环模式
- 自动检测外接显示器连接状态
- 持久化存储播放列表和用户设置
- 存储权限请求和管理

### 技术实现 (Technical)
- 使用 ExoPlayer 2.8.4 进行视频播放
- 使用 Glide 4.8.0 进行图片加载
- 使用 GSON 2.8.5 进行数据序列化
- 使用 SharedPreferences 存储用户配置
- 使用 RecyclerView 和 ItemTouchHelper 实现列表拖拽
- Material Design 风格 UI
- 目标 API Level 25 (Android 7.1.2)
- Java 8 开发语言
- Gradle 7.5 构建系统

### 构建 (Build)
- 配置 Debug 和 Release 签名
- 包含 Gradle Wrapper
- 完整的构建文档
- .gitignore 配置
- 应用图标资源

## [未发布] - Unreleased

### 计划新增 (Planned)
- 播放进度条和时间显示
- 播放列表批量导入功能
- 支持更多媒体格式
- 视频播放速度控制
- 图片过渡动画效果
- 播放历史记录
- 收藏夹功能
- 深色模式支持
- 多语言支持（英语、日语等）
- 云端同步播放列表

### 计划改进 (Planned Improvements)
- 优化大文件加载性能
- 改进缩略图生成效率
- 增强错误处理和用户提示
- 添加单元测试和集成测试
- 改进 UI 响应速度
- 优化内存使用

### 已知问题 (Known Issues)
- 某些特殊编码的媒体文件可能无法正常播放
- 同时播放两个高清视频时可能出现性能问题
- 部分设备可能不支持外接显示器
- GIF 动图可能不会自动播放

---

## 版本说明

### [主版本号]
当进行不兼容的 API 更改时增加

### [次版本号]
当以向后兼容的方式添加功能时增加

### [修订号]
当进行向后兼容的问题修复时增加

---

## 更新类型定义

### 新增 (Added)
新功能

### 变更 (Changed)
现有功能的变更

### 弃用 (Deprecated)
即将删除的功能

### 移除 (Removed)
已删除的功能

### 修复 (Fixed)
任何错误修复

### 安全 (Security)
安全问题修复

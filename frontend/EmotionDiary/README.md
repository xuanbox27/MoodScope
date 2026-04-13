# 心情拍立得 - iOS前端项目

## 项目概述

智能情绪日记助手的iOS客户端，使用SwiftUI开发，支持iOS 16+。

## 技术栈

- **开发语言**: Swift 5.9+
- **UI框架**: SwiftUI
- **图表**: SwiftCharts (iOS 16+)
- **网络**: URLSession (原生)
- **照片处理**: Core Image
- **最低支持**: iOS 16.0

## 项目结构

```
frontend/
├── EmotionDiary/
│   ├── App/
│   │   └── EmotionDiaryApp.swift      # 应用入口
│   ├── Models/
│   │   ├── DiaryEntry.swift           # 日记数据模型
│   │   ├── Exercise.swift             # 运动记录模型
│   │   └── StatsData.swift            # 统计数据模型
│   ├── Views/
│   │   ├── ContentView.swift          # 主视图（含Tab）
│   │   └── DiaryEditorView.swift      # 日记编辑器
│   ├── ViewModels/
│   │   └── DiaryViewModel.swift       # 业务逻辑
│   ├── Services/
│   │   ├── APIService.swift           # API调用服务
│   │   └── ImageProcessor.swift       # 照片处理
│   ├── Components/
│   │   ├── PolaroidView.swift         # 拍立得组件
│   │   └── Charts.swift               # 图表组件
│   └── Resources/
│       └── Info.plist                 # 应用配置
└── README.md
```

## 主要功能

### 1. 拍立得日记
- 支持拍照或从相册选择照片
- 自动生成拍立得风格边框
- 实时情绪分析

### 2. 情绪追踪
- 情绪日历热力图
- 情绪趋势折线图
- 周/月统计报告

### 3. 运动记录
- 记录多种运动类型
- 自动计算卡路里

### 4. 数据可视化
- 情绪分布柱状图
- SwiftCharts图表
- 简洁的数据展示

## 安装与运行

### 前置条件
- Xcode 15.0+
- iOS 16.0+ 模拟器或设备
- Python 3.8+ (后端服务)

### 启动后端服务

```bash
cd backend
python api/app.py
```

### 运行iOS应用

1. 用Xcode打开 `EmotionDiary.xcodeproj`
2. 选择模拟器或真机
3. 按 `⌘ + R` 运行

## API配置

默认连接本地后端服务：
- API地址: `http://localhost:5000/api`
- 如需修改，编辑 `APIService.swift`

## 依赖说明

本项目不依赖第三方CocoaPods库，使用：
- SwiftCharts (iOS 16+ 原生)
- PHPickerViewController (iOS 14+ 原生)
- Core Image (原生)

## 截图预览

### 首页
- 拍立得卡片展示
- 问候语 + 日期
- 新建日记按钮

### 写日记
- 照片选择/拍照
- 文本输入
- 实时情绪分析
- 运动记录

### 统计
- 周报数据
- 趋势图表
- 情绪分布

### 日历
- 月度热力图
- 情绪可视化

## 注意事项

1. **网络权限**: 需要在真机运行时允许本地网络访问
2. **相册/相机**: 需要在设置中授权
3. **iOS版本**: 图表功能需要iOS 16+

## 后续优化

- [ ] 本地数据缓存
- [ ] 离线支持
- [ ] Face ID加密
- [ ] Apple Watch同步
- [ ] 分享功能

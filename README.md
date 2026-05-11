# MoodScope - 心情拍立得 · 智能情绪与经期助手

![Swift](https://img.shields.io/badge/iOS-Swift-orange)
![Vue](https://img.shields.io/badge/Web-Vue_3-green)
![Flask](https://img.shields.io/badge/Backend-Flask-lightgrey)
![License](https://img.shields.io/badge/license-MIT-blue)

MoodScope 是一款智能生活记录助手，通过 **拍立得风格日记** 记录每日情绪，并提供 **女性经期管理** 功能。项目包含 iOS 客户端、Web 管理端与 Python Flask 后端。

---

## 📱 项目结构
MoodScope/
├── frontend/ # iOS SwiftUI 客户端
│ └── EmotionDiary/
├── web/ # Vue 3 Web 端（月经日历）
│ └── src/
├── backend/ # Python Flask 后端
│ ├── api/
│ └── database/
└── README.md


---

## ✨ 主要功能

### 1. 心情拍立得（iOS）
- 拍照 / 相册选图，自动生成拍立得边框
- 实时情绪分析（调用后端 API）
- 情绪日历热力图 & 趋势图表
- 运动记录（卡路里估算）

### 2. 月经日历（Web + 移动端）
- 经期记录、编辑、删除
- 症状追踪（9种常见症状）
- 周期统计（平均长度、规律性评估）
- 智能预测（未来3个月经期预测）

### 3. 统一后端服务
- 用户数据隔离
- RESTful API 支持双端
- SQLite 数据库，JSON 字段存储复杂数据

---

## 🧰 技术栈

| 模块 | 技术 |
|------|------|
| iOS 前端 | Swift 5.9+, SwiftUI, SwiftCharts, Core Image |
| Web 前端 | Vue 3, Vite, Composition API, CSS3 |
| 后端 | Python 3.8+, Flask, SQLite |
| 数据格式 | JSON |
| 最低支持 | iOS 16.0, 现代浏览器 |

---

## 🚀 快速开始

### 前置条件
- Xcode 15.0+（iOS 开发）
- Node.js 16+（Web 开发）
- Python 3.8+（后端）

### 1. 启动后端服务

```bash
cd backend
pip install -r requirements.txt
python api/app.py

后端默认运行在 http://localhost:5000

2. 运行 iOS 客户端
bash
cd frontend
open EmotionDiary.xcodeproj
在 Xcode 中选择模拟器或真机，按 ⌘ + R 运行。

3. 运行 Web 端（月经日历）
bash
cd web
npm install
npm run dev
访问 http://localhost:5173
```

---

### 📸 功能预览

**iOS 端**

| 首页 | 写日记 | 统计 | 日历 |
|------|--------|------|------|
| 拍立得卡片展示 | 照片选择/拍照 | 周报数据 | 月度热力图 |
| 问候语+日期 | 文本输入 | 趋势图表 | 情绪可视化 |

**Web 端（月经日历）**

| 日历视图 | 添加记录 | 统计面板 | 预测结果 |
|----------|----------|----------|----------|
| 经期/预测标记 | 症状勾选 | 周期规律性 | 未来3个月预测 |

---

### 📡 API 接口文档

**情绪日记相关**

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/diary` | 创建日记条目 |
| GET | `/api/diary` | 获取日记列表 |
| GET | `/api/diary/stats` | 情绪统计数据 |

**经期日历相关**

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/menstrual/cycle` | 添加经期记录 |
| GET | `/api/menstrual/cycles` | 获取所有记录 |
| PUT | `/api/menstrual/cycle/<id>` | 更新记录 |
| DELETE | `/api/menstrual/cycle/<id>` | 删除记录 |
| GET | `/api/menstrual/stats` | 统计数据 |
| GET | `/api/menstrual/calendar` | 日历视图数据 |
| GET | `/api/menstrual/predictions` | 周期预测 |

---

### 🧠 智能算法

**经期规律性评估（基于标准差）**

```python
if std_dev <= 2:
    regularity = "规律"
elif std_dev <= 4:
    regularity = "较规律"
else:
    regularity = "不规律"

---

### 🗄️ 数据库设计
经期周期表 (menstrual_cycles)
字段	类型	说明
id	INTEGER	主键
user_id	TEXT	用户标识
period_start	TEXT	经期开始日期
period_end	TEXT	经期结束日期
cycle_length	INTEGER	周期长度（天）
flow_intensity	TEXT	流量强度
symptoms	TEXT	JSON症状列表
notes	TEXT	备注
### 日记表 (diary_entries)
字段	类型	说明
id	INTEGER	主键
user_id	TEXT	用户标识
emotion	TEXT	情绪类型
photo_path	TEXT	照片路径
exercise_type	TEXT	运动类型
created_at	TEXT	创建时间

---

### ⚠️ 注意事项
iOS 端网络权限：真机运行时需允许本地网络访问

相机/相册权限：首次使用时授权

iOS 版本要求：图表功能需要 iOS 16+

后端必须先启动：前端依赖后端 API

Web 端推荐现代浏览器：Chrome / Edge / Safari 最新版

### 🚧 后续优化计划
iOS 本地数据缓存（CoreData）

完全离线支持（本地情绪分析）

Face ID / 触控 ID 加密

Apple Watch 同步

日记分享为图片

经期与情绪关联分析

推送提醒与健康通知

接入 Apple Health / Google Fit

### 📄 许可证
MIT License

### 👤 作者
MoodScope 开发者
GitHub: xuanbox27

### 🙏 致谢
拍立得样式灵感来自 Polaroid 相机

情绪分析 API 由后端服务提供

经期日历设计参考女性健康应用最佳实践

🌸 记录情绪，关怀身体 —— MoodScope 温柔陪伴每一天

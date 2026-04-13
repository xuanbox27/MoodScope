# 月经日历模块 - 功能说明文档

## 概述
MoodScope 月经日历模块为用户提供完整的经期管理功能，包括记录、查看、编辑、删除、统计和预测功能。

## 核心功能

### 1. 日历视图 📅
- **月历展示**: 清晰的月历界面，显示整月日期
- **经期标记**: 🩸 标记经期，⭐ 标记预测经期，📍 标记今天
- **月份导航**: 支持前后月份切换
- **交互响应**: 点击经期日期查看详情

### 2. 经期记录 ✏️
- **基础信息**: 经期开始/结束日期、流量强度
- **症状记录**: 9种常见症状（痛经、头痛、腹胀、腰痛、疲劳、情绪波动、胸部胀痛、恶心、痘痘）
- **备注功能**: 自由记录身体感受和注意事项
- **快速选择**: 一键设置今天为经期开始/结束日期

### 3. 记录管理 📝
- **查看详情**: 点击日历中的经期日期查看完整信息
- **编辑功能**: 修改经期信息，包括日期、症状、备注等
- **删除确认**: 安全删除机制，防止误操作
- **数据验证**: 日期格式验证，逻辑合理性检查

### 4. 统计分析 📊
- **周期统计**: 平均周期长度、平均经期长度
- **规律性评估**: 规律/较规律/不规律/数据不足
- **历史记录**: 最近经期日期、记录总数
- **趋势分析**: 基于标准差评估周期规律性

### 5. 智能预测 🔮
- **周期预测**: 基于历史数据预测下次经期
- **多期预测**: 预测未来3个月经周期
- **置信度评估**: 越近期的预测置信度越高
- **健康提醒**: 温馨的健康建议和注意事项

## 技术特性

### 数据库设计
```sql
-- 经期周期表
CREATE TABLE menstrual_cycles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    period_start TEXT NOT NULL,
    period_end TEXT,
    cycle_length INTEGER DEFAULT 28,
    flow_intensity TEXT DEFAULT 'normal',
    symptoms TEXT,  -- JSON格式
    notes TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- 预测表
CREATE TABLE menstrual_predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    prediction_date TEXT NOT NULL,
    prediction_type TEXT NOT NULL,
    confidence REAL DEFAULT 0.0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
```

### API接口
- `POST /api/menstrual/cycle` - 添加经期记录
- `GET /api/menstrual/cycles` - 获取经期记录列表
- `PUT /api/menstrual/cycle/<id>` - 更新经期记录
- `DELETE /api/menstrual/cycle/<id>` - 删除经期记录
- `GET /api/menstrual/stats` - 获取统计数据
- `GET /api/menstrual/calendar` - 获取日历视图数据
- `GET /api/menstrual/predictions` - 获取周期预测

### 前端组件
- **MenstrualView.vue**: 主要的月经日历界面
- **响应式设计**: 支持桌面端和移动端
- **模态弹窗**: 添加、编辑、删除、统计、预测功能
- **状态管理**: Vue 3 Composition API + 响应式数据

## 用户体验

### 操作流程
1. **添加记录**: 点击"记录经期" → 填写表单 → 保存
2. **查看详情**: 点击日历中的经期日期 → 查看完整信息
3. **编辑记录**: 详情页面点击"编辑" → 修改信息 → 保存
4. **删除记录**: 详情页面点击"删除" → 确认 → 删除
5. **查看统计**: 点击"周期统计" → 查看数据分析
6. **查看预测**: 点击"周期预测" → 查看未来预测

### 界面特性
- **直观标记**: 使用emoji直观标记不同状态
- **温馨色调**: 粉色系主题，符合女性健康主题
- **流畅动画**: 按钮悬停、弹窗显示等微交互
- **移动适配**: 完全支持手机端操作
- **快速操作**: 一键设置今天日期等便捷功能

### 安全考虑
- **用户隔离**: 每个用户独立的数据空间
- **删除确认**: 防止误删除的二次确认机制
- **数据验证**: 前后端双重数据验证
- **隐私保护**: 本地存储，数据安全可控

## 智能算法

### 规律性评估
```python
# 基于标准差评估周期规律性
variance = sum((x - avg_cycle_length) ** 2 for x in cycle_lengths) / len(cycle_lengths)
std_dev = variance ** 0.5

if std_dev <= 2:
    regularity = "regular"      # 规律
elif std_dev <= 4:
    regularity = "somewhat_regular"  # 较规律
else:
    regularity = "irregular"   # 不规律
```

### 预测算法
- **基础周期**: 使用平均周期长度
- **预测日期**: 下次预测 = 最近开始日期 + 平均周期长度
- **置信度**: 距离现在越远，置信度越低
- **更新机制**: 每次新记录都会重新计算预测

## 数据展示

### 统计信息
- 总记录周期数
- 平均周期长度（天）
- 平均经期长度（天）
- 周期规律性评估
- 最近经期日期
- 预测下次经期日期

### 症状统计
- 症状发生频率统计
- 流量强度分布
- 个人健康趋势分析

## 使用场景

### 日常记录
- 每次经期开始时记录开始日期
- 经期结束后记录结束日期和流量
- 记录期间的症状和感受

### 健康管理
- 长期跟踪周期规律性
- 及时发现异常情况
- 为就医提供准确数据

### 生活规划
- 预测未来经期，做好生活安排
- 运动计划调整
- 社交活动规划

## 扩展功能（未来计划）
- 月经周期与情绪关联分析
- 健康提醒和推送通知
- 数据导出和分享
- 与其他健康应用集成
- 更多的生理指标记录

---

## 技术总结
- **后端**: Python Flask + SQLite
- **前端**: Vue 3 + Vite + CSS3
- **数据结构**: JSON存储复杂数据
- **用户体验**: 响应式设计 + 友好交互
- **安全性**: 用户数据隔离 + 输入验证

月经日历模块为 MoodScope 增加了重要的女性健康管理功能，使其成为一个更全面的生活记录和健康管理应用。🌸
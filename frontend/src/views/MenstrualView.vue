<template>
  <div class="menstrual-page">
    <div class="page-header">
      <h1 class="page-title">🌸 月经日历</h1>
      <p class="page-desc">记录周期，智能预测，呵护健康</p>
    </div>
    
    <!-- 快捷操作 -->
    <div class="quick-actions">
      <button class="action-btn primary" @click="showAddCycle = true">
        <span class="btn-icon">➕</span>
        <span>记录经期</span>
      </button>
      <button class="action-btn secondary" @click="showStats = true">
        <span class="btn-icon">📊</span>
        <span>周期统计</span>
      </button>
      <button class="action-btn secondary" @click="showPredictions = true">
        <span class="btn-icon">🔮</span>
        <span>周期预测</span>
      </button>
    </div>
    
    <!-- 日历导航 -->
    <div class="calendar-nav">
      <button class="nav-btn" @click="previousMonth">‹</button>
      <div class="current-month">
        {{ currentYear }}年{{ currentMonth }}月
      </div>
      <button class="nav-btn" @click="nextMonth">›</button>
    </div>
    
    <!-- 日历视图 -->
    <div class="calendar-container">
      <div class="calendar-header">
        <div class="weekday" v-for="day in weekDays" :key="day">{{ day }}</div>
      </div>
      <div class="calendar-grid">
        <div 
          v-for="day in calendarDays" 
          :key="day.date"
          class="calendar-day"
          :class="{
            'is-period': day.is_period,
            'is-predicted': day.is_predicted,
            'is-today': day.is_today,
            'is-weekend': day.weekday >= 5
          }"
          @click="selectDay(day)"
        >
          <div class="day-number">{{ day.day }}</div>
          <div class="day-indicators">
            <span v-if="day.is_period" class="period-indicator" title="经期">🩸</span>
            <span v-if="day.is_predicted" class="predicted-indicator" title="预测">⭐</span>
            <span v-if="day.is_today" class="today-indicator" title="今天">📍</span>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 图例说明 -->
    <div class="legend">
      <div class="legend-item">
        <span class="legend-indicator period">🩸</span>
        <span>经期</span>
      </div>
      <div class="legend-item">
        <span class="legend-indicator predicted">⭐</span>
        <span>预测</span>
      </div>
      <div class="legend-item">
        <span class="legend-indicator today">📍</span>
        <span>今天</span>
      </div>
    </div>
    
    <!-- 添加经期记录弹窗 -->
    <div v-if="showAddCycle" class="modal-overlay" @click.self="showAddCycle = false">
      <div class="modal-content">
        <h3>添加经期记录</h3>
        <form @submit.prevent="addCycle">
          <div class="form-group">
            <label>经期开始日期</label>
            <div class="date-input-group">
              <input type="date" v-model="cycleForm.period_start" required />
              <button type="button" class="today-btn" @click="setToday('period_start')">
                今天
              </button>
            </div>
          </div>
          
          <div class="form-group">
            <label>经期结束日期（可选）</label>
            <div class="date-input-group">
              <input type="date" v-model="cycleForm.period_end" />
              <button type="button" class="today-btn" @click="setToday('period_end')">
                今天
              </button>
            </div>
          </div>
          
          <div class="form-group">
            <label>流量</label>
            <select v-model="cycleForm.flow_intensity">
              <option value="light">少量</option>
              <option value="normal">正常</option>
              <option value="heavy">较多</option>
            </select>
          </div>
          
          <div class="form-group">
            <label>症状（可多选）</label>
            <div class="symptoms-list">
              <label v-for="symptom in symptomOptions" :key="symptom" class="symptom-item">
                <input 
                  type="checkbox" 
                  :value="symptom" 
                  v-model="cycleForm.symptoms"
                />
                <span>{{ getSymptomLabel(symptom) }}</span>
              </label>
            </div>
          </div>
          
          <div class="form-group">
            <label>备注</label>
            <textarea 
              v-model="cycleForm.notes" 
              placeholder="记录任何需要注意的情况..."
              rows="3"
            ></textarea>
          </div>
          
          <div class="form-actions">
            <button type="button" class="btn secondary" @click="showAddCycle = false">
              取消
            </button>
            <button type="submit" class="btn primary" :disabled="isSubmitting">
              {{ isSubmitting ? '保存中...' : '保存' }}
            </button>
          </div>
        </form>
      </div>
    </div>
    
    <!-- 经期详情弹窗 -->
    <div v-if="selectedDay" class="modal-overlay" @click.self="selectedDay = null">
      <div class="modal-content cycle-detail-modal">
        <h3>经期详情</h3>
        <div v-if="selectedDay.cycle_info" class="cycle-details">
          <div class="detail-item">
            <label>日期:</label>
            <span>{{ formatDate(selectedDay.date) }}</span>
          </div>
          <div class="detail-item">
            <label>流量:</label>
            <span>{{ getFlowLabel(selectedDay.cycle_info.flow_intensity) }}</span>
          </div>
          <div v-if="selectedDay.cycle_info.symptoms && selectedDay.cycle_info.symptoms.length > 0" class="detail-item">
            <label>症状:</label>
            <div class="symptoms-display">
              <span v-for="symptom in selectedDay.cycle_info.symptoms" :key="symptom" class="symptom-tag">
                {{ getSymptomLabel(symptom) }}
              </span>
            </div>
          </div>
          <div v-if="selectedDay.cycle_info.notes" class="detail-item">
            <label>备注:</label>
            <span>{{ selectedDay.cycle_info.notes }}</span>
          </div>
          <div class="detail-item">
            <label>周期ID:</label>
            <span>{{ selectedDay.cycle_info.cycle_id }}</span>
          </div>
        </div>
        
        <div class="detail-actions">
          <button class="btn secondary" @click="editCycle">
            <span class="btn-icon">✏️</span>
            编辑
          </button>
          <button class="btn danger" @click="confirmDeleteCycle">
            <span class="btn-icon">🗑️</span>
            删除此周期
          </button>
          <button class="btn primary" @click="selectedDay = null">关闭</button>
        </div>
      </div>
    </div>

    <!-- 统计信息弹窗 -->
    <div v-if="showStats" class="modal-overlay" @click.self="showStats = false">
      <div class="modal-content stats-modal-expanded">
        <div class="stats-header">
          <h3>周期统计与管理</h3>
          <div class="tabs">
            <button 
              :class="['tab-btn', { active: activeStatsTab === 'overview' }]"
              @click="activeStatsTab = 'overview'"
            >
              📊 统计概览
            </button>
            <button 
              :class="['tab-btn', { active: activeStatsTab === 'cycles' }]"
              @click="activeStatsTab = 'cycles'"
            >
              📅 周期列表
            </button>
          </div>
        </div>
        
        <!-- 统计概览 -->
        <div v-if="activeStatsTab === 'overview'" class="stats-content">
          <div class="stat-item">
            <div class="stat-value">{{ stats.total_cycles }}</div>
            <div class="stat-label">记录周期数</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ stats.avg_cycle_length }}天</div>
            <div class="stat-label">平均周期长度</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ stats.avg_period_length }}天</div>
            <div class="stat-label">平均经期长度</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ getRegularityLabel(stats.regularity) }}</div>
            <div class="stat-label">周期规律性</div>
          </div>
          <div class="stat-item" v-if="stats.last_period">
            <div class="stat-value">{{ formatDate(stats.last_period) }}</div>
            <div class="stat-label">最近经期</div>
          </div>
          <div class="stat-item" v-if="stats.predicted_next">
            <div class="stat-value">{{ formatDate(stats.predicted_next) }}</div>
            <div class="stat-label">预测下次经期</div>
          </div>
        </div>
        
        <!-- 周期列表 -->
        <div v-if="activeStatsTab === 'cycles'" class="cycles-list-content">
          <div v-if="cycleList.length > 0" class="cycles-list">
            <div v-for="(cycle, index) in cycleList" :key="cycle.id" class="cycle-item">
              <div class="cycle-header">
                <div class="cycle-number">第 {{ cycleList.length - index }} 次</div>
                <div class="cycle-meta">
                  <span class="duration-badge" :class="getDurationClass(cycle.duration)">
                    {{ cycle.duration }}天
                  </span>
                  <span v-if="cycle.interval" class="interval-badge">
                    间隔: {{ cycle.interval }}天
                  </span>
                </div>
              </div>
              <div class="cycle-dates">
                <span class="date-range">
                  {{ formatDate(cycle.period_start) }}
                  <template v-if="cycle.period_end">
                    - {{ formatDate(cycle.period_end) }}
                  </template>
                  <template v-else>
                    (进行中)
                  </template>
                </span>
                <span class="date-summary">({{ cycle.duration }}天)</span>
              </div>
              <div v-if="cycle.interval && index > 0" class="cycle-interval">
                <span class="interval-label">间隔:</span>
                <span class="interval-days">{{ cycle.interval }}天</span>
              </div>
              <div v-if="cycle.symptoms.length > 0" class="cycle-symptoms">
                <span v-for="symptom in cycle.symptoms" :key="symptom" class="symptom-mini-tag">
                  {{ getSymptomLabel(symptom) }}
                </span>
              </div>
              <div v-if="cycle.notes" class="cycle-notes">
                {{ cycle.notes }}
              </div>
              <div class="cycle-actions">
                <button class="action-btn-mini edit" @click="editCycleFromList(cycle)">
                  ✏️ 编辑
                </button>
                <button class="action-btn-mini delete" @click="deleteCycleFromList(cycle)">
                  🗑️ 删除
                </button>
              </div>
            </div>
          </div>
          <div v-else class="no-cycles">
            <div class="no-data-icon">📅</div>
            <p>暂无周期记录</p>
            <p>点击"记录经期"开始记录</p>
          </div>
        </div>
        
        <div v-else class="loading">加载中...</div>
        <div class="form-actions">
          <button class="btn primary" @click="showStats = false">关闭</button>
        </div>
      </div>
    </div>
    
    <!-- 删除确认弹窗 -->
    <div v-if="showDeleteConfirm" class="modal-overlay" @click.self="showDeleteConfirm = false">
      <div class="modal-content delete-modal">
        <h3>删除确认</h3>
        <div class="delete-warning">
          <div class="warning-icon">⚠️</div>
          <p>确定要删除这个经期记录吗？</p>
          <p class="warning-text">删除后无法恢复，请谨慎操作。</p>
        </div>
        
        <div class="delete-info" v-if="selectedDay">
          <div class="info-item">
            <label>删除周期ID:</label>
            <span>{{ selectedDay.cycle_info?.cycle_id }}</span>
          </div>
          <div class="info-item">
            <label>经期开始:</label>
            <span>{{ formatDate(selectedDay.date) }}</span>
          </div>
        </div>
        
        <div class="form-actions">
          <button class="btn secondary" @click="showDeleteConfirm = false">
            取消
          </button>
          <button class="btn danger" @click="deleteCycle" :disabled="isDeleting">
            {{ isDeleting ? '删除中...' : '确认删除' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 编辑周期弹窗 -->
    <div v-if="showEditCycle" class="modal-overlay" @click.self="showEditCycle = false">
      <div class="modal-content">
        <h3>编辑经期记录</h3>
        <form @submit.prevent="updateCycle">
          <div class="form-group">
            <label>经期开始日期</label>
            <div class="date-input-group">
              <input type="date" v-model="editForm.period_start" required />
              <button type="button" class="today-btn" @click="setTodayEdit('period_start')">
                今天
              </button>
            </div>
          </div>
          
          <div class="form-group">
            <label>经期结束日期（可选）</label>
            <div class="date-input-group">
              <input type="date" v-model="editForm.period_end" />
              <button type="button" class="today-btn" @click="setTodayEdit('period_end')">
                今天
              </button>
            </div>
          </div>
          
          <div class="form-group">
            <label>流量</label>
            <select v-model="editForm.flow_intensity">
              <option value="light">少量</option>
              <option value="normal">正常</option>
              <option value="heavy">较多</option>
            </select>
          </div>
          
          <div class="form-group">
            <label>症状（可多选）</label>
            <div class="symptoms-list">
              <label v-for="symptom in symptomOptions" :key="symptom" class="symptom-item">
                <input 
                  type="checkbox" 
                  :value="symptom" 
                  v-model="editForm.symptoms"
                />
                <span>{{ getSymptomLabel(symptom) }}</span>
              </label>
            </div>
          </div>
          
          <div class="form-group">
            <label>备注</label>
            <textarea 
              v-model="editForm.notes" 
              placeholder="记录任何需要注意的情况..."
              rows="3"
            ></textarea>
          </div>
          
          <div class="form-actions">
            <button type="button" class="btn secondary" @click="showEditCycle = false">
              取消
            </button>
            <button type="submit" class="btn primary" :disabled="isSubmitting">
              {{ isSubmitting ? '保存中...' : '保存' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 预测信息弹窗 -->
    <div v-if="showPredictions" class="modal-overlay" @click.self="showPredictions = false">
      <div class="modal-content predictions-modal">
        <h3>周期预测</h3>
        <div v-if="predictions.length > 0" class="predictions-content">
          <div v-for="(prediction, index) in predictions" :key="index" class="prediction-item">
            <div class="prediction-header">
              <span class="prediction-number">第 {{ prediction.cycle_number }} 次预测</span>
              <span class="prediction-confidence">
                置信度: {{ Math.round(prediction.confidence * 100) }}%
              </span>
            </div>
            <div class="prediction-dates">
              <div class="date-item">
                <span class="date-label">开始:</span>
                <span class="date-value">{{ formatDate(prediction.period_start) }}</span>
              </div>
              <div class="date-item">
                <span class="date-label">结束:</span>
                <span class="date-value">{{ formatDate(prediction.period_end) }}</span>
              </div>
              <div class="date-item">
                <span class="date-label">经期长度:</span>
                <span class="date-value">{{ prediction.avg_period_length }}天</span>
              </div>
            </div>
          </div>
          
          <div class="prediction-note">
            💡 <strong>温馨提醒:</strong> 预测基于历史数据计算，实际情况可能有所变化。建议关注身体状况，如有异常请及时咨询医生。
          </div>
        </div>
        <div v-else class="no-predictions">
          <p>暂无预测数据</p>
          <p>需要至少记录2个完整周期才能生成预测</p>
        </div>
        <div class="form-actions">
          <button class="btn primary" @click="showPredictions = false">关闭</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import * as api from '@/api'

// 日期相关
const currentYear = ref(new Date().getFullYear())
const currentMonth = ref(new Date().getMonth() + 1)
const weekDays = ['一', '二', '三', '四', '五', '六', '日']

// 弹窗状态
const showAddCycle = ref(false)
const showStats = ref(false)
const showPredictions = ref(false)
const selectedDay = ref(null)
const showDeleteConfirm = ref(false)
const showEditCycle = ref(false)

// 表单数据
const cycleForm = ref({
  period_start: '',
  period_end: '',
  flow_intensity: 'normal',
  symptoms: [],
  notes: ''
})

const symptomOptions = ['cramps', 'headache', 'bloating', 'backache', 'fatigue', 'mood_swings', 'breast_tenderness', 'nausea', 'acne']

// 数据
const calendarDays = ref([])
const stats = ref(null)
const predictions = ref([])
const cycleList = ref([])
const isSubmitting = ref(false)
const isDeleting = ref(false)
const activeStatsTab = ref('overview')  // 'overview' 或 'cycles'

// 编辑表单
const editForm = ref({
  period_start: '',
  period_end: '',
  flow_intensity: 'normal',
  symptoms: [],
  notes: ''
})

// 计算属性
const getSymptomLabel = (symptom) => {
  const labels = {
    cramps: '痛经',
    headache: '头痛',
    bloating: '腹胀',
    backache: '腰痛',
    fatigue: '疲劳',
    mood_swings: '情绪波动',
    breast_tenderness: '胸部胀痛',
    nausea: '恶心',
    acne: '痘痘'
  }
  return labels[symptom] || symptom
}

const getFlowLabel = (flow) => {
  const labels = {
    light: '少量',
    normal: '正常',
    heavy: '较多'
  }
  return labels[flow] || '正常'
}

const getRegularityLabel = (regularity) => {
  const labels = {
    regular: '规律',
    somewhat_regular: '较规律',
    irregular: '不规律',
    insufficient_data: '数据不足',
    unknown: '未知'
  }
  return labels[regularity] || '未知'
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

// 方法
const previousMonth = () => {
  if (currentMonth.value === 1) {
    currentMonth.value = 12
    currentYear.value--
  } else {
    currentMonth.value--
  }
  loadCalendarData()
}

const nextMonth = () => {
  if (currentMonth.value === 12) {
    currentMonth.value = 1
    currentYear.value++
  } else {
    currentMonth.value++
  }
  loadCalendarData()
}

const loadCalendarData = async () => {
  try {
    const response = await api.getMenstrualCalendar(currentYear.value, currentMonth.value)
    if (response.success) {
      calendarDays.value = response.data.days
      stats.value = response.data.stats
    }
  } catch (e) {
    console.error('加载日历数据失败:', e)
  }
}

const loadStats = async () => {
  try {
    const response = await api.getMenstrualStats()
    if (response.success) {
      stats.value = response.data
    }
  } catch (e) {
    console.error('加载统计数据失败:', e)
  }
}

const loadCycleList = async () => {
  try {
    const response = await api.getMenstrualCycleList()
    if (response.success) {
      cycleList.value = response.data.cycles
    }
  } catch (e) {
    console.error('加载周期列表失败:', e)
  }
}

const loadPredictions = async () => {
  try {
    const response = await api.getMenstrualPredictions()
    if (response.success) {
      predictions.value = response.data.predictions
    }
  } catch (e) {
    console.error('加载预测数据失败:', e)
  }
}

const addCycle = async () => {
  isSubmitting.value = true
  
  try {
    const response = await api.addMenstrualCycle(cycleForm.value)
    if (response.success) {
      showAddCycle.value = false
      // 重置表单
      cycleForm.value = {
        period_start: '',
        period_end: '',
        flow_intensity: 'normal',
        symptoms: [],
        notes: ''
      }
      // 重新加载数据
      await loadCalendarData()
      await loadStats()
      await loadCycleList()
    } else {
      alert('添加失败: ' + (response.error || '未知错误'))
    }
  } catch (e) {
    alert('添加失败: ' + e.message)
  } finally {
    isSubmitting.value = false
  }
}

const selectDay = (day) => {
  if (day.is_period && day.cycle_info) {
    // 显示经期详情
    selectedDay.value = day
  }
}

const editCycle = () => {
  if (selectedDay.value?.cycle_info) {
    // 填充编辑表单
    const info = selectedDay.value.cycle_info
    
    // 先获取完整的周期数据
    loadCycleDetails(info.cycle_id)
  }
}

const loadCycleDetails = async (cycleId) => {
  try {
    const response = await api.getMenstrualCycles()
    if (response.success) {
      const cycles = response.data
      const cycle = cycles.find(c => c.id === cycleId)
      
      if (cycle) {
        editForm.value = {
          period_start: cycle.period_start,
          period_end: cycle.period_end || '',
          flow_intensity: cycle.flow_intensity || 'normal',
          symptoms: cycle.symptoms || [],
          notes: cycle.notes || ''
        }
        editForm.value.cycleId = cycleId  // 添加ID用于更新
        showEditCycle.value = true
        selectedDay.value = null
      }
    }
  } catch (e) {
    console.error('加载周期详情失败:', e)
    alert('加载周期详情失败: ' + e.message)
  }
}

const updateCycle = async () => {
  isSubmitting.value = true
  
  try {
    const cycleId = editForm.value.cycleId
    const updateData = { ...editForm.value }
    delete updateData.cycleId  // 移除ID字段
    
    const response = await api.updateMenstrualCycle(cycleId, updateData)
    if (response.success) {
      showEditCycle.value = false
      // 重置表单
      editForm.value = {
        period_start: '',
        period_end: '',
        flow_intensity: 'normal',
        symptoms: [],
        notes: ''
      }
      // 重新加载数据
      await loadCalendarData()
      await loadStats()
      await loadCycleList()
    } else {
      alert('更新失败: ' + (response.error || '未知错误'))
    }
  } catch (e) {
    alert('更新失败: ' + e.message)
  } finally {
    isSubmitting.value = false
  }
}

const confirmDeleteCycle = () => {
  if (selectedDay.value?.cycle_info) {
    showDeleteConfirm.value = true
  }
}

const deleteCycle = async () => {
  isDeleting.value = true
  
  try {
    const cycleId = selectedDay.value.cycle_info.cycle_id
    const response = await api.deleteMenstrualCycle(cycleId)
    
    if (response.success) {
      showDeleteConfirm.value = false
      selectedDay.value = null
      // 重新加载数据
      await loadCalendarData()
      await loadStats()
      await loadPredictions()
      await loadCycleList()
    } else {
      alert('删除失败: ' + (response.error || '未知错误'))
    }
  } catch (e) {
    alert('删除失败: ' + e.message)
  } finally {
    isDeleting.value = false
  }
}

const setToday = (field) => {
  const today = new Date().toISOString().split('T')[0]
  cycleForm.value[field] = today
}

const setTodayEdit = (field) => {
  const today = new Date().toISOString().split('T')[0]
  editForm.value[field] = today
}

const getDurationClass = (duration) => {
  if (duration <= 3) return 'short'
  if (duration <= 7) return 'normal'
  return 'long'
}

const editCycleFromList = (cycle) => {
  selectedDay.value = {
    date: cycle.period_start,
    cycle_info: {
      cycle_id: cycle.id,
      flow_intensity: cycle.flow_intensity,
      symptoms: cycle.symptoms,
      notes: cycle.notes
    }
  }
  editCycle()
}

const deleteCycleFromList = (cycle) => {
  selectedDay.value = {
    date: cycle.period_start,
    cycle_info: {
      cycle_id: cycle.id
    }
  }
  confirmDeleteCycle()
}

// 初始化
onMounted(async () => {
  await loadCalendarData()
  await loadStats()
  await loadPredictions()
  await loadCycleList()
})
</script>

<style scoped>
.menstrual-page {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 30px;
}

.page-title {
  font-size: 28px;
  font-weight: 600;
  color: #d63384;
  margin-bottom: 8px;
}

.page-desc {
  color: #6c757d;
  font-size: 16px;
}

.quick-actions {
  display: flex;
  gap: 12px;
  margin-bottom: 30px;
  justify-content: center;
  flex-wrap: wrap;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  border: none;
  border-radius: 24px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn.primary {
  background: linear-gradient(135deg, #d63384, #ff6b9d);
  color: white;
}

.action-btn.secondary {
  background: #f8f9fa;
  color: #495057;
  border: 1px solid #dee2e6;
}

.action-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.btn-icon {
  font-size: 16px;
}

.calendar-nav {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 12px;
}

.nav-btn {
  background: white;
  border: 1px solid #dee2e6;
  width: 40px;
  height: 40px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
}

.nav-btn:hover {
  background: #e9ecef;
}

.current-month {
  font-size: 18px;
  font-weight: 600;
  color: #495057;
}

.calendar-container {
  background: white;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  overflow: hidden;
  margin-bottom: 20px;
}

.calendar-header {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  background: #f8f9fa;
  border-bottom: 1px solid #dee2e6;
}

.weekday {
  padding: 15px;
  text-align: center;
  font-weight: 600;
  color: #6c757d;
  font-size: 14px;
}

.calendar-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
}

.calendar-day {
  min-height: 80px;
  padding: 8px;
  border-right: 1px solid #f1f3f4;
  border-bottom: 1px solid #f1f3f4;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.calendar-day:hover {
  background: #f8f9fa;
}

.calendar-day.is-weekend {
  background: #fafafa;
}

.calendar-day.is-period {
  background: #ffeef8;
  border: 2px solid #d63384;
}

.calendar-day.is-predicted {
  background: #fff7e6;
  border: 2px dashed #ffc107;
}

.calendar-day.is-today {
  background: #e7f5ff;
  border: 2px solid #339af0;
}

.day-number {
  font-weight: 500;
  color: #495057;
  margin-bottom: 4px;
}

.day-indicators {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
}

.day-indicators span {
  font-size: 12px;
}

.legend {
  display: flex;
  gap: 20px;
  justify-content: center;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 12px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: #6c757d;
}

.legend-indicator {
  font-size: 16px;
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
}

.modal-content {
  background: white;
  border-radius: 16px;
  padding: 30px;
  max-width: 500px;
  width: 100%;
  max-height: 80vh;
  overflow-y: auto;
}

.modal-content h3 {
  margin: 0 0 20px 0;
  font-size: 20px;
  font-weight: 600;
  color: #495057;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: #495057;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  font-size: 14px;
}

.date-input-group {
  display: flex;
  gap: 8px;
}

.date-input-group input {
  flex: 1;
}

.today-btn {
  background: #6c757d;
  color: white;
  border: none;
  padding: 10px 15px;
  border-radius: 8px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.today-btn:hover {
  background: #5a6268;
  transform: translateY(-1px);
}

.form-group textarea {
  resize: vertical;
}

.symptoms-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}

.symptom-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  cursor: pointer;
}

.symptom-item input {
  width: auto;
}

.form-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 8px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn.primary {
  background: #d63384;
  color: white;
}

.btn.secondary {
  background: #6c757d;
  color: white;
}

.btn:hover:not(:disabled) {
  transform: translateY(-1px);
}

.btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 统计弹窗样式 */
.stats-modal-expanded {
  max-width: 900px;
  max-height: 90vh;
}

.stats-header {
  margin-bottom: 20px;
}

.tabs {
  display: flex;
  gap: 10px;
  border-bottom: 2px solid #f1f3f4;
  margin-bottom: 20px;
}

.tab-btn {
  padding: 10px 20px;
  border: none;
  background: none;
  color: #6c757d;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  border-bottom: 3px solid transparent;
  margin-bottom: -2px;
}

.tab-btn.active {
  color: #d63384;
  border-bottom-color: #d63384;
}

.tab-btn:hover:not(.active) {
  color: #495057;
  background: #f8f9fa;
}

.stats-content {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #d63384;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: #6c757d;
}

/* 预测弹窗样式 */
.predictions-modal {
  max-width: 700px;
}

.prediction-item {
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  margin-bottom: 15px;
}

.prediction-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.prediction-number {
  font-weight: 600;
  color: #495057;
}

.prediction-confidence {
  font-size: 14px;
  color: #6c757d;
}

.prediction-dates {
  display: grid;
  gap: 8px;
}

.date-item {
  display: flex;
  justify-content: space-between;
  padding: 8px 12px;
  background: white;
  border-radius: 6px;
}

.date-label {
  font-weight: 500;
  color: #6c757d;
}

.date-value {
  font-weight: 600;
  color: #495057;
}

.prediction-note {
  margin-top: 20px;
  padding: 15px;
  background: #fff7e6;
  border-left: 4px solid #ffc107;
  border-radius: 4px;
  font-size: 14px;
  line-height: 1.5;
}

.no-predictions {
  text-align: center;
  padding: 40px 20px;
  color: #6c757d;
}

/* 周期列表样式 */
.cycles-list-content {
  max-height: 500px;
  overflow-y: auto;
  padding: 10px 0;
}

.cycles-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.cycle-item {
  background: #f8f9fa;
  border: 1px solid #dee2e6;
  border-radius: 12px;
  padding: 20px;
  transition: all 0.3s ease;
}

.cycle-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.cycle-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.cycle-number {
  font-weight: 600;
  color: #495057;
  font-size: 16px;
}

.cycle-meta {
  display: flex;
  gap: 10px;
}

.duration-badge {
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.duration-badge.short {
  background: #d4edda;
  color: #155724;
}

.duration-badge.normal {
  background: #cce5ff;
  color: #004085;
}

.duration-badge.long {
  background: #f8d7da;
  color: #721c24;
}

.interval-badge {
  padding: 4px 8px;
  background: #fff3cd;
  color: #856404;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.cycle-dates {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
  padding: 8px 12px;
  background: white;
  border-radius: 8px;
}

.date-range {
  font-weight: 600;
  color: #495057;
}

.date-summary {
  color: #6c757d;
  font-size: 14px;
}

.cycle-interval {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.interval-label {
  color: #6c757d;
  font-size: 14px;
}

.interval-days {
  font-weight: 600;
  color: #495057;
  background: #e9ecef;
  padding: 4px 8px;
  border-radius: 6px;
}

.cycle-symptoms {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}

.symptom-mini-tag {
  background: #e9ecef;
  color: #495057;
  padding: 2px 6px;
  border-radius: 8px;
  font-size: 11px;
}

.cycle-notes {
  background: white;
  padding: 10px;
  border-radius: 6px;
  color: #6c757d;
  font-size: 14px;
  margin-bottom: 12px;
  font-style: italic;
}

.cycle-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
}

.action-btn-mini {
  padding: 6px 12px;
  border: none;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.action-btn-mini.edit {
  background: #007bff;
  color: white;
}

.action-btn-mini.edit:hover {
  background: #0056b3;
}

.action-btn-mini.delete {
  background: #dc3545;
  color: white;
}

.action-btn-mini.delete:hover {
  background: #c82333;
}

.no-cycles {
  text-align: center;
  padding: 60px 20px;
  color: #6c757d;
}

.no-data-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.loading {
  text-align: center;
  padding: 40px;
  color: #6c757d;
}

/* 经期详情弹窗样式 */
.cycle-detail-modal {
  max-width: 500px;
}

.cycle-details {
  margin-bottom: 20px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #f1f3f4;
}

.detail-item:last-child {
  border-bottom: none;
}

.detail-item label {
  font-weight: 500;
  color: #6c757d;
}

.detail-item span {
  font-weight: 600;
  color: #495057;
}

.symptoms-display {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.symptom-tag {
  background: #e9ecef;
  color: #495057;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
}

.detail-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
}

.btn.danger {
  background: #dc3545;
  color: white;
}

.btn.danger:hover:not(:disabled) {
  background: #c82333;
}

/* 删除确认弹窗样式 */
.delete-modal {
  max-width: 400px;
}

.delete-warning {
  text-align: center;
  margin: 20px 0;
}

.warning-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.warning-text {
  color: #dc3545;
  font-size: 14px;
  margin-top: 8px;
}

.delete-info {
  background: #f8f9fa;
  padding: 15px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.info-item:last-child {
  margin-bottom: 0;
}

@media (max-width: 768px) {
  .quick-actions {
    flex-direction: column;
  }
  
  .action-btn {
    width: 100%;
    justify-content: center;
  }
  
  .stats-content {
    grid-template-columns: 1fr;
  }
  
  .symptoms-list {
    grid-template-columns: 1fr;
  }
  
  .calendar-day {
    min-height: 60px;
  }
}
</style>
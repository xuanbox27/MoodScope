<template>
  <div class="calendar-page">
    <h1 class="page-title">情绪日历</h1>
    <p class="page-desc">回顾每一天的心情变化</p>
    
    <!-- Month Selector -->
    <div class="month-selector">
      <button class="month-btn" @click="changeMonth(-1)">←</button>
      <span class="current-month">{{ currentYear }}年 {{ currentMonth }}月</span>
      <button class="month-btn" @click="changeMonth(1)">→</button>
    </div>
    
    <!-- Calendar Grid -->
    <div class="calendar-container">
      <!-- Weekday Headers -->
      <div class="weekday-row">
        <span v-for="day in weekdays" :key="day" class="weekday">{{ day }}</span>
      </div>
      
      <!-- Calendar Days -->
      <div class="days-grid">
        <div
          v-for="(day, index) in calendarDays"
          :key="index"
          class="day-cell"
          :class="{
            'empty': !day.date,
            'has-data': day.hasData,
            'today': day.isToday
          }"
          :style="{ backgroundColor: day.color }"
          @click="selectDay(day)"
        >
          <span class="day-number">{{ day.dayNum }}</span>
          <span class="day-emoji" v-if="day.emoji">{{ day.emoji }}</span>
        </div>
      </div>
    </div>
    
    <!-- Legend -->
    <div class="legend">
      <div class="legend-item" v-for="item in legendItems" :key="item.color">
        <span class="legend-color" :style="{ backgroundColor: item.color }"></span>
        <span class="legend-label">{{ item.label }}</span>
      </div>
    </div>
    
    <!-- Selected Day Details -->
    <transition name="slide">
      <div class="day-details" v-if="selectedDay">
        <div class="details-header">
          <span class="details-date">{{ formatSelectedDate }}</span>
          <span class="details-emoji">{{ selectedDay.emoji }}</span>
        </div>
        <div class="details-content" v-if="selectedDay.entry">
          <p class="details-summary">{{ selectedDay.entry.summary }}</p>
          <p class="details-suggestion">💌 {{ selectedDay.entry.suggestion }}</p>
        </div>
        <div class="no-data" v-else>
          <span class="no-data-icon">📝</span>
          <p>这天还没有日记</p>
          <router-link :to="`/write?date=${selectedDay.date}`" class="btn btn-primary">
            写日记
          </router-link>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useDiaryStore } from '@/stores/diary'

const store = useDiaryStore()

const weekdays = ['一', '二', '三', '四', '五', '六', '日']
const legendItems = [
  { label: '喜悦', color: '#22c55e' },
  { label: '平静', color: '#64748b' },
  { label: '消极', color: '#ef4444' },
  { label: '无记录', color: '#f1f5f9' }
]

const currentYear = ref(new Date().getFullYear())
const currentMonth = ref(new Date().getMonth() + 1)
const selectedDay = ref(null)

const calendarDays = computed(() => {
  const days = []
  const firstDay = new Date(currentYear.value, currentMonth.value - 1, 1)
  const lastDay = new Date(currentYear.value, currentMonth.value, 0)
  const startDay = firstDay.getDay() || 7
  const today = new Date()
  
  // Add empty cells for days before the first day of month
  for (let i = 1; i < startDay; i++) {
    days.push({ date: null, dayNum: '', hasData: false })
  }
  
  // Add days of the month
  const heatmapData = store.heatmapData.reduce((acc, d) => {
    acc[d.date] = d
    return acc
  }, {})
  
  for (let i = 1; i <= lastDay.getDate(); i++) {
    const dateStr = `${currentYear.value}-${String(currentMonth.value).padStart(2, '0')}-${String(i).padStart(2, '0')}`
    const heatmapDay = heatmapData[dateStr]
    const isToday = today.getFullYear() === currentYear.value && 
                    today.getMonth() + 1 === currentMonth.value && 
                    today.getDate() === i
    
    days.push({
      date: dateStr,
      dayNum: i,
      hasData: !!heatmapDay?.emotion,
      emotion: heatmapDay?.emotion,
      emoji: heatmapDay?.emotion ? getEmoji(heatmapDay.emotion) : null,
      color: heatmapDay?.color || '#f1f5f9',
      entry: heatmapDay
    })
  }
  
  return days
})

const formatSelectedDate = computed(() => {
  if (!selectedDay.value?.date) return ''
  const date = new Date(selectedDay.value.date)
  return `${currentYear.value}年${currentMonth.value}月${date.getDate()}日`
})

const getEmoji = (emotion) => {
  const emojis = {
    '喜悦': '☀️',
    '平静': '⛅',
    '焦虑': '🌧️',
    '低落': '🌧️',
    '愤怒': '⚡',
    '疲惫': '💤',
    '感恩': '💖',
    '期待': '🎉'
  }
  return emojis[emotion] || '📝'
}

const changeMonth = (delta) => {
  currentMonth.value += delta
  if (currentMonth.value > 12) {
    currentMonth.value = 1
    currentYear.value++
  } else if (currentMonth.value < 1) {
    currentMonth.value = 12
    currentYear.value--
  }
  loadHeatmap()
}

const selectDay = (day) => {
  if (day.date) {
    selectedDay.value = day
  }
}

const loadHeatmap = async () => {
  await store.fetchHeatmapData(currentYear.value, currentMonth.value)
}

watch([currentYear, currentMonth], loadHeatmap)

onMounted(loadHeatmap)
</script>

<style scoped>
.calendar-page {
  max-width: 900px;
  margin: 0 auto;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 8px;
}

.page-desc {
  font-size: 15px;
  color: #64748b;
  margin-bottom: 30px;
}

.month-selector {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
  margin-bottom: 30px;
}

.month-btn {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: white;
  border: none;
  font-size: 18px;
  cursor: pointer;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
}

.month-btn:hover {
  background: #667eea;
  color: white;
}

.current-month {
  font-size: 20px;
  font-weight: 600;
  color: #1e293b;
  min-width: 150px;
  text-align: center;
}

.calendar-container {
  background: white;
  border-radius: 24px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.weekday-row {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  margin-bottom: 12px;
}

.weekday {
  text-align: center;
  font-size: 13px;
  font-weight: 600;
  color: #64748b;
  padding: 8px;
}

.days-grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 8px;
}

.day-cell {
  aspect-ratio: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.day-cell:hover:not(.empty) {
  transform: scale(1.08);
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.15);
}

.day-cell.today {
  box-shadow: 0 0 0 2px #667eea;
}

.day-number {
  font-size: 14px;
  font-weight: 500;
  color: #64748b;
}

.day-emoji {
  font-size: 20px;
  margin-top: 2px;
}

.legend {
  display: flex;
  justify-content: center;
  gap: 24px;
  margin-top: 24px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 8px;
}

.legend-color {
  width: 16px;
  height: 16px;
  border-radius: 4px;
}

.legend-label {
  font-size: 13px;
  color: #64748b;
}

.day-details {
  margin-top: 30px;
  background: white;
  border-radius: 20px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.details-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.details-date {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
}

.details-emoji {
  font-size: 40px;
}

.details-summary {
  font-size: 15px;
  color: #475569;
  line-height: 1.7;
  margin-bottom: 12px;
}

.details-suggestion {
  font-size: 14px;
  color: #831843;
  padding: 12px;
  background: rgba(236, 72, 153, 0.1);
  border-radius: 12px;
}

.no-data {
  text-align: center;
  padding: 20px;
}

.no-data-icon {
  font-size: 48px;
  margin-bottom: 12px;
  display: block;
}

.no-data p {
  font-size: 15px;
  color: #64748b;
  margin-bottom: 16px;
}

.slide-enter-active,
.slide-leave-active {
  transition: all 0.4s ease;
}

.slide-enter-from,
.slide-leave-to {
  opacity: 0;
  transform: translateY(20px);
}
</style>

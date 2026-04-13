<template>
  <div class="stats-page">
    <h1 class="page-title">数据统计</h1>
    <p class="page-desc">了解你的情绪变化趋势</p>
    
    <!-- Stats Cards -->
    <div class="stats-grid" v-if="stats">
      <div class="stat-card">
        <div class="stat-icon blue">📖</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalEntries || 0 }}</div>
          <div class="stat-label">本周日记</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon pink">💖</div>
        <div class="stat-content">
          <div class="stat-value">{{ formatPercent(stats.avgSentiment) }}</div>
          <div class="stat-label">情绪指数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon orange">🏃</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.exerciseCount || 0 }}</div>
          <div class="stat-label">运动次数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green">⏱️</div>
        <div class="stat-content">
          <div class="stat-value">{{ stats.totalExerciseMinutes || 0 }}</div>
          <div class="stat-label">运动时长(分钟)</div>
        </div>
      </div>
    </div>
    
    <!-- Insight -->
    <div class="insight-card" v-if="stats && stats.insight">
      <div class="insight-header">
        <span class="insight-icon">💡</span>
        <span class="insight-title">本周洞察</span>
      </div>
      <p class="insight-text">{{ stats.insight }}</p>
    </div>
    
    <!-- Chart Section -->
    <div class="chart-section">
      <h2 class="section-title">情绪趋势</h2>
      <div class="chart-container">
        <canvas ref="trendChart"></canvas>
      </div>
    </div>
    
    <!-- Emotion Distribution -->
    <div class="chart-section">
      <h2 class="section-title">情绪分布</h2>
      <div class="chart-container">
        <canvas ref="emotionChart"></canvas>
      </div>
    </div>
    
    <!-- Keywords -->
    <div class="keywords-section" v-if="stats && stats.keywords?.length">
      <h2 class="section-title">高频话题</h2>
      <div class="keywords-cloud">
        <span
          v-for="(keyword, index) in stats.keywords"
          :key="keyword"
          class="keyword-item"
          :style="{ fontSize: getKeywordSize(index) }"
        >
          {{ keyword }}
        </span>
      </div>
    </div>
    
    <!-- Entries List -->
    <div class="entries-section" v-if="entries.length">
      <h2 class="section-title">所有日记</h2>
      <div class="entries-list">
        <div
          v-for="entry in entries"
          :key="entry.id"
          class="entry-item"
          @click="viewEntry(entry)"
        >
          <div class="entry-emoji">{{ entry.emotion_emoji || '📝' }}</div>
          <div class="entry-content">
            <div class="entry-date">{{ formatDate(entry.date) }}</div>
            <div class="entry-summary">{{ entry.summary }}</div>
          </div>
          <div class="entry-score">
            <span class="score-badge" :class="getScoreClass(entry.sentiment_score)">
              {{ formatPercent(entry.sentiment_score) }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useDiaryStore } from '@/stores/diary'
import { Chart, registerables } from 'chart.js'

Chart.register(...registerables)

const store = useDiaryStore()
const router = useRouter()

const trendChart = ref(null)
const emotionChart = ref(null)
let trendChartInstance = null
let emotionChartInstance = null

const stats = computed(() => store.weeklyStats)
const entries = computed(() => store.entries)

const formatPercent = (value) => {
  return `${Math.round((value || 0) * 100)}%`
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

const getKeywordSize = (index) => {
  const sizes = ['22px', '20px', '18px', '16px', '15px', '14px']
  return sizes[index % sizes.length]
}

const getScoreClass = (score) => {
  if (score >= 0.6) return 'positive'
  if (score >= 0.4) return 'neutral'
  return 'negative'
}

const viewEntry = (entry) => {
  router.push(`/entry/${entry.id}`)
}

const initCharts = () => {
  // Trend Chart
  if (trendChart.value && store.trendData.length > 0) {
    if (trendChartInstance) {
      trendChartInstance.destroy()
    }
    
    const labels = store.trendData.map(d => {
      const date = new Date(d.date)
      return `${date.getMonth() + 1}/${date.getDate()}`
    })
    
    const data = store.trendData.map(d => d.avg_score)
    
    trendChartInstance = new Chart(trendChart.value, {
      type: 'line',
      data: {
        labels,
        datasets: [{
          label: '情绪分数',
          data,
          borderColor: '#667eea',
          backgroundColor: 'rgba(102, 126, 234, 0.1)',
          fill: true,
          tension: 0.4,
          pointBackgroundColor: '#667eea',
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          pointRadius: 4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            display: false
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 1,
            ticks: {
              callback: (value) => `${value * 100}%`
            }
          }
        }
      }
    })
  }
  
  // Emotion Chart
  if (emotionChart.value && stats.value?.emotions) {
    if (emotionChartInstance) {
      emotionChartInstance.destroy()
    }
    
    const labels = Object.keys(stats.value.emotions)
    const data = Object.values(stats.value.emotions)
    
    const colors = {
      '喜悦': '#22c55e',
      '平静': '#64748b',
      '焦虑': '#ef4444',
      '低落': '#3b82f6',
      '愤怒': '#f97316',
      '疲惫': '#a855f7',
      '感恩': '#ec4899',
      '期待': '#eab308'
    }
    
    const bgColors = labels.map(l => colors[l] || '#64748b')
    
    emotionChartInstance = new Chart(emotionChart.value, {
      type: 'doughnut',
      data: {
        labels,
        datasets: [{
          data,
          backgroundColor: bgColors,
          borderWidth: 0
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: 'right',
            labels: {
              usePointStyle: true,
              padding: 20
            }
          }
        }
      }
    })
  }
}

watch(() => store.trendData, initCharts, { deep: true })

onMounted(async () => {
  await Promise.all([
    store.fetchEntries(),
    store.fetchWeeklyStats(),
    store.fetchTrendData()
  ])
  
  setTimeout(initCharts, 100)
})

onUnmounted(() => {
  if (trendChartInstance) trendChartInstance.destroy()
  if (emotionChartInstance) emotionChartInstance.destroy()
})
</script>

<style scoped>
.stats-page {
  max-width: 1000px;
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: white;
  border-radius: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.stat-icon {
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 14px;
  font-size: 24px;
}

.stat-icon.blue { background: linear-gradient(135deg, #dbeafe, #bfdbfe); }
.stat-icon.pink { background: linear-gradient(135deg, #fce7f3, #fbcfe8); }
.stat-icon.orange { background: linear-gradient(135deg, #ffedd5, #fed7aa); }
.stat-icon.green { background: linear-gradient(135deg, #dcfce7, #bbf7d0); }

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1e293b;
}

.stat-label {
  font-size: 13px;
  color: #64748b;
  margin-top: 4px;
}

.insight-card {
  padding: 20px;
  background: linear-gradient(135deg, #fef9c3, #fef3c7);
  border-radius: 16px;
  margin-bottom: 24px;
  border-left: 4px solid #eab308;
}

.insight-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
}

.insight-icon {
  font-size: 20px;
}

.insight-title {
  font-size: 15px;
  font-weight: 600;
  color: #92400e;
}

.insight-text {
  font-size: 14px;
  color: #78350f;
  line-height: 1.6;
}

.chart-section {
  background: white;
  border-radius: 20px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 20px;
}

.chart-container {
  height: 250px;
}

.keywords-section {
  background: white;
  border-radius: 20px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.keywords-cloud {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
}

.keyword-item {
  padding: 10px 20px;
  background: linear-gradient(135deg, #dbeafe, #e0e7ff);
  color: #4338ca;
  border-radius: 25px;
  font-weight: 500;
  transition: all 0.3s ease;
}

.keyword-item:hover {
  transform: scale(1.1);
  box-shadow: 0 4px 15px rgba(99, 102, 241, 0.3);
}

.entries-section {
  background: white;
  border-radius: 20px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.entries-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.entry-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 14px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.entry-item:hover {
  background: #f1f5f9;
  transform: translateX(4px);
}

.entry-emoji {
  font-size: 32px;
}

.entry-content {
  flex: 1;
}

.entry-date {
  font-size: 13px;
  color: #94a3b8;
  margin-bottom: 4px;
}

.entry-summary {
  font-size: 14px;
  color: #475569;
}

.score-badge {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.score-badge.positive {
  background: rgba(34, 197, 94, 0.15);
  color: #22c55e;
}

.score-badge.neutral {
  background: rgba(100, 116, 139, 0.15);
  color: #64748b;
}

.score-badge.negative {
  background: rgba(239, 68, 68, 0.15);
  color: #ef4444;
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>

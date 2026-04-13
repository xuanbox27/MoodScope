<template>
  <div class="home">
    <!-- Header Section -->
    <header class="header">
      <div class="header-content">
        <div class="header-left">
          <h1 class="greeting">{{ greeting }}</h1>
          <p class="date">{{ formattedDate }}</p>
        </div>
        <div class="header-right" v-if="store.recentEntries.length > 0">
          <div class="today-emotion">
            <span class="emotion-emoji">{{ store.recentEntries[0].emotion_emoji || '😊' }}</span>
            <span class="emotion-label">今天</span>
          </div>
        </div>
      </div>
    </header>
    
    <!-- Quick Stats -->
    <section class="stats-row">
      <div class="stat-card clickable" @click="goToStats">
        <div class="stat-icon">📖</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats?.total_entries || 0 }}</div>
          <div class="stat-label">本周日记</div>
        </div>
      </div>
      <div class="stat-card clickable" @click="goToStats">
        <div class="stat-icon">💖</div>
        <div class="stat-info">
          <div class="stat-value">{{ formatPercent(stats?.avg_sentiment) }}</div>
          <div class="stat-label">情绪指数</div>
        </div>
      </div>
      <div class="stat-card clickable" @click="goToStats">
        <div class="stat-icon">🏃</div>
        <div class="stat-info">
          <div class="stat-value">{{ stats?.exercise_count || 0 }}</div>
          <div class="stat-label">运动次数</div>
        </div>
      </div>
    </section>
    
    <!-- Quick Actions -->
    <section class="actions-section">
      <h2 class="section-title">快捷操作</h2>
      <div class="action-cards">
        <router-link to="/write" class="action-card">
          <div class="action-icon">✏️</div>
          <div class="action-text">
            <div class="action-title">写日记</div>
            <div class="action-desc">记录今天的心情</div>
          </div>
          <div class="action-arrow">→</div>
        </router-link>
        <router-link to="/stats" class="action-card">
          <div class="action-icon">📊</div>
          <div class="action-text">
            <div class="action-title">看统计</div>
            <div class="action-desc">了解情绪趋势</div>
          </div>
          <div class="action-arrow">→</div>
        </router-link>
        <router-link to="/calendar" class="action-card">
          <div class="action-icon">📅</div>
          <div class="action-text">
            <div class="action-title">翻日历</div>
            <div class="action-desc">回顾美好时光</div>
          </div>
          <div class="action-arrow">→</div>
        </router-link>
        <router-link to="/menstrual" class="action-card">
          <div class="action-icon">🌸</div>
          <div class="action-text">
            <div class="action-title">月经日历</div>
            <div class="action-desc">周期预测，健康关怀</div>
          </div>
          <div class="action-arrow">→</div>
        </router-link>
      </div>
    </section>
    
    <!-- Recent Entries -->
    <section class="entries-section" v-if="store.entries.length > 0">
      <div class="section-header">
        <h2 class="section-title">最近的日记</h2>
        <div class="header-actions">
          <button 
            v-if="selectedEntries.length > 0" 
            class="delete-selected-btn"
            @click="deleteSelected"
          >
            🗑️ 删除选中 ({{ selectedEntries.length }})
          </button>
          <button 
            class="select-mode-btn"
            @click="selectMode = !selectMode"
          >
            {{ selectMode ? '取消选择' : '选择模式' }}
          </button>
        </div>
      </div>
      <div class="entries-grid">
        <div 
          v-for="(entry, index) in store.entries" 
          :key="entry.id"
          class="polaroid-card"
          :class="{ 'selected': selectedEntries.includes(entry.id) }"
          :style="{ animationDelay: `${index * 0.1}s` }"
          @click="handleEntryClick(entry)"
        >
          <div class="select-checkbox" v-if="selectMode">
            <span v-if="selectedEntries.includes(entry.id)">✅</span>
            <span v-else>⬜</span>
          </div>
          <div class="polaroid-photo">
            <div class="photo-placeholder" v-if="!getPhotoList(entry).length">
              <span class="photo-emoji">{{ entry.emotion_emoji || '📝' }}</span>
            </div>
            <div 
              v-else 
              class="polaroid-wrapper"
              @click.stop="openPhotoViewer(getPhotoList(entry), 0)"
            >
              <div class="photos-polaroid" :class="`photos-${getPhotoList(entry).length}`">
                <div 
                  v-for="(photo, idx) in getPhotoList(entry).slice(0, 4)" 
                  :key="idx"
                  class="polaroid-item"
                  :style="{ 
                    '--delay': `${idx * 0.1}s`,
                    '--offset-x': idx % 2 === 0 ? '-8px' : '8px',
                    '--offset-y': idx < 2 ? '-8px' : '8px'
                  }"
                >
                  <img :src="photo" :alt="`照片 ${idx + 1}`" />
                </div>
              </div>
            </div>
            <div class="photo-overlay" v-if="getPhotoList(entry).length > 0">
              <span class="emotion-badge">{{ entry.emotion_emoji }}</span>
              <span class="photo-count" v-if="getPhotoList(entry).length > 1">{{ getPhotoList(entry).length }}张</span>
            </div>
          </div>
          <div class="polaroid-info">
            <div class="polaroid-date">{{ formatDate(entry.date) }}</div>
            <div class="polaroid-summary">{{ entry.summary }}</div>
          </div>
        </div>
      </div>
    </section>
    
    <!-- Empty State -->
    <section class="empty-state" v-else>
      <div class="empty-icon">📔</div>
      <h3 class="empty-title">还没有日记</h3>
      <p class="empty-desc">开始记录你的第一篇日记，<br>了解自己的情绪吧！</p>
      <router-link to="/write" class="btn btn-primary">
        ✏️ 写第一篇日记
      </router-link>
    </section>
    
    <!-- Insight Card -->
    <section class="insight-section" v-if="stats && stats.insight">
      <div class="insight-card">
        <div class="insight-header">
          <span class="insight-icon">💡</span>
          <span class="insight-title">MoodScope洞察</span>
        </div>
        <p class="insight-text">{{ stats.insight }}</p>
      </div>
    </section>

    <!-- Daily Quote -->
    <section class="quote-section" v-if="dailyQuote">
      <div class="quote-card">
        <div class="quote-icon">✨</div>
        <blockquote class="quote-text">{{ dailyQuote.text }}</blockquote>
        <cite class="quote-author">— {{ dailyQuote.author }}</cite>
      </div>
    </section>

    <!-- Photo Viewer Modal -->
    <transition name="fade">
      <div class="photo-viewer" v-if="viewerVisible" @click="closeViewer">
        <div class="viewer-close">×</div>
        <div class="viewer-content" @click.stop>
          <div class="viewer-photos" :class="{ 'scatter': viewerScatter }">
            <div 
              v-for="(photo, idx) in viewerPhotos" 
              :key="idx"
              class="viewer-photo"
              :style="getViewerStyle(idx)"
              @click="nextPhoto"
            >
              <img :src="photo" :alt="`照片 ${idx + 1}`" />
            </div>
          </div>
          <div class="viewer-nav">
            <button class="nav-btn" @click.stop="prevPhoto">‹</button>
            <span class="viewer-counter">{{ viewerIndex + 1 }} / {{ viewerPhotos.length }}</span>
            <button class="nav-btn" @click.stop="nextPhoto">›</button>
          </div>
          <button class="scatter-btn" @click.stop="toggleScatter">
            {{ viewerScatter ? '🔄 收起' : '✨ 散开' }}
          </button>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useDiaryStore } from '@/stores/diary'
import { useRouter } from 'vue-router'
import * as api from '@/api'

const store = useDiaryStore()
const router = useRouter()

const selectMode = ref(false)
const selectedEntries = ref([])

const stats = computed(() => store.weeklyStats)

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 12) return '早上好呀'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const formattedDate = computed(() => {
  const date = new Date()
  const options = { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' }
  return date.toLocaleDateString('zh-CN', options)
})

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}月${date.getDate()}日`
}

const formatPercent = (value) => {
  return `${Math.round((value || 0) * 100)}%`
}

const goToStats = () => {
  router.push('/stats')
}

const viewEntry = (entry) => {
  router.push(`/entry/${entry.id}`)
}

const handleEntryClick = (entry) => {
  if (selectMode.value) {
    const index = selectedEntries.value.indexOf(entry.id)
    if (index > -1) {
      selectedEntries.value.splice(index, 1)
    } else {
      selectedEntries.value.push(entry.id)
    }
  } else {
    viewEntry(entry)
  }
}

const getPhotoList = (entry) => {
  if (!entry?.photo_path) return []
  try {
    const photos = typeof entry.photo_path === 'string' 
      ? JSON.parse(entry.photo_path) 
      : entry.photo_path
    return Array.isArray(photos) ? photos : []
  } catch {
    return entry.photo_path ? [entry.photo_path] : []
  }
}

const deleteSelected = async () => {
  if (!confirm(`确定要删除选中的 ${selectedEntries.value.length} 篇日记吗？此操作不可恢复。`)) {
    return
  }
  
  try {
    for (const id of selectedEntries.value) {
      await api.deleteEntry(id)
    }
    selectedEntries.value = []
    selectMode.value = false
    await Promise.all([
      store.fetchEntries(),
      store.fetchWeeklyStats()
    ])
  } catch (e) {
    alert('删除失败: ' + e.message)
  }
}

const quotes = [
  { text: '但愿所有的负担都将变成礼物，所受的苦都能照亮未来的路。', author: '卢苏伟' },
  { text: '未曾哭过长夜的人，不足以语人生。', author: '歌德' },
  { text: '生活不止眼前的苟且，还有诗和远方的田野。', author: '高晓松' },
  { text: '你今天的努力，是幸运的伏笔。当下的付出，是明日的花开。', author: '未知' },
  { text: '人生没有白走的路，每一步都算数。', author: '未知' },
  { text: '愿你出走半生，归来仍是少年。', author: '未知' },
  { text: '万物皆有裂痕，那是光照进来的地方。', author: '莱昂纳德·科恩' },
  { text: '不是看到希望才坚持，而是坚持了才看到希望。', author: '未知' },
  { text: '所有的苦难，都是化了妆的祝福。', author: '未知' },
  { text: '愿你有前进一寸的勇气，亦有后退一尺的从容。', author: '未知' }
]

const getDailyQuote = () => {
  const today = new Date()
  const dayOfYear = Math.floor((today - new Date(today.getFullYear(), 0, 0)) / (1000 * 60 * 60 * 24))
  const quoteIndex = dayOfYear % quotes.length
  return quotes[quoteIndex]
}

const dailyQuote = ref(getDailyQuote())

const viewerVisible = ref(false)
const viewerPhotos = ref([])
const viewerIndex = ref(0)
const viewerScatter = ref(false)

const openPhotoViewer = (photos, index = 0) => {
  viewerPhotos.value = photos
  viewerIndex.value = index
  viewerVisible.value = true
  viewerScatter.value = false
}

const closeViewer = () => {
  viewerVisible.value = false
}

const nextPhoto = () => {
  viewerIndex.value = (viewerIndex.value + 1) % viewerPhotos.value.length
}

const prevPhoto = () => {
  viewerIndex.value = (viewerIndex.value - 1 + viewerPhotos.value.length) % viewerPhotos.value.length
}

const toggleScatter = () => {
  viewerScatter.value = !viewerScatter.value
}

const getViewerStyle = (index) => {
  const total = viewerPhotos.value.length
  if (!viewerScatter.value) {
    return {
      transform: `translateX(-50%) scale(${index === viewerIndex.value ? 1 : 0.3})`,
      opacity: index === viewerIndex.value ? 1 : 0,
      zIndex: index === viewerIndex.value ? 10 : 1
    }
  }
  
  const angle = (360 / total) * index
  const radius = 150 + (total - 1) * 30
  return {
    transform: `translate(-50%, -50%) rotate(${angle}deg) translateX(${radius}px) rotate(-${angle}deg)`,
    zIndex: index + 1
  }
}

onMounted(async () => {
  await Promise.all([
    store.fetchEntries(),
    store.fetchWeeklyStats()
  ])
})
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
}

.header {
  margin-bottom: 30px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 24px;
  color: white;
  box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
}

.greeting {
  font-size: 32px;
  font-weight: 700;
  margin-bottom: 8px;
}

.date {
  font-size: 15px;
  opacity: 0.9;
}

.today-emotion {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 15px 25px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 16px;
  backdrop-filter: blur(10px);
}

.emotion-emoji {
  font-size: 36px;
  margin-bottom: 4px;
}

.emotion-label {
  font-size: 13px;
  opacity: 0.9;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 40px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 24px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
}

.stat-card.clickable {
  cursor: pointer;
}

.stat-card.clickable:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.1);
}

.stat-icon {
  font-size: 36px;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f0f4ff 0%, #faf5ff 100%);
  border-radius: 16px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: #1e293b;
}

.stat-label {
  font-size: 13px;
  color: #64748b;
  margin-top: 4px;
}

.actions-section {
  margin-bottom: 40px;
}

.action-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.action-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px 24px;
  background: white;
  border-radius: 20px;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
  cursor: pointer;
}

.action-card:hover {
  transform: translateX(8px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
}

.action-icon {
  font-size: 32px;
}

.action-title {
  font-size: 17px;
  font-weight: 600;
  color: #1e293b;
}

.action-desc {
  font-size: 13px;
  color: #94a3b8;
  margin-top: 2px;
}

.action-arrow {
  margin-left: auto;
  font-size: 18px;
  color: #cbd5e1;
  transition: all 0.3s ease;
}

.action-card:hover .action-arrow {
  color: #667eea;
  transform: translateX(4px);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.select-mode-btn,
.delete-selected-btn {
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
  border: none;
}

.select-mode-btn {
  background: #e2e8f0;
  color: #475569;
}

.select-mode-btn:hover {
  background: #cbd5e1;
}

.delete-selected-btn {
  background: #fee2e2;
  color: #dc2626;
}

.delete-selected-btn:hover {
  background: #fecaca;
}

.view-all {
  font-size: 14px;
  color: #667eea;
  font-weight: 500;
}

.view-all:hover {
  text-decoration: underline;
}

.entries-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.polaroid-card {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;
  animation: fadeIn 0.6s ease-out forwards;
  opacity: 0;
  position: relative;
}

.polaroid-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.polaroid-card.selected {
  box-shadow: 0 0 0 3px #667eea, 0 12px 40px rgba(102, 126, 234, 0.3);
}

.polaroid-photo {
  position: relative;
  height: 200px;
  background: linear-gradient(135deg, #f0f4ff 0%, #faf5ff 100%);
  overflow: hidden;
}

.photo-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.photo-emoji {
  font-size: 64px;
  filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.1));
}

.polaroid-wrapper {
  width: 100%;
  height: 100%;
  cursor: zoom-in;
}

.photos-polaroid {
  display: grid;
  gap: 8px;
  padding: 12px;
  height: 100%;
  box-sizing: border-box;
}

.photos-polaroid img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 4px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.polaroid-item {
  animation: polaroid-in 0.5s ease-out forwards;
  animation-delay: var(--delay);
  transform: rotate(var(--offset-rotate, 0deg));
  transition: transform 0.3s ease;
}

.polaroid-item:hover {
  transform: scale(1.05) rotate(0deg);
  z-index: 2;
}

@keyframes polaroid-in {
  from {
    opacity: 0;
    transform: scale(0.8) translateY(20px);
  }
  to {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

.photos-1 {
  grid-template-columns: 1fr;
}

.photos-2 {
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr;
}

.photos-3 {
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
}

.photos-3 .polaroid-item:nth-child(3) {
  grid-column: 1 / -1;
  grid-row: 2;
}

.photos-4 {
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
}

.photo-overlay {
  position: absolute;
  top: 12px;
  right: 12px;
  display: flex;
  gap: 8px;
}

.emotion-badge {
  display: flex;
  align-items: center;
  padding: 8px 14px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  font-size: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.photo-count {
  display: flex;
  align-items: center;
  padding: 8px 14px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  font-size: 13px;
  color: #64748b;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.photo-overlay {
  position: absolute;
  top: 12px;
  right: 12px;
}

.emotion-badge {
  display: flex;
  align-items: center;
  padding: 8px 14px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  font-size: 20px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.polaroid-info {
  padding: 16px;
}

.polaroid-date {
  font-size: 12px;
  color: #94a3b8;
  margin-bottom: 8px;
}

.polaroid-summary {
  font-size: 14px;
  color: #475569;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
}

.empty-icon {
  font-size: 80px;
  margin-bottom: 20px;
}

.empty-title {
  font-size: 24px;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 12px;
}

.empty-desc {
  font-size: 15px;
  color: #64748b;
  margin-bottom: 30px;
  line-height: 1.8;
}

.insight-section {
  margin-top: 40px;
}

.insight-card {
  padding: 24px;
  background: linear-gradient(135deg, #fef9c3 0%, #fef3c7 100%);
  border-radius: 20px;
  border-left: 4px solid #eab308;
}

.insight-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.insight-icon {
  font-size: 24px;
}

.insight-title {
  font-size: 15px;
  font-weight: 600;
  color: #92400e;
}

.insight-text {
  font-size: 14px;
  color: #78350f;
  line-height: 1.7;
}

.quote-section {
  margin-top: 30px;
}

.quote-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 20px;
  padding: 30px;
  color: white;
  position: relative;
  box-shadow: 0 10px 40px rgba(102, 126, 234, 0.3);
}

.quote-icon {
  font-size: 32px;
  margin-bottom: 16px;
}

.quote-text {
  font-size: 20px;
  line-height: 1.8;
  margin: 0 0 16px 0;
  font-style: italic;
}

.quote-author {
  display: block;
  font-size: 14px;
  opacity: 0.9;
  font-style: normal;
}

.photo-viewer {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.9);
  z-index: 2000;
  display: flex;
  align-items: center;
  justify-content: center;
}

.viewer-close {
  position: absolute;
  top: 20px;
  right: 30px;
  font-size: 40px;
  color: white;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.viewer-close:hover {
  transform: rotate(90deg);
}

.viewer-content {
  width: 100%;
  max-width: 800px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.viewer-photos {
  position: relative;
  width: 400px;
  height: 400px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.viewer-photo {
  position: absolute;
  width: 350px;
  height: 350px;
  transition: all 0.6s cubic-bezier(0.175, 0.885, 0.32, 1.275);
}

.viewer-photo img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 8px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
}

.viewer-photos.scatter .viewer-photo {
  border-radius: 8px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.4);
}

.viewer-nav {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-top: 20px;
}

.nav-btn {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  color: white;
  font-size: 24px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.nav-btn:hover {
  background: rgba(255, 255, 255, 0.4);
  transform: scale(1.1);
}

.viewer-counter {
  color: white;
  font-size: 16px;
}

.scatter-btn {
  margin-top: 20px;
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  border-radius: 30px;
  color: white;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.scatter-btn:hover {
  background: rgba(255, 255, 255, 0.3);
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@media (max-width: 768px) {
  .header-content {
    flex-direction: column;
    text-align: center;
    gap: 20px;
  }
  
  .stats-row {
    grid-template-columns: 1fr;
  }
  
  .action-cards {
    grid-template-columns: 1fr;
  }
  
  .entries-grid {
    grid-template-columns: 1fr;
  }
}
</style>

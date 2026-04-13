<template>
  <div class="entry-page">
    <div class="entry-container" v-if="entry">
      <div class="entry-header">
        <router-link to="/" class="back-btn">← 返回</router-link>
        <div class="header-actions">
          <span class="entry-date">{{ formatDate(entry.date) }}</span>
          <div class="action-buttons">
            <button class="edit-btn" @click="editEntry" title="编辑日记">
              ✏️
            </button>
            <button class="delete-btn" @click="confirmDelete" title="删除日记">
              🗑️
            </button>
          </div>
        </div>
      </div>
      
      <div class="entry-content">
        <!-- Photos -->
        <div class="photos-section" v-if="photoList.length > 0">
          <div class="photos-grid">
            <div 
              v-for="(photo, index) in photoList" 
              :key="index"
              class="photo-item"
            >
              <img :src="photo" :alt="`照片 ${index + 1}`" />
            </div>
          </div>
        </div>
        
        <!-- Single Photo (backward compatibility) -->
        <div class="entry-photo" v-else-if="entry.photo_path && !photoList.length">
          <img :src="entry.photo_path" :alt="entry.emotion" />
        </div>
        
        <!-- Emotion Card -->
        <div class="emotion-card" :style="{ borderLeftColor: entry.emotion_color }">
          <div class="emotion-emoji">{{ entry.emotion_emoji }}</div>
          <div class="emotion-info">
            <div class="emotion-name">{{ entry.emotion }}</div>
            <div class="emotion-sentiment">
              <span class="sentiment-badge" :class="sentimentClass">
                {{ sentimentLabel }} {{ formatPercent(entry.sentiment_score) }}
              </span>
            </div>
          </div>
        </div>
        
        <!-- Content -->
        <div class="content-section">
          <h3 class="section-label">日记内容</h3>
          <p class="content-text">{{ entry.content }}</p>
        </div>
        
        <!-- Summary -->
        <div class="summary-section" v-if="entry.summary">
          <h3 class="section-label">摘要</h3>
          <p class="summary-text">{{ entry.summary }}</p>
        </div>
        
        <!-- Keywords -->
        <div class="keywords-section" v-if="entry.keywords?.length">
          <h3 class="section-label">关键词</h3>
          <div class="keywords-list">
            <span
              v-for="kw in entry.keywords"
              :key="kw"
              class="keyword-tag"
            >
              {{ kw }}
            </span>
          </div>
        </div>
        
        <!-- 深度发现 -->
        <div class="cause-section" v-if="entry.cause_analysis">
          <h3 class="section-label">🔍 深度发现</h3>
          <div class="cause-box">
            <p>{{ entry.cause_analysis }}</p>
          </div>
        </div>
        
        <!-- 为你喝彩 -->
        <div class="suggestion-section" v-if="entry.suggestion">
          <h3 class="section-label">💌 为你喝彩</h3>
          <div class="suggestion-box">
            <p>{{ entry.suggestion }}</p>
          </div>
        </div>
      </div>
    </div>
    
    <div class="loading" v-else>
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDiaryStore } from '@/stores/diary'
import * as api from '@/api'

const route = useRoute()
const router = useRouter()
const store = useDiaryStore()

const entry = computed(() => store.currentEntry)

const photoList = computed(() => {
  if (!entry.value?.photo_path) return []
  try {
    const photos = typeof entry.value.photo_path === 'string' 
      ? JSON.parse(entry.value.photo_path) 
      : entry.value.photo_path
    return Array.isArray(photos) ? photos : []
  } catch {
    return entry.value.photo_path ? [entry.value.photo_path] : []
  }
})

const sentimentClass = computed(() => {
  const score = entry.value?.sentiment_score || 0
  if (score >= 0.6) return 'positive'
  if (score >= 0.4) return 'neutral'
  return 'negative'
})

const sentimentLabel = computed(() => {
  const score = entry.value?.sentiment_score || 0
  if (score >= 0.6) return '积极'
  if (score >= 0.4) return '中性'
  return '消极'
})

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    weekday: 'long'
  })
}

const formatPercent = (value) => {
// ... existing code ...
const editEntry = () => {
  const entryId = route.params.id
  console.log('点击编辑按钮, 日记ID:', entryId)
  
  // 验证ID是否存在
  if (!entryId) {
    console.error('没有找到日记ID')
    alert('无法编辑：日记ID不存在')
    return
  }
  
  // 简单的路由跳转
  try {
    router.push({
      name: 'Write',
      query: { 
        edit: 'true', 
        id: entryId.toString()
      }
    })
    console.log('编辑按钮点击成功，开始跳转')
  } catch (error) {
    console.error('路由跳转失败:', error)
    alert('跳转编辑页面失败，请重试')
  }
}
// ... existing code ...
  if (confirm('确定要删除这篇日记吗？此操作不可恢复。')) {
    deleteEntry()
  }
}

const deleteEntry = async () => {
  try {
    const result = await api.deleteEntry(route.params.id)
    if (result.success) {
      await store.fetchEntries()
      router.push('/')
    }
  } catch (e) {
    alert('删除失败: ' + e.message)
  }
}

onMounted(async () => {
  const id = route.params.id
  await store.fetchEntry(id)
})
</script>

<style scoped>
.entry-page {
  max-width: 800px;
  margin: 0 auto;
}

.entry-container {
  background: white;
  border-radius: 24px;
  overflow: hidden;
  box-shadow: 0 4px 30px rgba(0, 0, 0, 0.08);
}

.entry-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.back-btn {
  color: white;
  font-size: 15px;
  opacity: 0.9;
  transition: opacity 0.3s ease;
}

.back-btn:hover {
  opacity: 1;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.entry-date {
  color: white;
  font-weight: 500;
}

.action-buttons {
  display: flex;
  gap: 8px;
}

.edit-btn, .delete-btn {
  background: rgba(255, 255, 255, 0.2);
  border: none;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 16px;
  transition: all 0.3s ease;
}

.edit-btn:hover, .delete-btn:hover {
  background: rgba(255, 255, 255, 0.3);
  transform: translateY(-1px);
}

.delete-btn:hover {
  background: rgba(239, 68, 68, 0.8);
  transform: scale(1.1);
}

.entry-content {
  padding: 30px;
}

.photos-section {
  margin-bottom: 24px;
}

.photos-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.photo-item {
  border-radius: 16px;
  overflow: hidden;
  aspect-ratio: 1;
}

.photo-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  cursor: pointer;
  transition: transform 0.3s ease;
}

.photo-item img:hover {
  transform: scale(1.05);
}

.entry-photo {
  margin-bottom: 24px;
  border-radius: 16px;
  overflow: hidden;
}

.entry-photo img {
  width: 100%;
  max-height: 300px;
  object-fit: cover;
}

.emotion-card {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 20px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 16px;
  border-left: 5px solid;
  margin-bottom: 24px;
}

.emotion-emoji {
  font-size: 56px;
}

.emotion-name {
  font-size: 24px;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 8px;
}

.sentiment-badge {
  display: inline-block;
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

.sentiment-badge.positive {
  background: rgba(34, 197, 94, 0.15);
  color: #22c55e;
}

.sentiment-badge.neutral {
  background: rgba(100, 116, 139, 0.15);
  color: #64748b;
}

.sentiment-badge.negative {
  background: rgba(239, 68, 68, 0.15);
  color: #ef4444;
}

.section-label {
  font-size: 14px;
  font-weight: 600;
  color: #64748b;
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.content-section,
.summary-section {
  margin-bottom: 24px;
}

.content-text {
  font-size: 16px;
  line-height: 1.9;
  color: #1e293b;
}

.summary-text {
  font-size: 15px;
  color: #475569;
  padding: 16px;
  background: #f8fafc;
  border-radius: 12px;
}

.keywords-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.keyword-tag {
  padding: 8px 16px;
  background: linear-gradient(135deg, #dbeafe, #e0e7ff);
  color: #4338ca;
  border-radius: 20px;
  font-size: 14px;
  font-weight: 500;
}

.suggestion-section,
.cause-section {
  margin-bottom: 24px;
}

.suggestion-box,
.cause-box {
  padding: 20px;
  border-radius: 16px;
}

.suggestion-box {
  background: linear-gradient(135deg, #fce7f3, #fbcfe8);
  color: #831843;
}

.cause-box {
  background: linear-gradient(135deg, #fef9c3, #fef3c7);
  color: #78350f;
}

.suggestion-box p,
.cause-box p {
  font-size: 15px;
  line-height: 1.7;
}

.loading {
  text-align: center;
  padding: 60px 20px;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #e2e8f0;
  border-top-color: #667eea;
  border-radius: 50%;
  margin: 0 auto 16px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
</style>

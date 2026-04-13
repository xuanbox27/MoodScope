<template>
  <div class="write-page">
    <div class="write-container">
      <h1 class="page-title">{{ isEditMode ? '编辑日记' : '写日记' }}</h1>
      <p class="page-desc">{{ isEditMode ? '修改你的心情记录，AI会重新分析' : '记录今天的心情，AI帮你分析情绪' }}</p>
      
      <!-- 调试信息（仅在开发环境显示） -->
      <div v-if="!isEditMode" class="debug-section">
        <button class="debug-btn" @click="testEditMode">
          🧪 测试编辑模式
        </button>
        <small class="debug-info">
          编辑模式: {{ isEditMode }}, 编辑ID: {{ editingEntryId }}
        </small>
      </div>
      
      <!-- Photo Section -->
      <div class="photo-section">
        <div class="photo-grid" v-if="previewImages.length > 0">
          <div 
            v-for="(photo, index) in previewImages" 
            :key="photo.id" 
            class="photo-preview"
          >
            <img :src="photo.data" :alt="`照片 ${index + 1}`" class="preview-img" />
            <button class="remove-photo" @click="removePhoto(index)">×</button>
            <span class="photo-count">{{ index + 1 }}</span>
          </div>
        </div>
        <div 
          class="photo-upload" 
          v-if="previewImages.length < maxPhotos" 
          @click="triggerFileInput"
        >
          <div class="upload-content">
            <div class="upload-icon">📷</div>
            <div class="upload-text">{{ previewImages.length > 0 ? '添加更多' : '添加照片' }}</div>
            <div class="upload-hint">支持 JPG、PNG 格式（最多{{ maxPhotos }}张）</div>
          </div>
        </div>
        <div class="photo-limit-hint" v-else>
          已达到最大照片数量 ({{ maxPhotos }}张)
        </div>
        <input
          type="file"
          ref="fileInput"
          accept="image/*"
          multiple
          style="display: none"
          @change="handleFileChange"
        />
      </div>
      
      <!-- Date Selector -->
      <div class="date-section">
        <div class="date-header">
          <label class="date-label">日记日期</label>
          <button 
            type="button" 
            class="today-btn" 
            @click="setToday"
            :disabled="isEditMode"
          >
            {{ isEditMode ? '使用今天' : '今天' }}
          </button>
        </div>
        <div class="date-input-container">
          <input 
            type="date" 
            v-model="selectedDate" 
            :max="isEditMode ? '' : todayDate"
            class="date-input"
            :disabled="isSubmitting"
            @change="handleDateChange"
          />
          <div class="date-info" v-if="isEditMode">
            <span class="edit-indicator">✏️ 编辑模式</span>
          </div>
        </div>
      </div>
      
      <!-- Text Editor -->
      <div class="editor-section">
        <textarea
          v-model="content"
          class="diary-editor"
          placeholder="今天发生了什么？在这里写下你的想法、感受..."
          @input="handleInput"
        ></textarea>
        <div class="editor-footer">
          <span class="char-count">{{ content.length }} 字</span>
        </div>
      </div>
      
      <!-- Analysis Result -->
      <transition name="slide">
        <div class="analysis-result" v-if="analysisResult">
          <div class="result-header">
            <span class="result-title">💡 深度分析</span>
            <span class="result-score" :class="sentimentClass">
              {{ sentimentLabel }} {{ formatPercent(analysisResult.sentiment_score) }}
            </span>
          </div>
          
          <div class="result-content">
            <div class="emotion-display">
              <span class="emotion-emoji">{{ analysisResult.emotion_emoji }}</span>
              <span class="emotion-name">{{ analysisResult.emotion }}</span>
            </div>
            
            <div class="keywords" v-if="analysisResult.keywords?.length">
              <span class="keyword-label">关键词</span>
              <div class="keyword-tags">
                <span
                  v-for="kw in analysisResult.keywords.slice(0, 5)"
                  :key="kw"
                  class="keyword-tag"
                >
                  {{ kw }}
                </span>
              </div>
            </div>
            
            <!-- 深度发现模块 -->
            <div class="insight-box" v-if="analysisResult.cause_analysis">
              <div class="insight-header">
                <span class="insight-icon">🔍</span>
                <span class="insight-title">深度发现</span>
              </div>
              <p class="insight-text">{{ analysisResult.cause_analysis }}</p>
            </div>
            
            <!-- 为你喝彩模块 -->
            <div class="cheer-box" v-if="analysisResult.suggestion">
              <div class="cheer-header">
                <span class="cheer-icon">💌</span>
                <span class="cheer-title">为你喝彩</span>
              </div>
              <p class="cheer-text">{{ analysisResult.suggestion }}</p>
            </div>
          </div>
        </div>
      </transition>
      
      <!-- Exercise Section -->
      <div class="exercise-section">
        <label class="exercise-toggle">
          <input type="checkbox" v-model="includeExercise" />
          <span class="toggle-label">🏃 记录今日运动</span>
        </label>
        
        <transition name="slide">
          <div class="exercise-form" v-if="includeExercise">
            <div class="form-row">
              <label>运动类型</label>
              <select v-model="exerciseType" class="form-select">
                <option value="running">🏃 跑步</option>
                <option value="walking">🚶 散步</option>
                <option value="yoga">🧘 瑜伽</option>
                <option value="swimming">🏊 游泳</option>
                <option value="cycling">🚴 骑行</option>
                <option value="gym">💪 健身</option>
                <option value="other">✨ 其他</option>
              </select>
            </div>
            <div class="form-row">
              <label>运动时长</label>
              <div class="duration-input">
                <button class="duration-btn" @click="duration = Math.max(5, duration - 5)">-</button>
                <span class="duration-value">{{ duration }} 分钟</span>
                <button class="duration-btn" @click="duration += 5">+</button>
              </div>
            </div>
            <div class="calories-hint">
              约消耗 {{ Math.round(duration * 8) }} 卡路里
            </div>
          </div>
        </transition>
      </div>
      
      <!-- Submit Button -->
      <div class="submit-section">
        <button
          class="btn btn-primary submit-btn"
          :disabled="!canSubmit || isSubmitting"
          @click="saveDiary"
        >
          <span v-if="isSubmitting">保存中...</span>
          <span v-else>✨ 保存日记</span>
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useDiaryStore } from '@/stores/diary'
import * as api from '@/api'

const store = useDiaryStore()
const router = useRouter()
const route = useRoute()

const content = ref('')
const previewImages = ref([])
const analysisResult = ref(null)
const isAnalyzing = ref(false)
const isSubmitting = ref(false)
const includeExercise = ref(false)
const exerciseType = ref('running')
const duration = ref(30)
const maxPhotos = 3

// 日期选择相关
const selectedDate = ref(new Date().toISOString().split('T')[0])
const todayDate = new Date().toISOString().split('T')[0]

// 编辑模式相关
const isEditMode = ref(false)
const editingEntryId = ref(null)
const selectedDay = ref(null)
const showDeleteConfirm = ref(false)
const showEditCycle = ref(false)
const showStats = ref(false)
const showPredictions = ref(false)
const isDeleting = ref(false)

// 编辑表单
const editForm = ref({
  period_start: '',
  period_end: '',
  flow_intensity: 'normal',
  symptoms: [],
  notes: ''
})

const fileInput = ref(null)

const canSubmit = computed(() => {
  return content.value.trim().length > 0 && !isSubmitting.value
})

const sentimentClass = computed(() => {
  if (!analysisResult.value) return ''
  const score = analysisResult.value.sentiment_score
  if (score >= 0.6) return 'positive'
  if (score >= 0.4) return 'neutral'
  return 'negative'
})

const sentimentLabel = computed(() => {
  if (!analysisResult.value) return ''
  const score = analysisResult.value.sentiment_score
  if (score >= 0.6) return '积极'
  if (score >= 0.4) return '中性'
  return '消极'
})

let analyzeTimer = null

const handleInput = () => {
  if (analyzeTimer) clearTimeout(analyzeTimer)
  if (content.value.length > 15) {
    analyzeTimer = setTimeout(() => {
      analyzeContent()
    }, 1000)
  }
}

const analyzeContent = async () => {
  if (content.value.trim().length < 15) return
  
  isAnalyzing.value = true
  try {
    const history = store.entries.slice(0, 5).map(e => ({
      emotion: e.emotion,
      sentiment_score: e.sentiment_score
    }))
    const result = await api.analyzeDiaryPreview(content.value, history)
    if (result.success) {
      analysisResult.value = result.data
    }
  } catch (e) {
    console.error('分析失败:', e)
  } finally {
    isAnalyzing.value = false
  }
}

const triggerFileInput = () => {
  if (previewImages.value.length >= maxPhotos) {
    alert(`最多只能添加 ${maxPhotos} 张照片`)
    return
  }
  fileInput.value.click()
}

const handleFileChange = (e) => {
  const files = Array.from(e.target.files)
  
  for (const file of files) {
    if (previewImages.value.length >= maxPhotos) {
      alert(`最多只能添加 ${maxPhotos} 张照片`)
      break
    }
    
    if (file && file.type.startsWith('image/')) {
      const reader = new FileReader()
      reader.onload = (e) => {
        previewImages.value.push({
          id: Date.now() + Math.random(),
          data: e.target.result,
          file: file
        })
      }
      reader.readAsDataURL(file)
    }
  }
  
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const removePhoto = (index) => {
  previewImages.value.splice(index, 1)
}

const formatPercent = (value) => {
  return `${Math.round((value || 0) * 100)}%`
}

// 初始化编辑模式
const initEditMode = async () => {
  const isEdit = route.query.edit === 'true'
  const entryId = route.query.id
  
  console.log('初始化编辑模式:', { isEdit, entryId, fullQuery: route.query })
  
  if (isEdit && entryId) {
    isEditMode.value = true
    editingEntryId.value = entryId.toString()  // 确保是字符串
    
    try {
      // 获取日记详情
      console.log('获取日记详情, ID:', entryId)
      const result = await api.getEntry(entryId)
      console.log('API响应:', result)
      
      if (result && result.success && result.data) {
        const entry = result.data
        console.log('日记数据:', entry)
        
        // 填充表单
        content.value = entry.content || ''
        console.log('内容已填充:', content.value)
        
        // 填充照片
        if (entry.photo_path) {
          try {
            const photoPaths = typeof entry.photo_path === 'string' 
              ? JSON.parse(entry.photo_path) 
              : entry.photo_path
            
            if (Array.isArray(photoPaths)) {
              previewImages.value = photoPaths.map((path, index) => ({
                id: Date.now() + index,
                data: path,
                file: null
              }))
            } else if (photoPaths) {
              previewImages.value = [{
                id: Date.now(),
                data: photoPaths,
                file: null
              }]
            }
            console.log('照片已填充:', previewImages.value)
          } catch (e) {
            console.error('解析照片数据失败:', e)
            previewImages.value = []
          }
        }
        
        // 设置分析结果
        analysisResult.value = {
          emotion: entry.emotion || '平静',
          polarity: entry.polarity || 0,
          sentiment_score: entry.sentiment_score || 0.5,
          keywords: entry.keywords || [],
          summary: entry.summary || '',
          cause_analysis: entry.cause_analysis || '',
          suggestion: entry.suggestion || '',
          emotion_color: entry.emotion_color || '#808080',
          emotion_emoji: entry.emotion_emoji || '📝'
        }
        
        console.log('分析结果已设置:', analysisResult.value)
        
        // 设置编辑模式的日期
        if (entry.date) {
          selectedDate.value = entry.date
          console.log('编辑模式日期已设置:', selectedDate.value)
        }
        
        console.log('编辑模式初始化完成')
        
      } else {
        const errorMsg = result?.error || '数据不存在'
        console.error('API返回失败:', errorMsg)
        alert(`获取日记失败: ${errorMsg}`)
        // 延迟跳转，让用户看到错误信息
        setTimeout(() => {
          router.push('/')
        }, 1500)
      }
    } catch (e) {
      console.error('获取日记异常:', e)
      console.error('异常详情:', e.message, e.stack)
      alert(`获取日记失败: ${e.message || '网络错误'}`)
      // 延迟跳转
      setTimeout(() => {
        router.push('/')
      }, 1500)
    }
  } else {
    console.log('不是编辑模式，跳过初始化')
  }
}

// 保存日记方法
const saveDiary = async () => {
  if (!canSubmit.value) return
  
  isSubmitting.value = true
  try {
    const photoPaths = previewImages.value.map(p => p.data)
    
    let result
    if (isEditMode.value && editingEntryId.value) {
      // 更新现有日记
      result = await api.updateEntry(editingEntryId.value, {
        content: content.value,
        photo_path: photoPaths.length > 0 ? JSON.stringify(photoPaths) : null
      })
    } else {
      // 创建新日记
      result = await api.saveDiary(content.value, photoPaths.length > 0 ? JSON.stringify(photoPaths) : null)
    }
    
    if (result.success) {
      console.log(isEditMode.value ? '日记更新成功' : '日记保存成功')
      await store.fetchEntries()
      await store.fetchWeeklyStats()
      router.push('/')
    } else {
      alert(`${isEditMode.value ? '更新' : '保存'}失败: ${result.error || '未知错误'}`)
    }
  } catch (e) {
    alert(`${isEditMode.value ? '更新' : '保存'}失败: ${e.message}`)
  } finally {
    isSubmitting.value = false
  }
}

// 测试编辑模式
const testEditMode = async () => {
  console.log('=== 测试编辑模式 ===')
  
  // 手动设置编辑模式参数
  isEditMode.value = true
  editingEntryId.value = '3'  // 使用一个已知存在的ID
  
  // 模拟编辑数据
  const testEntry = {
    content: '这是测试编辑的日记内容，今天心情很好！',
    emotion: '喜悦',
    polarity: 1,
    sentiment_score: 0.8,
    keywords: ['测试', '心情', '很好'],
    summary: '测试编辑的日记',
    cause_analysis: '这是一条用于测试编辑功能的日记',
    suggestion: '继续保持好心情！',
    emotion_color: '#FFD700',
    emotion_emoji: '😊'
  }
  
  // 填充表单
  content.value = testEntry.content
  analysisResult.value = testEntry
  
  console.log('测试编辑模式已激活')
  console.log('测试数据:', testEntry)
}

// 日期选择相关方法
const setToday = () => {
  if (!isEditMode.value) {
    selectedDate.value = todayDate
    console.log('设置为今天:', selectedDate.value)
  }
}

const handleDateChange = () => {
  console.log('日期已更改:', selectedDate.value)
  // 可以在这里添加日期验证逻辑
}

// 初始化
onMounted(async () => {
  // 调试路由信息
  console.log('=== WriteView 挂载时路由信息 ===')
  console.log('完整路由对象:', route)
  console.log('路由参数:', route.params)
  console.log('查询参数:', route.query)
  console.log('完整路径:', route.path)
  console.log('路由名称:', route.name)
  
  await initEditMode()
})
</script>

<style scoped>
.write-page {
  max-width: 800px;
  margin: 0 auto;
}

.write-container {
  background: white;
  border-radius: 24px;
  padding: 40px;
  box-shadow: 0 4px 30px rgba(0, 0, 0, 0.08);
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

.photo-section {
  margin-bottom: 24px;
}

.photo-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}

.photo-preview {
  position: relative;
  border-radius: 16px;
  overflow: hidden;
  aspect-ratio: 1;
}

.preview-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.remove-photo {
  position: absolute;
  top: 8px;
  right: 8px;
  width: 28px;
  height: 28px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  border: none;
  border-radius: 50%;
  font-size: 18px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
}

.remove-photo:hover {
  background: rgba(239, 68, 68, 0.9);
}

.photo-count {
  position: absolute;
  bottom: 8px;
  left: 8px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  padding: 4px 8px;
  border-radius: 8px;
  font-size: 12px;
}

.photo-upload {
  border: 2px dashed #cbd5e1;
  border-radius: 20px;
  padding: 30px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
}

.photo-upload:hover {
  border-color: #667eea;
  background: linear-gradient(135deg, #f0f4ff 0%, #faf5ff 100%);
}

.photo-limit-hint {
  text-align: center;
  padding: 20px;
  color: #94a3b8;
  background: #f8fafc;
  border-radius: 16px;
}

.upload-icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.upload-text {
  font-size: 18px;
  font-weight: 600;
  color: #475569;
  margin-bottom: 6px;
}

.upload-hint {
  font-size: 13px;
  color: #94a3b8;
}

.photo-preview {
  position: relative;
  border-radius: 20px;
  overflow: hidden;
}

.preview-img {
  width: 100%;
  height: 250px;
  object-fit: cover;
}

.remove-photo {
  position: absolute;
  top: 12px;
  right: 12px;
  width: 32px;
  height: 32px;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  border: none;
  border-radius: 50%;
  font-size: 20px;
  cursor: pointer;
}

.editor-section {
  margin-bottom: 24px;
}

.diary-editor {
  width: 100%;
  min-height: 200px;
  padding: 20px;
  border: 2px solid #e2e8f0;
  border-radius: 16px;
  font-size: 16px;
  line-height: 1.8;
  resize: vertical;
  transition: all 0.3s ease;
}

.diary-editor:focus {
  border-color: #667eea;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
}

.editor-footer {
  display: flex;
  justify-content: flex-end;
  margin-top: 12px;
}

.char-count {
  font-size: 13px;
  color: #94a3b8;
}

.analysis-result {
  background: linear-gradient(135deg, #f0f4ff 0%, #faf5ff 100%);
  border-radius: 20px;
  padding: 24px;
  margin-bottom: 24px;
  border: 1px solid #e0e7ff;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.result-title {
  font-size: 16px;
  font-weight: 600;
  color: #475569;
}

.result-score {
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

.result-score.positive {
  background: rgba(34, 197, 94, 0.15);
  color: #22c55e;
}

.result-score.neutral {
  background: rgba(100, 116, 139, 0.15);
  color: #64748b;
}

.result-score.negative {
  background: rgba(239, 68, 68, 0.15);
  color: #ef4444;
}

.result-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.emotion-display {
  display: flex;
  align-items: center;
  gap: 12px;
}

.emotion-emoji {
  font-size: 48px;
}

.emotion-name {
  font-size: 20px;
  font-weight: 600;
  color: #1e293b;
}

.keywords {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.keyword-label {
  font-size: 13px;
  color: #64748b;
}

.keyword-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.keyword-tag {
  padding: 6px 12px;
  background: rgba(102, 126, 234, 0.15);
  color: #667eea;
  border-radius: 12px;
  font-size: 13px;
}

.insight-box {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 16px;
  background: linear-gradient(135deg, #fef9c3 0%, #fef3c7 100%);
  border-radius: 16px;
  border-left: 4px solid #eab308;
}

.insight-header {
  display: flex;
  align-items: center;
  gap: 8px;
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
  line-height: 1.7;
  margin: 0;
}

.cheer-box {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 16px;
  background: linear-gradient(135deg, #fce7f3 0%, #fbcfe8 100%);
  border-radius: 16px;
  border-left: 4px solid #ec4899;
}

.cheer-header {
  display: flex;
  align-items: center;
  gap: 8px;
}

.cheer-icon {
  font-size: 20px;
}

.cheer-title {
  font-size: 15px;
  font-weight: 600;
  color: #831843;
}

.cheer-text {
  font-size: 14px;
  color: #831843;
  line-height: 1.7;
  margin: 0;
}

.suggestion-box {
  display: flex;
  gap: 12px;
  padding: 16px;
  background: rgba(236, 72, 153, 0.1);
  border-radius: 12px;
}

.suggestion-icon {
  font-size: 20px;
}

.suggestion-text {
  flex: 1;
  font-size: 14px;
  color: #831843;
  line-height: 1.6;
}

.exercise-section {
  margin-bottom: 24px;
}

.exercise-toggle {
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
}

.exercise-toggle input {
  width: 20px;
  height: 20px;
  accent-color: #667eea;
}

.toggle-label {
  font-size: 15px;
  font-weight: 500;
  color: #475569;
}

.exercise-form {
  margin-top: 16px;
  padding: 20px;
  background: #f8fafc;
  border-radius: 16px;
}

.form-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.form-row label {
  font-size: 14px;
  color: #64748b;
}

.form-select {
  padding: 10px 16px;
  border: 2px solid #e2e8f0;
  border-radius: 12px;
  font-size: 14px;
  background: white;
  cursor: pointer;
}

.form-select:focus {
  border-color: #667eea;
}

.duration-input {
  display: flex;
  align-items: center;
  gap: 16px;
}

.duration-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #667eea;
  color: white;
  font-size: 18px;
  transition: all 0.2s ease;
}

.duration-btn:hover {
  background: #5a6fd6;
}

.duration-value {
  font-size: 16px;
  font-weight: 600;
  color: #1e293b;
  min-width: 80px;
  text-align: center;
}

.calories-hint {
  font-size: 13px;
  color: #94a3b8;
  text-align: center;
  padding-top: 8px;
}

.submit-section {
  text-align: center;
}

.submit-btn {
  width: 100%;
  padding: 18px;
  font-size: 18px;
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.slide-enter-active,
.slide-leave-active {
  transition: all 0.4s ease;
}

.slide-enter-from,
.slide-leave-to {
  opacity: 0;
  transform: translateY(-20px);
}

/* 调试样式 */
.debug-section {
  margin: 20px 0;
  padding: 15px;
  background: #fff3cd;
  border: 1px solid #ffeaa7;
  border-radius: 8px;
  text-align: center;
}

.debug-btn {
  background: #ffc107;
  color: #000;
  border: none;
  padding: 8px 16px;
  border-radius: 4px;
  cursor: pointer;
  margin-bottom: 10px;
  font-size: 14px;
}

.debug-btn:hover {
  background: #e0a800;
}

.debug-info {
  display: block;
  color: #856404;
  font-size: 12px;
  font-family: monospace;
}

/* 日期选择器样式 */
.date-section {
  background: white;
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.date-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.date-label {
  font-weight: 600;
  color: #495057;
  font-size: 16px;
}

.date-input-container {
  display: flex;
  gap: 12px;
  align-items: center;
}

.date-input {
  flex: 1;
  padding: 12px 16px;
  border: 2px solid #e9ecef;
  border-radius: 10px;
  font-size: 16px;
  transition: all 0.3s ease;
  background: #f8f9fa;
}

.date-input:focus {
  outline: none;
  border-color: #d63384;
  background: white;
  box-shadow: 0 0 0 3px rgba(214, 51, 132, 0.1);
}

.date-input:disabled {
  background: #e9ecef;
  color: #6c757d;
  cursor: not-allowed;
}

.date-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.edit-indicator {
  background: #d63384;
  color: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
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
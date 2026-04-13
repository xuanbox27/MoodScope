import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as api from '@/api'

export const useDiaryStore = defineStore('diary', () => {
  // State
  const entries = ref([])
  const currentEntry = ref(null)
  const weeklyStats = ref(null)
  const trendData = ref([])
  const heatmapData = ref([])
  const isLoading = ref(false)
  const error = ref(null)
  
  // Getters
  const emotionDistribution = computed(() => {
    const dist = {}
    entries.value.forEach(entry => {
      dist[entry.emotion] = (dist[entry.emotion] || 0) + 1
    })
    return dist
  })
  
  const recentEntries = computed(() => {
    return entries.value.slice(0, 5)
  })
  
  // Actions
  async function fetchEntries(limit = 30) {
    isLoading.value = true
    error.value = null
    try {
      const data = await api.getEntries({ limit })
      entries.value = data.data || []
      return entries.value
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      isLoading.value = false
    }
  }
  
  async function addEntry(content) {
    isLoading.value = true
    try {
      const result = await api.analyzeDiary(content)
      if (result.success) {
        entries.value.unshift(result.data)
        return result.data
      }
      throw new Error(result.error || 'Failed to add entry')
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      isLoading.value = false
    }
  }
  
  async function fetchEntry(id) {
    isLoading.value = true
    try {
      const data = await api.getEntry(id)
      currentEntry.value = data.data
      return data.data
    } catch (e) {
      error.value = e.message
      throw e
    } finally {
      isLoading.value = false
    }
  }
  
  async function fetchWeeklyStats() {
    try {
      const data = await api.getWeeklyStats()
      weeklyStats.value = data.data
      return data.data
    } catch (e) {
      error.value = e.message
      throw e
    }
  }
  
  async function fetchTrendData(days = 30) {
    try {
      const data = await api.getTrend(days)
      trendData.value = data.data || []
      return trendData.value
    } catch (e) {
      error.value = e.message
      throw e
    }
  }
  
  async function fetchHeatmapData(year, month) {
    try {
      const data = await api.getHeatmap(year, month)
      heatmapData.value = data.data?.days || []
      return heatmapData.value
    } catch (e) {
      error.value = e.message
      throw e
    }
  }
  
  function clearError() {
    error.value = null
  }
  
  return {
    entries,
    currentEntry,
    weeklyStats,
    trendData,
    heatmapData,
    isLoading,
    error,
    emotionDistribution,
    recentEntries,
    fetchEntries,
    addEntry,
    fetchEntry,
    fetchWeeklyStats,
    fetchTrendData,
    fetchHeatmapData,
    clearError
  }
})

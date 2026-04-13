<template>
  <div class="app">
    <nav class="navbar" v-if="isLoggedIn">
      <div class="nav-brand">
        <span class="nav-logo">🌤️</span>
        <span class="nav-title">MoodScope</span>
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link">
          <span class="nav-icon">🏠</span>
          <span>首页</span>
        </router-link>
        <router-link to="/write" class="nav-link">
          <span class="nav-icon">✏️</span>
          <span>写日记</span>
        </router-link>
        <router-link to="/stats" class="nav-link">
          <span class="nav-icon">📊</span>
          <span>统计</span>
        </router-link>
        <router-link to="/calendar" class="nav-link">
          <span class="nav-icon">📅</span>
          <span>日历</span>
        </router-link>
      </div>
      <div class="nav-user">
        <span class="user-name">👤 {{ username }}</span>
        <button class="logout-btn" @click="handleLogout">退出</button>
      </div>
    </nav>
    <main class="main-content" :class="{ 'no-nav': !isLoggedIn }">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const isLoggedIn = computed(() => {
  return localStorage.getItem('isLoggedIn') === 'true'
})

const username = computed(() => {
  const user = localStorage.getItem('user')
  if (user && isLoggedIn.value) {
    try {
      const userData = JSON.parse(user)
      return userData.username || '用户'
    } catch {
      return '用户'
    }
  }
  return ''
})

const handleLogout = () => {
  localStorage.removeItem('isLoggedIn')
  localStorage.removeItem('user')
  document.cookie = 'auth=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;'
  router.push('/login')
}

// 监听 storage 变化
const handleStorageChange = () => {
  // 强制触发响应式更新
  isLoggedIn.value
  username.value
}

onMounted(() => {
  window.addEventListener('storage', handleStorageChange)
})

onUnmounted(() => {
  window.removeEventListener('storage', handleStorageChange)
})
</script>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
}

.navbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 60px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 40px;
  box-shadow: 0 2px 20px rgba(0, 0, 0, 0.08);
  z-index: 1000;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
}

.nav-logo {
  font-size: 28px;
}

.nav-title {
  font-size: 20px;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.nav-links {
  display: flex;
  gap: 8px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 10px 18px;
  border-radius: 25px;
  text-decoration: none;
  color: #64748b;
  font-weight: 500;
  transition: all 0.3s ease;
}

.nav-link:hover {
  background: linear-gradient(135deg, #667eea15, #764ba215);
  color: #667eea;
}

.nav-link.router-link-active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.nav-user {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-name {
  font-size: 14px;
  color: #64748b;
  font-weight: 500;
}

.logout-btn {
  padding: 8px 16px;
  background: #f1f5f9;
  border: none;
  border-radius: 20px;
  font-size: 13px;
  color: #64748b;
  cursor: pointer;
  transition: all 0.3s ease;
}

.logout-btn:hover {
  background: #fee2e2;
  color: #dc2626;
}

.main-content {
  margin-top: 60px;
  flex: 1;
  padding: 30px 40px;
}

.main-content.no-nav {
  margin-top: 0;
  padding: 0;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

.fade-leave-to {
  opacity: 0;
  transform: translateY(-20px);
}

@media (max-width: 768px) {
  .navbar {
    padding: 0 20px;
  }
  
  .nav-links {
    gap: 4px;
  }
  
  .nav-link {
    padding: 8px 12px;
    font-size: 14px;
  }
  
  .nav-title {
    display: none;
  }
  
  .main-content {
    padding: 20px;
  }
  
  .user-name {
    display: none;
  }
}
</style>

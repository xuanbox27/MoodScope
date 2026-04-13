<template>
  <div class="login-page">
    <div class="login-container">
      <div class="login-header">
        <div class="logo">🌤️</div>
        <h1 class="brand-name">MoodScope</h1>
        <p class="brand-slogan">你的情绪小伙伴，温暖陪伴每一天</p>
      </div>
      
      <form class="login-form" @submit.prevent="handleLogin">
        <div class="form-group">
          <label class="form-label">用户名</label>
          <input 
            type="text" 
            v-model="username"
            class="form-input"
            placeholder="请输入用户名"
            required
          />
        </div>
        
        <div class="form-group">
          <label class="form-label">密码</label>
          <input 
            type="password" 
            v-model="password"
            class="form-input"
            placeholder="请输入密码"
            required
          />
        </div>
        
        <div class="form-options">
          <label class="remember-me">
            <input type="checkbox" v-model="rememberMe" />
            <span>记住我</span>
          </label>
        </div>
        
        <button type="submit" class="login-btn" :disabled="isLoading">
          <span v-if="isLoading">登录中...</span>
          <span v-else>✨ 立即登录</span>
        </button>
        
        <p class="error-message" v-if="error">{{ error }}</p>
      </form>
      
      <div class="login-footer">
        <p class="welcome-text">登录后开始记录你的情绪日记</p>
      </div>
      
      <!-- Decorative elements -->
      <div class="decoration decoration-1">🌸</div>
      <div class="decoration decoration-2">✨</div>
      <div class="decoration decoration-3">🌙</div>
      <div class="decoration decoration-4">⭐</div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useDiaryStore } from '@/stores/diary'

const router = useRouter()
const store = useDiaryStore()

const username = ref('')
const password = ref('')
const rememberMe = ref(false)
const isLoading = ref(false)
const error = ref('')

const handleLogin = async () => {
  error.value = ''
  isLoading.value = true
  
  try {
    // 模拟登录验证
    await new Promise(resolve => setTimeout(resolve, 800))
    
    // 验证用户
    if (username.value === 'ljx' && password.value === '20060103') {
      const userData = { 
        username: 'ljx', 
        token: `token-${Date.now()}-ljx` 
      }
      const userStr = JSON.stringify(userData)
      localStorage.setItem('user', userStr)
      localStorage.setItem('isLoggedIn', 'true')
      // 设置cookie用于API认证
      document.cookie = `auth=${encodeURIComponent(userStr)}; path=/; max-age=604800`
      await store.fetchEntries()
      await store.fetchWeeklyStats()
      window.location.href = '/'
    } else if (username.value === 'lll' && password.value === '111111') {
      const userData = { 
        username: 'lll', 
        token: `token-${Date.now()}-lll` 
      }
      const userStr = JSON.stringify(userData)
      localStorage.setItem('user', userStr)
      localStorage.setItem('isLoggedIn', 'true')
      // 设置cookie用于API认证
      document.cookie = `auth=${encodeURIComponent(userStr)}; path=/; max-age=604800`
      await store.fetchEntries()
      await store.fetchWeeklyStats()
      window.location.href = '/'
    } else {
      error.value = '用户名或密码错误，请重试'
    }
  } catch (e) {
    error.value = '登录失败，请稍后重试'
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
  padding: 20px;
  position: relative;
  overflow: hidden;
}

.login-container {
  background: white;
  border-radius: 32px;
  padding: 50px 40px;
  width: 100%;
  max-width: 420px;
  box-shadow: 0 25px 80px rgba(0, 0, 0, 0.25);
  position: relative;
  z-index: 1;
}

.login-header {
  text-align: center;
  margin-bottom: 40px;
}

.logo {
  font-size: 64px;
  margin-bottom: 16px;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-10px); }
}

.brand-name {
  font-size: 36px;
  font-weight: 700;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 8px;
}

.brand-slogan {
  font-size: 14px;
  color: #94a3b8;
}

.login-form {
  margin-bottom: 30px;
}

.form-group {
  margin-bottom: 24px;
}

.form-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: #475569;
  margin-bottom: 8px;
}

.form-input {
  width: 100%;
  padding: 16px 20px;
  border: 2px solid #e2e8f0;
  border-radius: 16px;
  font-size: 16px;
  transition: all 0.3s ease;
  box-sizing: border-box;
}

.form-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 4px rgba(102, 126, 234, 0.1);
}

.form-input::placeholder {
  color: #94a3b8;
}

.form-options {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.remember-me {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 14px;
  color: #64748b;
}

.remember-me input {
  width: 18px;
  height: 18px;
  accent-color: #667eea;
}

.login-btn {
  width: 100%;
  padding: 18px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 16px;
  font-size: 18px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
}

.login-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 15px 40px rgba(102, 126, 234, 0.4);
}

.login-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.error-message {
  text-align: center;
  color: #ef4444;
  font-size: 14px;
  margin-top: 16px;
  padding: 12px;
  background: #fee2e2;
  border-radius: 12px;
}

.login-footer {
  text-align: center;
}

.welcome-text {
  font-size: 13px;
  color: #94a3b8;
  padding: 12px 20px;
  background: #f8fafc;
  border-radius: 12px;
}

/* Decorative elements */
.decoration {
  position: absolute;
  font-size: 32px;
  opacity: 0.3;
  animation: float-delayed 4s ease-in-out infinite;
}

.decoration-1 {
  top: 10%;
  left: 10%;
  animation-delay: 0s;
}

.decoration-2 {
  top: 20%;
  right: 10%;
  animation-delay: 1s;
}

.decoration-3 {
  bottom: 20%;
  left: 15%;
  animation-delay: 2s;
}

.decoration-4 {
  bottom: 10%;
  right: 15%;
  animation-delay: 3s;
}

@keyframes float-delayed {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-20px) rotate(10deg);
  }
}

@media (max-width: 480px) {
  .login-container {
    padding: 40px 24px;
  }
  
  .brand-name {
    font-size: 28px;
  }
  
  .logo {
    font-size: 56px;
  }
}
</style>

<template>
  <div class="app-container">
    <nav class="navbar">
      <div class="nav-brand" @click="goToHome">
        <span class="brand-icon">🍜</span>
        <span class="brand-text">AI 菜品识别</span>
      </div>
      <div class="nav-links">
        <router-link to="/" class="nav-link" active-class="active">
          <span class="nav-icon">📷</span>
          <span class="nav-text">识别</span>
        </router-link>
        <router-link to="/history" class="nav-link" active-class="active">
          <span class="nav-icon">📋</span>
          <span class="nav-text">历史</span>
        </router-link>
        <router-link to="/database" class="nav-link" active-class="active">
          <span class="nav-icon">📚</span>
          <span class="nav-text">数据库</span>
        </router-link>
      </div>
    </nav>

    <main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <footer class="footer">
      <p class="footer-text">
        <span>🍜</span>
        AI 菜品识别系统 - 基于 FastAPI + Vue3 + HuggingFace
      </p>
    </footer>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

const router = useRouter()

const goToHome = () => {
  router.push('/')
}
</script>

<style scoped lang="scss">
.app-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.navbar {
  background: var(--bg-primary);
  box-shadow: var(--shadow-sm);
  padding: 0 24px;
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  transition: transform var(--transition-fast);

  &:hover {
    transform: scale(1.02);
  }

  .brand-icon {
    font-size: 28px;
  }

  .brand-text {
    font-size: 20px;
    font-weight: 700;
    color: var(--text-primary);
  }
}

.nav-links {
  display: flex;
  gap: 8px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: var(--radius-md);
  text-decoration: none;
  color: var(--text-secondary);
  font-weight: 500;
  transition: all var(--transition-fast);

  &:hover {
    background: var(--bg-secondary);
    color: var(--text-primary);
  }

  &.active {
    background: linear-gradient(135deg, rgba(255, 107, 53, 0.1), rgba(46, 196, 182, 0.1));
    color: var(--primary-color);
  }

  .nav-icon {
    font-size: 18px;
  }

  .nav-text {
    font-size: 14px;
  }
}

.main-content {
  flex: 1;
}

.footer {
  background: var(--bg-primary);
  border-top: 1px solid var(--border-color);
  padding: 20px 24px;
  text-align: center;
}

.footer-text {
  font-size: 13px;
  color: var(--text-light);
  margin: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

@media (max-width: 768px) {
  .navbar {
    padding: 0 16px;
    height: auto;
    flex-direction: column;
    gap: 12px;
    padding: 12px 16px;
  }

  .nav-links {
    width: 100%;
    justify-content: center;
    gap: 4px;
  }

  .nav-link {
    padding: 8px 12px;
    flex-direction: column;
    gap: 4px;
    min-width: 80px;
    text-align: center;
  }

  .nav-text {
    font-size: 12px;
  }

  .footer {
    padding: 16px;
  }
}
</style>

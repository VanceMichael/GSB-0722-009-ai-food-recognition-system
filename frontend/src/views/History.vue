<template>
  <div class="history-page">
    <div class="page-header">
      <h1 class="page-title">
        <span class="icon">📋</span>
        识别历史记录
      </h1>
      <button class="btn btn-primary" @click="goToHome">
        上传新图片
      </button>
    </div>

    <div class="content-wrapper">
      <div v-if="loading" class="loading-state">
        <div class="loading-spinner"></div>
        <p>加载中...</p>
      </div>

      <div v-else-if="historyList.length === 0" class="empty-state">
        <div class="empty-state-icon">📷</div>
        <h3 class="empty-state-title">暂无识别历史</h3>
        <p class="empty-state-desc">上传菜品图片开始识别，记录将显示在这里</p>
        <button class="btn btn-primary mt-4" @click="goToHome">
          开始识别
        </button>
      </div>

      <div v-else class="history-list">
        <div
          v-for="item in historyList"
          :key="item.id"
          class="history-card"
          @click="goToDetail(item.id)"
        >
          <div class="history-info">
            <div class="history-name-row">
              <h3 class="history-name">{{ item.food_name }}</h3>
              <span v-if="item.is_corrected" class="corrected-badge">
                已纠正 · {{ item.correction_count }}次
              </span>
            </div>
            <div v-if="item.is_corrected" class="history-correction">
              <span class="correction-meta">
                <span class="meta-icon">↩️</span>
                原始识别：{{ item.original_food_name }}
              </span>
              <span v-if="item.last_corrected_name" class="correction-meta">
                <span class="meta-icon">✏️</span>
                最近纠正为：{{ item.last_corrected_name }}
              </span>
            </div>
            <div class="history-meta">
              <span v-if="item.cuisine" class="meta-item cuisine">
                <span class="meta-icon">🏷️</span>
                {{ item.cuisine }}
              </span>
              <span class="meta-item calories">
                <span class="meta-icon">🔥</span>
                {{ item.calories }} kcal
              </span>
              <span class="meta-item confidence">
                <span class="meta-icon">🎯</span>
                {{ formatConfidence(item.confidence) }}
              </span>
            </div>
            <div class="history-time">
              <span class="time-text">{{ formatTime(item.created_at) }}</span>
            </div>
          </div>
          <div class="history-actions" @click.stop>
            <button class="delete-btn" @click="deleteItem(item)">
              <span class="delete-icon">🗑️</span>
            </button>
          </div>
        </div>

        <div v-if="hasMore" class="load-more">
          <button
            class="btn btn-secondary"
            @click="loadMore"
            :disabled="loadingMore"
          >
            {{ loadingMore ? '加载中...' : '加载更多' }}
          </button>
        </div>
      </div>
    </div>

    <Transition name="fade">
      <div v-if="showDeleteConfirm" class="modal-overlay" @click.self="closeDeleteConfirm">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">确认删除</h3>
            <button class="modal-close" @click="closeDeleteConfirm">✕</button>
          </div>
          <div class="modal-body">
            <p>确定要删除这条识别记录吗？此操作无法撤销。</p>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="closeDeleteConfirm">
              取消
            </button>
            <button class="btn btn-danger" @click="confirmDelete" :disabled="deleting">
              {{ deleting ? '删除中...' : '确认删除' }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { foodApi } from '../api'

const router = useRouter()

const loading = ref(true)
const loadingMore = ref(false)
const historyList = ref([])
const skip = ref(0)
const limit = ref(20)
const hasMore = ref(true)
const showDeleteConfirm = ref(false)
const itemToDelete = ref(null)
const deleting = ref(false)

const loadHistory = async () => {
  try {
    const data = await foodApi.getHistory(skip.value, limit.value)
    if (skip.value === 0) {
      historyList.value = data
    } else {
      historyList.value = [...historyList.value, ...data]
    }
    hasMore.value = data.length === limit.value
  } catch (error) {
    console.error('Load history error:', error)
  } finally {
    loading.value = false
    loadingMore.value = false
  }
}

const loadMore = () => {
  loadingMore.value = true
  skip.value += limit.value
  loadHistory()
}

const formatConfidence = (value) => {
  return `${Math.round(value * 100)}%`
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  const now = new Date()
  const diff = now - date

  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  if (diff < 604800000) return `${Math.floor(diff / 86400000)} 天前`

  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const goToHome = () => {
  router.push('/')
}

const goToDetail = (id) => {
  router.push(`/history/${id}`)
}

const deleteItem = (item) => {
  itemToDelete.value = item
  showDeleteConfirm.value = true
}

const closeDeleteConfirm = () => {
  showDeleteConfirm.value = false
  itemToDelete.value = null
}

const confirmDelete = async () => {
  if (!itemToDelete.value) return

  deleting.value = true
  try {
    await foodApi.deleteHistory(itemToDelete.value.id)
    historyList.value = historyList.value.filter(item => item.id !== itemToDelete.value.id)
    closeDeleteConfirm()
  } catch (error) {
    console.error('Delete error:', error)
    alert('删除失败，请重试')
  } finally {
    deleting.value = false
  }
}

onMounted(() => {
  loadHistory()
})
</script>

<style scoped lang="scss">
.history-page {
  min-height: 100%;
}

.page-header {
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light));
  padding: 32px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
}

.page-title {
  font-size: 28px;
  font-weight: 800;
  color: white;
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 0;

  .icon {
    font-size: 32px;
  }
}

.content-wrapper {
  max-width: 800px;
  margin: 0 auto;
  padding: 32px 24px;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px;
  color: var(--text-light);
  gap: 16px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 40px;
  text-align: center;

  .empty-state-icon {
    font-size: 72px;
    margin-bottom: 20px;
    opacity: 0.5;
  }

  .empty-state-title {
    font-size: 20px;
    font-weight: 600;
    color: var(--text-secondary);
    margin-bottom: 8px;
  }

  .empty-state-desc {
    font-size: 14px;
    color: var(--text-light);
  }

  .mt-4 {
    margin-top: 24px;
  }
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.history-card {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 20px 24px;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  cursor: pointer;
  transition: all var(--transition-normal);
  border: 2px solid transparent;

  &:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-2px);
    border-color: rgba(255, 107, 53, 0.2);
  }
}

.history-info {
  flex: 1;
}

.history-name-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 10px;
}

.history-name {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0;
}

.corrected-badge {
  font-size: 12px;
  padding: 4px 10px;
  background: rgba(239, 71, 111, 0.1);
  color: var(--danger-color);
  border-radius: 12px;
  font-weight: 500;
}

.history-correction {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 10px;
}

.correction-meta {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: var(--text-light);

  .meta-icon {
    font-size: 13px;
  }
}

.history-meta {
  display: flex;
  gap: 16px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  color: var(--text-secondary);

  .meta-icon {
    font-size: 14px;
  }

  &.cuisine {
    color: var(--primary-color);
  }

  &.calories {
    color: var(--warning-color);
  }

  &.confidence {
    color: var(--success-color);
  }
}

.history-time {
  .time-text {
    font-size: 12px;
    color: var(--text-light);
  }
}

.history-actions {
  margin-left: 16px;
}

.delete-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);

  .delete-icon {
    font-size: 16px;
  }

  &:hover {
    background: var(--danger-color);

    .delete-icon {
      filter: brightness(0) invert(1);
    }
  }
}

.load-more {
  text-align: center;
  padding: 16px 0;
}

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
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  width: 100%;
  max-width: 400px;
  animation: modalIn 0.3s ease;
}

@keyframes modalIn {
  from {
    opacity: 0;
    transform: scale(0.95) translateY(20px);
  }
  to {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
}

.modal-title {
  font-size: 18px;
  font-weight: 700;
  margin: 0;
}

.modal-close {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-secondary);
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  transition: all var(--transition-fast);

  &:hover {
    background: var(--bg-tertiary);
  }
}

.modal-body {
  padding: 24px;

  p {
    margin: 0;
    color: var(--text-secondary);
    line-height: 1.6;
  }
}

.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid var(--border-color);
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.btn-danger {
  background: linear-gradient(135deg, var(--danger-color), #ff6b8a);
  color: white;
  box-shadow: 0 4px 12px rgba(239, 71, 111, 0.3);

  &:hover:not(:disabled) {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(239, 71, 111, 0.4);
  }
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    text-align: center;
  }

  .page-title {
    font-size: 24px;
  }

  .content-wrapper {
    padding: 20px 16px;
  }

  .history-card {
    padding: 16px;
    flex-direction: column;
    gap: 12px;
  }

  .history-actions {
    align-self: flex-end;
  }

  .history-meta {
    gap: 12px;
  }
}
</style>

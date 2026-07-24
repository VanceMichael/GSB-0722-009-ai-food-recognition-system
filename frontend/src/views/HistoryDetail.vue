<template>
  <div class="history-detail-page">
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>

    <div v-else-if="error" class="error-state">
      <div class="error-icon">❌</div>
      <h3 class="error-title">加载失败</h3>
      <p class="error-desc">{{ errorMessage }}</p>
      <button class="btn btn-primary mt-4" @click="goBack">
        返回历史列表
      </button>
    </div>

    <div v-else-if="historyDetail" class="detail-content">
      <div class="page-header">
        <button class="back-btn" @click="goBack">
          <span class="back-icon">←</span>
          返回
        </button>
        <h1 class="page-title">识别详情</h1>
        <div class="header-actions">
          <span v-if="historyDetail.is_corrected" class="corrected-badge">
            已纠正 · {{ historyDetail.correction_count }} 次
          </span>
        </div>
      </div>

      <div class="detail-card">
        <div class="food-header">
          <div class="food-info">
            <h2 class="food-name">{{ historyDetail.food_name }}</h2>
            <div class="food-meta">
              <span v-if="historyDetail.cuisine" class="tag tag-primary">
                {{ historyDetail.cuisine }}
              </span>
              <span class="confidence-text">
                置信度: {{ formatConfidence(historyDetail.confidence) }}
              </span>
            </div>
          </div>
        </div>

        <div v-if="historyDetail.ingredients" class="detail-section">
          <h3 class="section-title">
            <span class="section-icon">🥬</span>
            主要食材
          </h3>
          <p class="section-content">{{ historyDetail.ingredients }}</p>
        </div>

        <div class="detail-section nutrition-section">
          <h3 class="section-title">
            <span class="section-icon">📊</span>
            营养成分（每100克）
          </h3>
          <div class="nutrition-grid">
            <div class="nutrition-item">
              <div class="nutrition-icon">🔥</div>
              <div class="nutrition-info">
                <span class="nutrition-value">{{ historyDetail.calories }}</span>
                <span class="nutrition-unit">kcal</span>
              </div>
              <span class="nutrition-label">热量</span>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-icon">💪</div>
              <div class="nutrition-info">
                <span class="nutrition-value">{{ historyDetail.protein }}</span>
                <span class="nutrition-unit">g</span>
              </div>
              <span class="nutrition-label">蛋白质</span>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-icon">🍞</div>
              <div class="nutrition-info">
                <span class="nutrition-value">{{ historyDetail.carbs }}</span>
                <span class="nutrition-unit">g</span>
              </div>
              <span class="nutrition-label">碳水</span>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-icon">🥑</div>
              <div class="nutrition-info">
                <span class="nutrition-value">{{ historyDetail.fat }}</span>
                <span class="nutrition-unit">g</span>
              </div>
              <span class="nutrition-label">脂肪</span>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-icon">🌿</div>
              <div class="nutrition-info">
                <span class="nutrition-value">{{ historyDetail.fiber }}</span>
                <span class="nutrition-unit">g</span>
              </div>
              <span class="nutrition-label">膳食纤维</span>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-icon">🧂</div>
              <div class="nutrition-info">
                <span class="nutrition-value">{{ historyDetail.sodium }}</span>
                <span class="nutrition-unit">mg</span>
              </div>
              <span class="nutrition-label">钠</span>
            </div>
          </div>
        </div>

        <div v-if="historyDetail.recipe" class="detail-section recipe-section">
          <h3 class="section-title">
            <span class="section-icon">👨‍🍳</span>
            家常做法
          </h3>
          <div class="recipe-content">
            <pre class="recipe-text">{{ historyDetail.recipe }}</pre>
          </div>
        </div>

        <div class="detail-section">
          <h3 class="section-title">
            <span class="section-icon">🕐</span>
            识别时间
          </h3>
          <p class="section-content time-text">{{ formatTime(historyDetail.created_at) }}</p>
        </div>

        <div class="detail-section correction-trace-section">
          <h3 class="section-title">
            <span class="section-icon">🔍</span>
            识别与纠正追溯
          </h3>
          <div class="trace-summary">
            <div class="trace-summary-item">
              <span class="trace-label">模型原始识别</span>
              <span class="trace-value">
                {{ historyDetail.original_prediction || historyDetail.food_name }}
                <span class="trace-confidence">
                  （置信度 {{ formatConfidence(historyDetail.original_confidence ?? historyDetail.confidence) }}）
                </span>
              </span>
            </div>
            <div class="trace-summary-item">
              <span class="trace-label">累计纠正次数</span>
              <span class="trace-value">{{ historyDetail.correction_count }} 次</span>
            </div>
            <div v-if="historyDetail.last_correction" class="trace-summary-item">
              <span class="trace-label">最后一次纠正</span>
              <span class="trace-value">
                {{ historyDetail.last_correction.original_name }}
                →
                {{ historyDetail.last_correction.corrected_name || '（未改名）' }}
                <span class="trace-time">
                  · {{ formatTime(historyDetail.last_correction.created_at) }}
                </span>
              </span>
            </div>
          </div>

          <div v-if="historyDetail.corrections.length" class="trace-timeline">
            <div
              v-for="(record, index) in historyDetail.corrections"
              :key="record.id"
              class="trace-item"
            >
              <div class="trace-item-index">#{{ index + 1 }}</div>
              <div class="trace-item-body">
                <div class="trace-item-main">
                  {{ record.original_name }}
                  →
                  {{ record.corrected_name || '（未改名）' }}
                </div>
                <div v-if="record.corrected_cuisine" class="trace-item-extra">
                  菜系：{{ record.corrected_cuisine }}
                </div>
                <div v-if="record.corrected_ingredients" class="trace-item-extra">
                  食材：{{ record.corrected_ingredients }}
                </div>
                <div v-if="record.feedback" class="trace-item-extra">
                  反馈：{{ record.feedback }}
                </div>
                <div class="trace-item-time">{{ formatTime(record.created_at) }}</div>
              </div>
            </div>
          </div>
          <p v-else class="section-content trace-empty">该记录尚未被纠正过。</p>
        </div>
      </div>

      <div class="action-buttons">
        <button class="btn btn-outline" @click="openCorrectionModal">
          纠正识别结果
        </button>
        <button class="btn btn-secondary" @click="goBack">
          返回历史列表
        </button>
      </div>
    </div>

    <Transition name="fade">
      <div v-if="showCorrectionModal" class="modal-overlay" @click.self="closeCorrectionModal">
        <div class="modal-content">
          <div class="modal-header">
            <h3 class="modal-title">纠正识别结果</h3>
            <button class="modal-close" @click="closeCorrectionModal">✕</button>
          </div>
          <div class="modal-body">
            <div class="form-group">
              <label class="form-label">当前识别结果</label>
              <div class="form-value">{{ historyDetail?.food_name }}</div>
            </div>
            <div class="form-group">
              <label class="form-label">正确的菜品名称 *</label>
              <input
                v-model="correctionForm.corrected_name"
                type="text"
                class="form-input"
                placeholder="请输入正确的菜品名称"
              />
            </div>
            <div class="form-group">
              <label class="form-label">所属菜系</label>
              <input
                v-model="correctionForm.corrected_cuisine"
                type="text"
                class="form-input"
                placeholder="例如：川菜、粤菜、家常菜等"
              />
            </div>
            <div class="form-group">
              <label class="form-label">主要食材</label>
              <textarea
                v-model="correctionForm.corrected_ingredients"
                class="form-textarea"
                placeholder="请输入主要食材，用顿号分隔"
                rows="3"
              ></textarea>
            </div>
            <div class="form-group">
              <label class="form-label">其他反馈（可选）</label>
              <textarea
                v-model="correctionForm.feedback"
                class="form-textarea"
                placeholder="请输入其他反馈信息"
                rows="2"
              ></textarea>
            </div>
          </div>
          <div class="modal-footer">
            <button class="btn btn-secondary" @click="closeCorrectionModal">
              取消
            </button>
            <button
              class="btn btn-primary"
              @click="submitCorrection"
              :disabled="!correctionForm.corrected_name || isSubmitting"
            >
              {{ isSubmitting ? '提交中...' : '提交纠正' }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { foodApi } from '../api'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const error = ref(false)
const errorMessage = ref('')
const historyDetail = ref(null)
const showCorrectionModal = ref(false)
const isSubmitting = ref(false)

const correctionForm = ref({
  corrected_name: '',
  corrected_cuisine: '',
  corrected_ingredients: '',
  feedback: ''
})

const loadDetail = async () => {
  const id = route.params.id
  if (!id) {
    error.value = true
    errorMessage.value = '无效的记录ID'
    loading.value = false
    return
  }

  try {
    const data = await foodApi.getHistoryDetail(parseInt(id))
    historyDetail.value = data
  } catch (error) {
    console.error('Load detail error:', error)
    error.value = true
    errorMessage.value = '无法加载记录详情，请稍后重试'
  } finally {
    loading.value = false
  }
}

const formatConfidence = (value) => {
  return `${Math.round(value * 100)}%`
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const goBack = () => {
  router.push('/history')
}

const openCorrectionModal = () => {
  correctionForm.value = {
    corrected_name: '',
    corrected_cuisine: '',
    corrected_ingredients: '',
    feedback: ''
  }
  showCorrectionModal.value = true
}

const closeCorrectionModal = () => {
  showCorrectionModal.value = false
}

const submitCorrection = async () => {
  if (!correctionForm.value.corrected_name || !historyDetail.value) return

  isSubmitting.value = true
  try {
    await foodApi.correctRecognition({
      history_id: historyDetail.value.id,
      ...correctionForm.value
    })
    alert('纠正已提交，感谢您的反馈！')
    closeCorrectionModal()
    loadDetail()
  } catch (error) {
    console.error('Correction error:', error)
    alert('提交失败，请重试')
  } finally {
    isSubmitting.value = false
  }
}

onMounted(() => {
  loadDetail()
})
</script>

<style scoped lang="scss">
.history-detail-page {
  min-height: 100%;
}

.loading-state,
.error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px;
  gap: 16px;
}

.loading-spinner {
  width: 48px;
  height: 48px;
}

.error-icon {
  font-size: 64px;
}

.error-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--danger-color);
  margin: 0;
}

.error-desc {
  font-size: 14px;
  color: var(--text-light);
  margin: 0;
}

.mt-4 {
  margin-top: 24px;
}

.detail-content {
  min-height: 100%;
}

.page-header {
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light));
  padding: 20px 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background: rgba(255, 255, 255, 0.2);
  border: none;
  border-radius: var(--radius-md);
  color: white;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);

  .back-icon {
    font-size: 18px;
  }

  &:hover {
    background: rgba(255, 255, 255, 0.3);
  }
}

.page-title {
  flex: 1;
  font-size: 22px;
  font-weight: 700;
  color: white;
  margin: 0;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.corrected-badge {
  font-size: 13px;
  padding: 6px 14px;
  background: rgba(239, 71, 111, 0.2);
  color: white;
  border-radius: 20px;
  font-weight: 500;
}

.detail-card {
  max-width: 800px;
  margin: 32px auto;
  padding: 0 24px;
}

.food-header {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  padding: 24px;
  margin-bottom: 24px;
}

.food-name {
  font-size: 32px;
  font-weight: 800;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.food-meta {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.confidence-text {
  font-size: 14px;
  color: var(--success-color);
  font-weight: 500;
}

.detail-section {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  padding: 24px;
  margin-bottom: 16px;

  &:last-child {
    margin-bottom: 0;
  }
}

.section-title {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
  display: flex;
  align-items: center;
  gap: 8px;

  .section-icon {
    font-size: 18px;
  }
}

.section-content {
  color: var(--text-secondary);
  line-height: 1.8;
  margin: 0;
}

.time-text {
  font-style: italic;
  color: var(--text-light);
}

.trace-summary {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}

.trace-summary-item {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: baseline;
}

.trace-label {
  min-width: 96px;
  font-size: 13px;
  font-weight: 600;
  color: var(--text-light);
}

.trace-value {
  font-size: 14px;
  color: var(--text-primary);
  font-weight: 500;
}

.trace-confidence,
.trace-time {
  font-size: 12px;
  color: var(--text-light);
  font-weight: 400;
}

.trace-timeline {
  display: flex;
  flex-direction: column;
  gap: 12px;
  border-top: 1px dashed var(--border-color);
  padding-top: 16px;
}

.trace-item {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.trace-item-index {
  flex-shrink: 0;
  font-size: 13px;
  font-weight: 700;
  color: var(--primary-color);
  padding-top: 2px;
}

.trace-item-body {
  flex: 1;
}

.trace-item-main {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.trace-item-extra {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
}

.trace-item-time {
  font-size: 12px;
  color: var(--text-light);
  margin-top: 4px;
}

.trace-empty {
  color: var(--text-light);
}

.nutrition-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;

  @media (max-width: 600px) {
    grid-template-columns: repeat(2, 1fr);
  }
}

.nutrition-item {
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  padding: 20px 16px;
  text-align: center;
  transition: all var(--transition-fast);

  &:hover {
    background: var(--bg-tertiary);
    transform: translateY(-2px);
  }
}

.nutrition-icon {
  font-size: 28px;
  margin-bottom: 8px;
}

.nutrition-info {
  display: flex;
  align-items: baseline;
  justify-content: center;
  gap: 4px;
  margin-bottom: 4px;
}

.nutrition-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
}

.nutrition-unit {
  font-size: 12px;
  color: var(--text-light);
}

.nutrition-label {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
}

.recipe-content {
  background: linear-gradient(135deg, #fff5e6, #f5fff5);
  border-radius: var(--radius-md);
  padding: 20px;
  border: 1px solid var(--border-color);
}

.recipe-text {
  margin: 0;
  white-space: pre-wrap;
  font-family: inherit;
  font-size: 14px;
  line-height: 2;
  color: var(--text-secondary);
}

.action-buttons {
  display: flex;
  gap: 12px;
  justify-content: center;
  padding: 24px;
  margin-top: 16px;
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
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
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
}

.modal-footer {
  padding: 16px 24px;
  border-top: 1px solid var(--border-color);
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.form-group {
  margin-bottom: 20px;

  &:last-child {
    margin-bottom: 0;
  }
}

.form-label {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.form-value {
  padding: 12px 16px;
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  font-weight: 500;
}

.form-input,
.form-textarea {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid var(--border-color);
  border-radius: var(--radius-sm);
  font-size: 15px;
  font-family: inherit;
  transition: all var(--transition-fast);
  background: var(--bg-primary);

  &:focus {
    outline: none;
    border-color: var(--primary-color);
    box-shadow: 0 0 0 3px rgba(255, 107, 53, 0.15);
  }
}

.form-textarea {
  resize: vertical;
  min-height: 80px;
}

@media (max-width: 768px) {
  .page-header {
    flex-wrap: wrap;
    justify-content: space-between;
  }

  .page-title {
    order: 3;
    width: 100%;
    text-align: center;
    margin-top: 12px;
    font-size: 18px;
  }

  .detail-card {
    margin: 20px auto;
    padding: 0 16px;
  }

  .food-name {
    font-size: 24px;
  }

  .nutrition-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .action-buttons {
    flex-direction: column;
  }
}
</style>

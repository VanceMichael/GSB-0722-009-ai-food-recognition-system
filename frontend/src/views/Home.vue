<template>
  <div class="home-page">
    <div class="hero-section">
      <div class="hero-content">
        <h1 class="hero-title">
          <span class="icon">🍜</span>
          AI 菜品识别系统
        </h1>
        <p class="hero-subtitle">
          上传菜品图片，AI 智能识别菜品名称、营养成分和家常做法
        </p>
      </div>
    </div>

    <div class="main-content">
      <div class="upload-section" @dragover.prevent @drop="handleDrop">
        <div class="upload-area" :class="{ 'is-active': isDragging }">
          <input
            type="file"
            ref="fileInput"
            accept="image/*"
            @change="handleFileSelect"
            hidden
          />

          <div v-if="!previewImage" class="upload-placeholder" @click="triggerUpload">
            <div class="upload-icon">📷</div>
            <div class="upload-text">
              <p class="upload-title">点击或拖拽上传图片</p>
              <p class="upload-desc">支持 JPG、PNG、WEBP 格式</p>
            </div>
            <button class="btn btn-primary" type="button">
              选择图片
            </button>
          </div>

          <div v-else class="preview-container">
            <img :src="previewImage" alt="Preview" class="preview-image" />
            <div class="preview-actions">
              <button class="btn btn-secondary" @click="clearImage">
                重新选择
              </button>
              <button
                class="btn btn-primary"
                @click="recognizeFood"
                :disabled="isRecognizing"
              >
                <span v-if="isRecognizing" class="btn-loading">
                  <span class="loading-spinner"></span>
                  识别中...
                </span>
                <span v-else>开始识别</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <Transition name="slide-up">
        <div v-if="recognitionResult" class="result-section">
          <div class="result-header">
            <h2 class="result-title">识别结果</h2>
            <div class="confidence-badge">
              <span class="confidence-label">置信度</span>
              <span class="confidence-value">{{ formatConfidence(recognitionResult.confidence) }}</span>
            </div>
          </div>

          <div class="result-content">
            <div class="food-info">
              <div class="food-name">
                <span class="name-label">菜品名称</span>
                <h3 class="name-value">{{ recognitionResult.food_name }}</h3>
              </div>

              <div v-if="recognitionResult.cuisine" class="food-cuisine">
                <span class="tag tag-primary">
                  <span class="tag-icon">🏷️</span>
                  {{ recognitionResult.cuisine }}
                </span>
              </div>

              <div v-if="recognitionResult.ingredients" class="food-ingredients">
                <h4 class="section-subtitle">
                  <span class="subtitle-icon">🥬</span>
                  主要食材
                </h4>
                <p class="ingredients-text">{{ recognitionResult.ingredients }}</p>
              </div>
            </div>

            <div class="nutrition-section">
              <h4 class="section-subtitle">
                <span class="subtitle-icon">📊</span>
                营养成分（每100克）
              </h4>
              <div class="nutrition-grid">
                <div class="nutrition-item">
                  <div class="nutrition-icon">🔥</div>
                  <div class="nutrition-info">
                    <span class="nutrition-value">{{ recognitionResult.nutrition.calories }}</span>
                    <span class="nutrition-unit">kcal</span>
                  </div>
                  <span class="nutrition-label">热量</span>
                </div>
                <div class="nutrition-item">
                  <div class="nutrition-icon">💪</div>
                  <div class="nutrition-info">
                    <span class="nutrition-value">{{ recognitionResult.nutrition.protein }}</span>
                    <span class="nutrition-unit">g</span>
                  </div>
                  <span class="nutrition-label">蛋白质</span>
                </div>
                <div class="nutrition-item">
                  <div class="nutrition-icon">🍞</div>
                  <div class="nutrition-info">
                    <span class="nutrition-value">{{ recognitionResult.nutrition.carbs }}</span>
                    <span class="nutrition-unit">g</span>
                  </div>
                  <span class="nutrition-label">碳水</span>
                </div>
                <div class="nutrition-item">
                  <div class="nutrition-icon">🥑</div>
                  <div class="nutrition-info">
                    <span class="nutrition-value">{{ recognitionResult.nutrition.fat }}</span>
                    <span class="nutrition-unit">g</span>
                  </div>
                  <span class="nutrition-label">脂肪</span>
                </div>
                <div class="nutrition-item">
                  <div class="nutrition-icon">🌿</div>
                  <div class="nutrition-info">
                    <span class="nutrition-value">{{ recognitionResult.nutrition.fiber }}</span>
                    <span class="nutrition-unit">g</span>
                  </div>
                  <span class="nutrition-label">膳食纤维</span>
                </div>
                <div class="nutrition-item">
                  <div class="nutrition-icon">🧂</div>
                  <div class="nutrition-info">
                    <span class="nutrition-value">{{ recognitionResult.nutrition.sodium }}</span>
                    <span class="nutrition-unit">mg</span>
                  </div>
                  <span class="nutrition-label">钠</span>
                </div>
              </div>
            </div>

            <div v-if="recognitionResult.recipe" class="recipe-section">
              <h4 class="section-subtitle">
                <span class="subtitle-icon">👨‍🍳</span>
                家常做法
              </h4>
              <div class="recipe-content">
                <pre class="recipe-text">{{ recognitionResult.recipe }}</pre>
              </div>
            </div>

            <div v-if="recognitionResult.similar_foods.length > 0" class="similar-section">
              <h4 class="section-subtitle">
                <span class="subtitle-icon">🍽️</span>
                相似菜品推荐
              </h4>
              <div class="similar-list">
                <div
                  v-for="food in recognitionResult.similar_foods"
                  :key="food.name"
                  class="similar-item"
                  @click="goToFoodDetail(food.name)"
                >
                  <div class="similar-info">
                    <span class="similar-name">{{ food.name }}</span>
                    <span v-if="food.cuisine" class="similar-cuisine">{{ food.cuisine }}</span>
                  </div>
                  <div class="similar-similarity">
                    <span class="similarity-label">相似度</span>
                    <span class="similarity-value">{{ formatConfidence(food.similarity) }}</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="action-buttons">
              <button class="btn btn-outline" @click="openCorrectionModal">
                纠正识别结果
              </button>
              <button class="btn btn-secondary" @click="goToHistory">
                查看历史记录
              </button>
            </div>
          </div>
        </div>
      </Transition>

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
                <div class="form-value">{{ recognitionResult?.food_name }}</div>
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
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { foodApi } from '../api'

const router = useRouter()

const fileInput = ref(null)
const previewImage = ref(null)
const selectedFile = ref(null)
const isDragging = ref(false)
const isRecognizing = ref(false)
const recognitionResult = ref(null)
const showCorrectionModal = ref(false)
const isSubmitting = ref(false)
const historyId = ref(null)
let recognizeToken = 0

const correctionForm = ref({
  corrected_name: '',
  corrected_cuisine: '',
  corrected_ingredients: '',
  feedback: ''
})

const triggerUpload = () => {
  fileInput.value?.click()
}

const handleFileSelect = (event) => {
  const file = event.target.files?.[0]
  if (file) {
    processFile(file)
  }
}

const handleDrop = (event) => {
  const file = event.dataTransfer.files?.[0]
  if (file && file.type.startsWith('image/')) {
    processFile(file)
  }
  isDragging.value = false
}

const processFile = (file) => {
  selectedFile.value = file
  recognitionResult.value = null
  historyId.value = null
  recognizeToken += 1
  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target.result
  }
  reader.readAsDataURL(file)
}

const clearImage = () => {
  previewImage.value = null
  selectedFile.value = null
  recognitionResult.value = null
  historyId.value = null
  recognizeToken += 1
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const recognizeFood = async () => {
  if (!selectedFile.value) return

  isRecognizing.value = true
  recognitionResult.value = null
  historyId.value = null
  const token = ++recognizeToken

  try {
    const result = await foodApi.recognize(selectedFile.value)
    if (token !== recognizeToken) {
      return
    }
    if (result && typeof result.history_id === 'number') {
      historyId.value = result.history_id
      recognitionResult.value = result
    } else {
      throw new Error('识别响应缺少 history_id，无法关联本次纠正')
    }
  } catch (error) {
    if (token !== recognizeToken) {
      return
    }
    console.error('Recognition error:', error)
    alert('识别失败，请重试')
  } finally {
    if (token === recognizeToken) {
      isRecognizing.value = false
    }
  }
}

const formatConfidence = (value) => {
  return `${Math.round(value * 100)}%`
}

const openCorrectionModal = () => {
  if (!historyId.value) {
    alert('当前没有可纠正的识别记录，请先完成一次识别。')
    return
  }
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
  if (!correctionForm.value.corrected_name) return
  if (!historyId.value || !recognitionResult.value) {
    alert('当前识别记录已失效，请重新识别后再纠正。')
    closeCorrectionModal()
    return
  }

  isSubmitting.value = true
  try {
    await foodApi.correctRecognition({
      history_id: historyId.value,
      ...correctionForm.value
    })
    alert('纠正已提交，感谢您的反馈！')
    closeCorrectionModal()
  } catch (error) {
    console.error('Correction error:', error)
    alert('提交失败，请重试')
  } finally {
    isSubmitting.value = false
  }
}

const goToHistory = () => {
  router.push('/history')
}

const goToFoodDetail = (foodName) => {
  router.push(`/database/${encodeURIComponent(foodName)}`)
}
</script>

<style scoped lang="scss">
.home-page {
  min-height: 100%;
}

.hero-section {
  background: linear-gradient(135deg, var(--primary-color), var(--primary-light));
  padding: 48px 24px;
  text-align: center;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 300px;
    height: 300px;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 50%;
  }

  &::after {
    content: '';
    position: absolute;
    bottom: -30%;
    left: -5%;
    width: 200px;
    height: 200px;
    background: rgba(255, 255, 255, 0.08);
    border-radius: 50%;
  }
}

.hero-content {
  position: relative;
  z-index: 1;
}

.hero-title {
  font-size: 36px;
  font-weight: 800;
  color: white;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;

  .icon {
    font-size: 40px;
  }
}

.hero-subtitle {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
  max-width: 500px;
  margin: 0 auto;
}

.main-content {
  max-width: 900px;
  margin: 0 auto;
  padding: 32px 24px;
}

.upload-section {
  margin-bottom: 32px;
}

.upload-area {
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  padding: 40px;
  border: 3px dashed var(--border-color);
  transition: all var(--transition-normal);

  &.is-active {
    border-color: var(--primary-color);
    background: rgba(255, 107, 53, 0.05);
  }

  &:hover {
    border-color: var(--primary-light);
  }
}

.upload-placeholder {
  text-align: center;
  cursor: pointer;
  transition: all var(--transition-fast);

  &:hover {
    transform: scale(1.02);
  }
}

.upload-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.upload-text {
  margin-bottom: 24px;
}

.upload-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.upload-desc {
  font-size: 14px;
  color: var(--text-light);
}

.preview-container {
  text-align: center;
}

.preview-image {
  max-width: 100%;
  max-height: 400px;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  margin-bottom: 24px;
}

.preview-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
}

.result-section {
  background: var(--bg-primary);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  overflow: hidden;
  animation: slideInUp 0.4s ease;
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 32px;
  background: linear-gradient(135deg, rgba(255, 107, 53, 0.08), rgba(46, 196, 182, 0.08));
  border-bottom: 1px solid var(--border-color);
}

.result-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
}

.confidence-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--bg-secondary);
  padding: 8px 16px;
  border-radius: var(--radius-md);
}

.confidence-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.confidence-value {
  font-size: 18px;
  font-weight: 700;
  color: var(--success-color);
}

.result-content {
  padding: 32px;
}

.food-info {
  margin-bottom: 32px;
}

.food-name {
  margin-bottom: 12px;
}

.name-label {
  font-size: 12px;
  color: var(--text-light);
  text-transform: uppercase;
  letter-spacing: 1px;
  display: block;
  margin-bottom: 4px;
}

.name-value {
  font-size: 32px;
  font-weight: 800;
  color: var(--text-primary);
  margin: 0;
}

.food-cuisine {
  margin-bottom: 16px;
}

.section-subtitle {
  font-size: 16px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 8px;

  .subtitle-icon {
    font-size: 18px;
  }
}

.food-ingredients {
  .ingredients-text {
    background: var(--bg-secondary);
    padding: 16px 20px;
    border-radius: var(--radius-md);
    color: var(--text-secondary);
    line-height: 1.8;
  }
}

.nutrition-section {
  margin-bottom: 32px;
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

.recipe-section {
  margin-bottom: 32px;
}

.recipe-content {
  background: linear-gradient(135deg, #fff5e6, #f5fff5);
  border-radius: var(--radius-md);
  padding: 24px;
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

.similar-section {
  margin-bottom: 32px;
}

.similar-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.similar-item {
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  padding: 16px 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all var(--transition-fast);

  &:hover {
    background: var(--bg-tertiary);
    transform: translateX(4px);
  }
}

.similar-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.similar-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.similar-cuisine {
  font-size: 13px;
  color: var(--text-light);
}

.similar-similarity {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
}

.similarity-label {
  font-size: 11px;
  color: var(--text-light);
  text-transform: uppercase;
}

.similarity-value {
  font-size: 16px;
  font-weight: 700;
  color: var(--secondary-color);
}

.action-buttons {
  display: flex;
  gap: 12px;
  justify-content: center;
  padding-top: 24px;
  border-top: 1px solid var(--border-color);
}

.btn-loading {
  display: flex;
  align-items: center;
  gap: 8px;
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
  padding: 24px;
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
  .hero-title {
    font-size: 28px;
    flex-direction: column;
    gap: 8px;
  }

  .hero-subtitle {
    font-size: 14px;
  }

  .result-content {
    padding: 20px;
  }

  .name-value {
    font-size: 24px;
  }

  .nutrition-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .preview-actions {
    flex-direction: column;
  }

  .action-buttons {
    flex-direction: column;
  }
}
</style>

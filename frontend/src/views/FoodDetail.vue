<template>
  <div class="food-detail-page">
    <div v-if="loading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>加载中...</p>
    </div>

    <div v-else-if="error" class="error-state">
      <div class="error-icon">❌</div>
      <h3 class="error-title">加载失败</h3>
      <p class="error-desc">{{ errorMessage }}</p>
      <button class="btn btn-primary mt-4" @click="goBack">
        返回菜品数据库
      </button>
    </div>

    <div v-else-if="foodDetail" class="detail-content">
      <div class="page-header">
        <button class="back-btn" @click="goBack">
          <span class="back-icon">←</span>
          返回
        </button>
        <h1 class="page-title">菜品详情</h1>
        <div class="header-actions">
          <span v-if="foodDetail.cuisine" class="tag tag-primary">
            {{ foodDetail.cuisine }}
          </span>
        </div>
      </div>

      <div class="detail-card">
        <div class="food-header">
          <div class="food-icon">🍜</div>
          <div class="food-info">
            <h2 class="food-name">{{ foodDetail.name }}</h2>
            <div v-if="foodDetail.tags && foodDetail.tags.length > 0" class="food-features">
              <span
                v-for="tag in foodDetail.tags"
                :key="tag"
                class="tag tag-secondary"
              >
                {{ tag }}
              </span>
            </div>
          </div>
        </div>

        <div v-if="foodDetail.ingredients" class="detail-section">
          <h3 class="section-title">
            <span class="section-icon">🥬</span>
            主要食材
          </h3>
          <p class="section-content">{{ foodDetail.ingredients }}</p>
        </div>

        <div class="detail-section nutrition-section">
          <h3 class="section-title">
            <span class="section-icon">📊</span>
            营养成分（每100克）
          </h3>
          <div class="nutrition-grid">
            <div class="nutrition-item">
              <div class="nutrition-header">
                <span class="nutrition-icon">🔥</span>
                <span class="nutrition-label">热量</span>
              </div>
              <div class="nutrition-value-large">{{ foodDetail.nutrition.calories }}</div>
              <div class="nutrition-unit">kcal</div>
              <div class="progress-bar">
                <div
                  class="progress-fill progress-primary"
                  :style="{ width: getNutritionPercent(foodDetail.nutrition.calories, 500) }"
                ></div>
              </div>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-header">
                <span class="nutrition-icon">💪</span>
                <span class="nutrition-label">蛋白质</span>
              </div>
              <div class="nutrition-value-large">{{ foodDetail.nutrition.protein }}</div>
              <div class="nutrition-unit">g</div>
              <div class="progress-bar">
                <div
                  class="progress-fill progress-success"
                  :style="{ width: getNutritionPercent(foodDetail.nutrition.protein, 30) }"
                ></div>
              </div>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-header">
                <span class="nutrition-icon">🍞</span>
                <span class="nutrition-label">碳水化合物</span>
              </div>
              <div class="nutrition-value-large">{{ foodDetail.nutrition.carbs }}</div>
              <div class="nutrition-unit">g</div>
              <div class="progress-bar">
                <div
                  class="progress-fill"
                  style="background: linear-gradient(90deg, #ffd166, #ffb347);"
                  :style="{ width: getNutritionPercent(foodDetail.nutrition.carbs, 50) }"
                ></div>
              </div>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-header">
                <span class="nutrition-icon">🥑</span>
                <span class="nutrition-label">脂肪</span>
              </div>
              <div class="nutrition-value-large">{{ foodDetail.nutrition.fat }}</div>
              <div class="nutrition-unit">g</div>
              <div class="progress-bar">
                <div
                  class="progress-fill"
                  style="background: linear-gradient(90deg, #ef476f, #ff6b8a);"
                  :style="{ width: getNutritionPercent(foodDetail.nutrition.fat, 30) }"
                ></div>
              </div>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-header">
                <span class="nutrition-icon">🌿</span>
                <span class="nutrition-label">膳食纤维</span>
              </div>
              <div class="nutrition-value-large">{{ foodDetail.nutrition.fiber }}</div>
              <div class="nutrition-unit">g</div>
              <div class="progress-bar">
                <div
                  class="progress-fill progress-success"
                  :style="{ width: getNutritionPercent(foodDetail.nutrition.fiber, 10) }"
                ></div>
              </div>
            </div>
            <div class="nutrition-item">
              <div class="nutrition-header">
                <span class="nutrition-icon">🧂</span>
                <span class="nutrition-label">钠</span>
              </div>
              <div class="nutrition-value-large">{{ foodDetail.nutrition.sodium }}</div>
              <div class="nutrition-unit">mg</div>
              <div class="progress-bar">
                <div
                  class="progress-fill"
                  style="background: linear-gradient(90deg, #a8a8a8, #c8c8c8);"
                  :style="{ width: getNutritionPercent(foodDetail.nutrition.sodium, 1000) }"
                ></div>
              </div>
            </div>
          </div>
        </div>

        <div v-if="foodDetail.recipe" class="detail-section recipe-section">
          <h3 class="section-title">
            <span class="section-icon">👨‍🍳</span>
            家常做法
          </h3>
          <div class="recipe-content">
            <pre class="recipe-text">{{ foodDetail.recipe }}</pre>
          </div>
        </div>

        <div v-if="foodDetail.similar_foods && foodDetail.similar_foods.length > 0" class="detail-section">
          <h3 class="section-title">
            <span class="section-icon">🍽️</span>
            相似菜品推荐
          </h3>
          <div class="similar-list">
            <div
              v-for="food in foodDetail.similar_foods"
              :key="food.name"
              class="similar-item"
              @click="goToFoodDetail(food.name)"
            >
              <div class="similar-info">
                <div class="similar-icon">🍜</div>
                <div>
                  <span class="similar-name">{{ food.name }}</span>
                  <span v-if="food.cuisine" class="similar-cuisine">{{ food.cuisine }}</span>
                </div>
              </div>
              <div class="similarity-badge">
                相似度 {{ formatSimilarity(food.similarity) }}
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="action-buttons">
        <button class="btn btn-secondary" @click="goBack">
          返回菜品数据库
        </button>
        <button class="btn btn-primary" @click="goToRecognize">
          开始识别菜品
        </button>
      </div>
    </div>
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
const foodDetail = ref(null)

const loadDetail = async () => {
  const name = route.params.name
  if (!name) {
    error.value = true
    errorMessage.value = '无效的菜品名称'
    loading.value = false
    return
  }

  try {
    const data = await foodApi.getFoodDetail(decodeURIComponent(name))
    foodDetail.value = data
  } catch (error) {
    console.error('Load food detail error:', error)
    error.value = true
    errorMessage.value = '无法加载菜品详情，请稍后重试'
  } finally {
    loading.value = false
  }
}

const getNutritionPercent = (value, max) => {
  return `${Math.min((value / max) * 100, 100)}%`
}

const formatSimilarity = (value) => {
  return `${Math.round(value * 100)}%`
}

const goBack = () => {
  router.push('/database')
}

const goToFoodDetail = (foodName) => {
  router.push(`/database/${encodeURIComponent(foodName)}`)
}

const goToRecognize = () => {
  router.push('/')
}

onMounted(() => {
  loadDetail()
})
</script>

<style scoped lang="scss">
.food-detail-page {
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
  background: linear-gradient(135deg, var(--secondary-color), #3dd8c9);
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

.detail-card {
  max-width: 800px;
  margin: 32px auto;
  padding: 0 24px;
}

.food-header {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  padding: 32px;
  margin-bottom: 24px;
  display: flex;
  align-items: center;
  gap: 24px;
}

.food-icon {
  font-size: 72px;
}

.food-name {
  font-size: 32px;
  font-weight: 800;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.food-features {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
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
  margin: 0 0 16px 0;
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

.nutrition-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;

  @media (max-width: 600px) {
    grid-template-columns: repeat(2, 1fr);
  }
}

.nutrition-item {
  background: var(--bg-secondary);
  border-radius: var(--radius-md);
  padding: 20px;
  transition: all var(--transition-fast);

  &:hover {
    background: var(--bg-tertiary);
  }
}

.nutrition-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}

.nutrition-icon {
  font-size: 20px;
}

.nutrition-label {
  font-size: 13px;
  color: var(--text-secondary);
  font-weight: 500;
}

.nutrition-value-large {
  font-size: 32px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.nutrition-unit {
  font-size: 12px;
  color: var(--text-light);
  margin-bottom: 12px;
  display: block;
}

.progress-bar {
  width: 100%;
  height: 6px;
  background: rgba(0, 0, 0, 0.1);
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.5s ease;
}

.progress-primary {
  background: linear-gradient(90deg, var(--primary-color), var(--primary-light));
}

.progress-success {
  background: linear-gradient(90deg, var(--success-color), #34e0a1);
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
  line-height: 2.2;
  color: var(--text-secondary);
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
  align-items: center;
  gap: 12px;
}

.similar-icon {
  font-size: 32px;
}

.similar-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  display: block;
}

.similar-cuisine {
  font-size: 13px;
  color: var(--text-light);
  display: block;
}

.similarity-badge {
  font-size: 13px;
  padding: 6px 14px;
  background: rgba(46, 196, 182, 0.15);
  color: var(--secondary-color);
  border-radius: 20px;
  font-weight: 600;
}

.action-buttons {
  display: flex;
  gap: 12px;
  justify-content: center;
  padding: 24px;
  margin-top: 16px;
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

  .food-header {
    flex-direction: column;
    text-align: center;
    padding: 24px;
  }

  .food-icon {
    font-size: 56px;
  }

  .food-name {
    font-size: 24px;
  }

  .nutrition-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }

  .nutrition-item {
    padding: 16px;
  }

  .nutrition-value-large {
    font-size: 26px;
  }

  .action-buttons {
    flex-direction: column;
  }
}
</style>

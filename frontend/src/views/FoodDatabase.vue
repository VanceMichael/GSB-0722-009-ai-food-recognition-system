<template>
  <div class="database-page">
    <div class="page-header">
      <h1 class="page-title">
        <span class="icon">📚</span>
        菜品数据库
      </h1>
      <div class="search-box">
        <input
          v-model="searchKeyword"
          type="text"
          class="search-input"
          placeholder="搜索菜品名称、菜系或食材..."
          @input="handleSearch"
        />
        <span class="search-icon">🔍</span>
      </div>
    </div>

    <div class="content-wrapper">
      <div v-if="loading" class="loading-state">
        <div class="loading-spinner"></div>
        <p>加载中...</p>
      </div>

      <div v-else-if="foodList.length === 0" class="empty-state">
        <div class="empty-state-icon">🍽️</div>
        <h3 class="empty-state-title">暂无菜品数据</h3>
        <p class="empty-state-desc">菜品数据库正在加载中</p>
      </div>

      <div v-else class="food-grid">
        <div
          v-for="food in filteredFoods"
          :key="food.name"
          class="food-card"
          @click="goToDetail(food.name)"
        >
          <div class="food-card-header">
            <div class="food-icon">🍜</div>
          </div>
          <div class="food-card-body">
            <h3 class="food-name">{{ food.name }}</h3>
            <div class="food-tags">
              <span v-if="food.cuisine" class="tag tag-secondary">
                {{ food.cuisine }}
              </span>
              <span class="tag tag-primary">
                {{ food.calories }} kcal
              </span>
            </div>
            <div v-if="food.tags && food.tags.length > 0" class="food-features">
              <span
                v-for="tag in food.tags.slice(0, 2)"
                :key="tag"
                class="feature-tag"
              >
                {{ tag }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { foodApi } from '../api'

const router = useRouter()

const loading = ref(true)
const foodList = ref([])
const searchKeyword = ref('')

const filteredFoods = computed(() => {
  if (!searchKeyword.value) {
    return foodList.value
  }
  const keyword = searchKeyword.value.toLowerCase()
  return foodList.value.filter(food =>
    food.name.toLowerCase().includes(keyword) ||
    (food.cuisine && food.cuisine.toLowerCase().includes(keyword)) ||
    (food.ingredients && food.ingredients.toLowerCase().includes(keyword))
  )
})

const loadFoods = async () => {
  try {
    const data = await foodApi.getFoodList()
    foodList.value = data
  } catch (error) {
    console.error('Load foods error:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = (event) => {
  searchKeyword.value = event.target.value
}

const goToDetail = (foodName) => {
  router.push(`/database/${encodeURIComponent(foodName)}`)
}

onMounted(() => {
  loadFoods()
})
</script>

<style scoped lang="scss">
.database-page {
  min-height: 100%;
}

.page-header {
  background: linear-gradient(135deg, var(--secondary-color), #3dd8c9);
  padding: 32px 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 20px;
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

.search-box {
  position: relative;
  flex: 1;
  max-width: 400px;
}

.search-input {
  width: 100%;
  padding: 14px 48px 14px 16px;
  border: none;
  border-radius: var(--radius-md);
  font-size: 15px;
  background: rgba(255, 255, 255, 0.95);
  box-shadow: var(--shadow-sm);
  transition: all var(--transition-fast);

  &:focus {
    outline: none;
    background: white;
    box-shadow: var(--shadow-md);
  }

  &::placeholder {
    color: var(--text-light);
  }
}

.search-icon {
  position: absolute;
  right: 16px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 18px;
  opacity: 0.5;
}

.content-wrapper {
  max-width: 1200px;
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
}

.food-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 24px;
}

.food-card {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
  cursor: pointer;
  transition: all var(--transition-normal);
  border: 2px solid transparent;

  &:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-lg);
    border-color: rgba(46, 196, 182, 0.3);
  }
}

.food-card-header {
  background: linear-gradient(135deg, #fff5e6, #f5fff5);
  padding: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.food-icon {
  font-size: 64px;
}

.food-card-body {
  padding: 20px;
}

.food-name {
  font-size: 18px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.food-tags {
  display: flex;
  gap: 8px;
  margin-bottom: 12px;
  flex-wrap: wrap;
}

.food-features {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.feature-tag {
  font-size: 11px;
  padding: 4px 8px;
  background: var(--bg-secondary);
  color: var(--text-secondary);
  border-radius: 8px;
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    text-align: center;
  }

  .page-title {
    font-size: 24px;
  }

  .search-box {
    max-width: 100%;
    width: 100%;
  }

  .content-wrapper {
    padding: 20px 16px;
  }

  .food-grid {
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
    gap: 16px;
  }

  .food-card-header {
    padding: 24px;
  }

  .food-icon {
    font-size: 48px;
  }

  .food-card-body {
    padding: 16px;
  }

  .food-name {
    font-size: 16px;
  }
}
</style>

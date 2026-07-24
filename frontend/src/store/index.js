import { createStore } from 'vuex'

export default createStore({
  state: {
    latestResult: null,
    isRecognizing: false,
    historyList: [],
    currentFood: null
  },
  getters: {
    latestResult: (state) => state.latestResult,
    isRecognizing: (state) => state.isRecognizing,
    historyList: (state) => state.historyList,
    currentFood: (state) => state.currentFood
  },
  mutations: {
    SET_LATEST_RESULT(state, result) {
      state.latestResult = result
    },
    SET_RECOGNIZING(state, status) {
      state.isRecognizing = status
    },
    SET_HISTORY_LIST(state, list) {
      state.historyList = list
    },
    SET_CURRENT_FOOD(state, food) {
      state.currentFood = food
    },
    ADD_TO_HISTORY(state, item) {
      state.historyList.unshift(item)
    },
    DELETE_FROM_HISTORY(state, id) {
      state.historyList = state.historyList.filter(item => item.id !== id)
    }
  },
  actions: {
    updateLatestResult({ commit }, result) {
      commit('SET_LATEST_RESULT', result)
    },
    updateRecognizing({ commit }, status) {
      commit('SET_RECOGNIZING', status)
    },
    updateHistoryList({ commit }, list) {
      commit('SET_HISTORY_LIST', list)
    },
    addToHistory({ commit }, item) {
      commit('ADD_TO_HISTORY', item)
    },
    deleteFromHistory({ commit }, id) {
      commit('DELETE_FROM_HISTORY', id)
    },
    setCurrentFood({ commit }, food) {
      commit('SET_CURRENT_FOOD', food)
    }
  }
})

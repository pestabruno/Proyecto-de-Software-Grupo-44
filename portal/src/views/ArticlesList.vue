<template>
  <div class="articles-list">
    <h1 class="articles-list__title">Listado de Artículos</h1>

    <div v-if="loading" class="articles-list__loading">Cargando...</div>
    <div v-if="error" class="articles-list__error">{{ error }}</div>

    <div v-else>
      <ul class="articles-list__items">
        <li v-for="article in articles" :key="article.id" class="articles-list__item">
          <router-link :to="{ name: 'ArticleDetail', params: { id: article.id }}" class="articles-list__link">
            <h2 class="articles-list__item-title">{{ article.title }}</h2>
          </router-link>
          <p class="articles-list__item-summary">{{ article.summary }}</p>
          <p class="articles-list__item-date">Publicado el: {{ formatDate(article.published_at) }}</p>
        </li>
      </ul>
      <div class="articles-list__pagination">
        <button @click="prevPage" :disabled="currentPage === 1" class="articles-list__btn">Anterior</button>
        <span class="articles-list__page-info">Página {{ currentPage }} de {{ totalPages }}</span>
        <button @click="nextPage" :disabled="currentPage === totalPages" class="articles-list__btn">Siguiente</button>
      </div>
    </div>
  </div>
</template>

<script>
import { useArticlesStore } from '@/stores/articlesStore';
import { onMounted, computed, ref } from 'vue';

export default {
  setup() {
    const store = useArticlesStore();

    const articles = computed(() => store.articles);
    const totalPages = computed(() => store.totalPages);
    const currentPage = computed(() => store.currentPage);
    const loading = computed(() => store.loading);
    const error = computed(() => store.error);

    onMounted(() => {
      store.fetchArticles();
    });

    const prevPage = () => {
      if (currentPage.value > 1) {
        store.fetchArticles({ page: currentPage.value - 1 });
      }
    };

    const nextPage = () => {
      if (currentPage.value < totalPages.value) {
        store.fetchArticles({ page: currentPage.value + 1 });
      }
    };

    const formatDate = (dateString) => {
      const options = { year: 'numeric', month: 'long', day: 'numeric' };
      return new Date(dateString).toLocaleDateString('es-ES', options);
    };

    return {
      articles,
      totalPages,
      currentPage,
      loading,
      error,
      prevPage,
      nextPage,
      formatDate,
    };
  },
};
</script>

<style scoped>

.articles-list {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
  background-color: var(--color-bg);
  color: var(--color-text);
}

.articles-list__title {
  color: var(--color-dark-sky-blue);
  font-size: 2.5em;
  margin-bottom: 20px;
  text-align: center;
}

.articles-list__loading {
  color: var(--color-stone-gray);
  font-style: italic;
  text-align: center;
}

.articles-list__error {
  color: var(--btn-delete);
  font-weight: bold;
  text-align: center;
}

.articles-list__items {
  list-style-type: none;
  padding: 0;
}

.articles-list__item {
  background-color: var(--color-bg);
  border: 1px solid var(--color-light-stone-gray);
  border-radius: 8px;
  margin-bottom: 20px;
  padding: 15px;
  transition: box-shadow 0.3s ease;
}

.articles-list__item:hover {
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
}

.articles-list__link {
  text-decoration: none;
}

.articles-list__item-title {
  color: var(--color-dark-sky-blue);
  font-size: 1.5em;
  margin-bottom: 10px;
}

.articles-list__item-summary {
  color: var(--color-text);
  margin-bottom: 10px;
}

.articles-list__item-date {
  color: var(--color-dark-stone-gray);
  font-size: 0.9em;
}

.articles-list__pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-top: 20px;
}

.articles-list__btn {
  background-color: var(--color-sky-blue);
  color: white;
  border: none;
  padding: 10px 15px;
  margin: 0 10px;
  border-radius: 5px;
  cursor: pointer;
  transition: background-color 0.3s ease;
}

.articles-list__btn:hover {
  background-color: var(--color-dark-sky-blue);
}

.articles-list__btn:disabled {
  background-color: var(--color-light-stone-gray);
  cursor: not-allowed;
}

.articles-list__page-info {
  color: var(--color-dark-stone-gray);
}

@media screen and (max-width: 768px) {
  .articles-list {
    padding: 15px;
  }

  .articles-list__title {
    font-size: 2em;
  }

  .articles-list__item-title {
    font-size: 1.3em;
  }
}
</style>
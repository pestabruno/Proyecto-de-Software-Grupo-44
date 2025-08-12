<template>
  <div class="article-detail">
    <h1 v-if="article" class="article-detail__title">{{ article.title }}</h1>
    <div v-if="loading" class="article-detail__loading">Cargando...</div>
    <div v-if="error" class="article-detail__error">{{ error }}</div>
    <div v-else-if="article" class="article-detail__content">
      <p class="article-detail__author"><strong>Autor:</strong> {{ autor }}</p>
      <p class="article-detail__date"><strong>Publicado:</strong> {{ formatDate(article.published_at) }}</p>
      <p class="article-detail__content-title"><strong>Contenido:</strong></p>
      <div v-html="article.content" class="article-detail__body"></div>
    </div>
  </div>
</template>

<script>
import { useArticlesStore } from '@/stores/articlesStore';
import { onMounted, computed, watch } from 'vue';
import { useRoute } from 'vue-router';

export default {
  setup() {
    const store = useArticlesStore();
    const route = useRoute();

    const fetchArticle = () => {
      const articleId = route.params.id;
      store.fetchArticleById(articleId);
    };

    onMounted(fetchArticle);

    watch(() => route.params.id, fetchArticle);

    const formatDate = (dateString) => {
      if (!dateString) return 'Fecha no disponible';
      const options = { year: 'numeric', month: 'long', day: 'numeric' };
      return new Date(dateString).toLocaleDateString('es-ES', options);
    };

    return {
      article: computed(() => store.article),
      autor: computed(() => store.autor),
      loading: computed(() => store.loading),
      error: computed(() => store.error),
      formatDate,
    };
  },
};
</script>

<style scoped>

.article-detail {
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;
  background-color: var(--color-bg);
  color: var(--color-text);
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.article-detail__title {
  color: var(--color-dark-sky-blue);
  font-size: 2.5em;
  margin-bottom: 20px;
}

.article-detail__loading {
  color: var(--color-stone-gray);
  font-style: italic;
}

.article-detail__error {
  color: var(--btn-delete);
  font-weight: bold;
}

.article-detail__content {
  line-height: 1.6;
}

.article-detail__author,
.article-detail__date {
  color: var(--color-dark-stone-gray);
  margin-bottom: 10px;
}

.article-detail__content-title {
  margin-top: 20px;
  font-size: 1.2em;
  color: var(--color-dark-sky-blue);
}

.article-detail__body {
  margin-top: 10px;
}

@media screen and (max-width: 768px) {
  .article-detail {
    padding: 15px;
  }

  .article-detail__title {
    font-size: 2em;
  }
}
</style>
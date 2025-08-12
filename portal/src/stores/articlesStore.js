import { defineStore } from 'pinia';
import axios from 'axios';

export const useArticlesStore = defineStore('articles', {
  state: () => ({
    articles: [],
    article: null,
    autor: null,
    totalPages: 0,
    currentPage: 1,
    loading: false,
    error: null,
  }),
  actions: {
    async fetchArticles({ author, published_from, published_to, page = 1, per_page = 25 } = {}) {
      this.loading = true;
      this.error = null;
      try {
        const params = {
          author,
          published_from,
          published_to,
          page,
          per_page,
        };
        const { data } = await axios.get('/api/articles', { params });
        this.articles = data.data;
        this.totalPages = data.total_pages;
        this.currentPage = data.page;
      } catch (err) {
        this.error = err.response?.data?.error || 'Error al obtener los artículos';
      } finally {
        this.loading = false;
      }
    },
    async fetchArticleById(id) {
      this.loading = true;
      this.error = null;
      this.article = null;
      this.autor = null;
      try {
        const { data } = await axios.get(`/api/articles/${id}`);
        this.article = data.data;
        this.autor = data.autor;
      } catch (err) {
        this.error = err.response?.data?.error || 'Error al obtener el artículo';
      } finally {
        this.loading = false;
      }
    },
  },
});

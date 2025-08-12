<template>
    <div class="layout">
      <header class="header">
        <div class="header-content">
          <RouterLink to="/">
            <img
              alt="Logo CEDICA"
              class="logo"
              src="@/assets/img/logo-cedica.png"
              width=auto
              height="80"
            />
          </RouterLink>
          <nav class="navbar">
            <RouterLink to="/" class="navbar-button">Inicio</RouterLink>
            <RouterLink to="/articles" class="navbar-button">Artículos</RouterLink>
            <RouterLink to="/contacts" class="navbar-button">Contacto</RouterLink>
          </nav>
        </div>
      </header>
      <main class="main-content">
        <RouterView />
      </main>
      <footer class="footer">
        <p>&copy; 2024 CEDICA. Todos los derechos reservados.</p>
      </footer>
    </div>
  </template>
  
  <script setup>
  import { RouterLink, RouterView } from 'vue-router';
  </script>
  
  <style>
  @import '@/assets/base.css';

  .main-content{
    min-height: 90vh;
  }

  .layout {
    display: flex;
    flex-direction: column;
    height: 100%;
    width:100%;
  }
  
  .header {
    background-color: var(--color-bg);
    border-bottom: 1px solid var(--color-sunset-orange);
    padding: 1rem 0;
    width: 100%;
  }
  
  .header-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
    width:100%;
    margin: 0 auto;
  }
  
  .logo {
    display: block;
  }
  
  .logo:hover{
    transform: scale(1.05);
  }

  .navbar {
    display: flex;
    gap: 1rem;
    margin-right: 20px;
  }
  
  .navbar-button {
    color: var(--color-text);
    text-decoration: none;
    font-size: 1rem;
    padding: 0.5rem 1rem;
    border-radius: 5px;
    transition: background-color 0.3s, transform 0.3s;
  }
  
  .navbar-button:hover,
  .navbar-button.router-link-active {
    background-color: var(--color-sunset-orange);
    color: var(--color-bg);
    transform: scale(1.05);
  }
  
  .main-content {
    flex-grow: 1;
    padding: 2rem;
    margin: 0 auto;
    width: 100%;
  }
  
  .footer {
    background-color: var(--color-dark-stone-gray);
    color: var(--color-bg);
    text-align: center;
    padding: 1rem;
    margin-top: auto;
    width:100%;
  }
  
  @media (max-width: 768px) {
    .header-content {
      flex-direction: column;
      align-items: center;
    }
  
    .navbar {
      margin-top: 1rem;
      flex-wrap: wrap;
      justify-content: center;
      margin: 0;
    }
    
    .navbar-button {
      font-size: 0.9rem;
      padding: 0.4rem 0.8rem;
    }
  }
  </style>
  
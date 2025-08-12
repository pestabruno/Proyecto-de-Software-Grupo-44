<template>
    <div class="home">
    <!-- Barra de navegación superior con los enlaces -->
    <nav class="navbar">
        <div class="navbar-links">
        <router-link to="/tareas" class="navbar-button">Tareas que Desarrolla</router-link>
        <router-link to="/contacto" class="navbar-button">Contacto</router-link>
        <router-link to="/articles" class="navbar-button">Noticias</router-link>
        </div>
    </nav>

    <!-- Sección de información general -->
    <section class="info-section">
        <h1>Bienvenidos a la Institución</h1>
        <h4>
        Aquí puedes colocar el texto que describe la institución. Esta es una
        sección de información general que dará contexto a los usuarios sobre
        lo que se realiza en la institución.
        </h4>
    </section>
    </div>
</template>

<script>
export default {
    name: 'Home',
};
</script>

<style scoped>
  /* Estilo para la barra de navegación */
.navbar {
    display: flex;
    justify-content: center;
    align-items: center;
    background-color: #333;
    padding: 10px 0;
}

.navbar-links {
    display: flex;
    justify-content: center;
    gap: 20px;
}

.navbar-button {
    color: white;
    text-decoration: none;
    font-size: 16px;
    padding: 10px 20px;
    background-color: #007bff;
    border-radius: 5px;
    transition: background-color 0.3s;
}

.navbar-button:hover {
    background-color: #0056b3;
}

  /* Estilo para la sección de información general */
.info-section {
    padding: 50px 20px;
    text-align: center;
    max-width: 800px;
    margin: 0 auto;
}

.info-section h1 {
    font-size: 2rem;
    margin-bottom: 20px;
}

.info-section p {
    font-size: 1.1rem;
    color: #333;
}
</style>

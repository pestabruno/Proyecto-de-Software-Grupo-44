<template>
  <div class="home">
    <section class="info-section">
      <h1>Bienvenidos a CEDICA</h1>
      <p>
        El Centro de Equitación para Personas con Discapacidad y Carenciadas, CEDICA, es una Asociación Civil sin Fines de Lucro, fundada en 1994 en la ciudad de La Plata, Provincia de Buenos Aires.
      </p>
      <h2>Nuestra Misión</h2>
      <p>
        La misión de CEDICA es la <strong>inclusión social</strong>. Trabajamos para igualar oportunidades, procurando la reinserción familiar, el logro de la escolaridad, la integración laboral y la mejora integral de la calidad de vida de nuestros alumnos y alumnas.
      </p>
      <h2>¿Qué es la Rehabilitación Ecuestre?</h2>
      <p>
        Es una terapia integral que apunta a la recuperación de la persona en sus dimensiones biológica, psíquica y social, utilizando al caballo de manera terapéutica.
      </p>
      <h2>Nuestros Alumnos y Alumnas</h2>
      <p>
        CEDICA atiende a personas con diversos niveles de discapacidad física y/o mental, muchas de las cuales enfrentan patologías asociadas o vulnerabilidad social.
      </p>
      <h2>Programa de Voluntariado</h2>
      <ul>
        <li>Capacitación para desempeñarse como Operadores de Pista.</li>
        <li>Compromiso de trabajar una tarde por semana durante un año.</li>
        <li>Complementan la tarea del Equipo de CEDICA.</li>
      </ul>
    </section>
  </div>
</template>

<script>
export default {
  name: "Home",
};
</script>

<style scoped>

.home{
  width: 100%;
}

.info-section {
  padding: 50px 40px;
  max-width: 800px;
  margin: 0 auto;
  background: #f9f9f9;
  border-radius: 10px;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  text-align: left;
}

.info-section h1 {
  font-size: 2.5rem;
  margin-bottom: 20px;
  color: #2c3e50;
  text-align: center;
}

.info-section h2 {
  font-size: 1.8rem;
  margin-top: 30px;
  color: #34495e;
}

.info-section h3 {
  font-size: 1.5rem;
  margin-top: 20px;
  color: #7f8c8d;
}

.info-section p {
  font-size: 1rem;
  line-height: 1.6;
  color: #555;
  margin-bottom: 15px;
}

.info-section ul {
  list-style-type: disc;
  margin-left: 20px;
}

.info-section ul li {
  font-size: 1rem;
  line-height: 1.6;
  color: #555;
}

.info-section strong {
  color: #e67e22;
}
</style>


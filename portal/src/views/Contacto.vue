<template>
  <div class="container-body">
    <h2 class="text-2xl font-bold mb-6 text-center">Contáctenos</h2>
    <form @submit.prevent="validateAndSubmit" class="space-y-4">
      <div class="form-item">
        <label for="name" class="block text-sm font-medium text-gray-700">Nombre</label>
        <input
          id="name"
          v-model="form.name"
          type="text"
          required
          maxlength="50"
          class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50"
        />
      </div>
      <div class="form-item">
        <label for="mail" class="block text-sm font-medium text-gray-700">Correo electrónico</label>
        <input
          id="mail"
          v-model="form.mail"
          type="email"
          required
          maxlength="255"
          class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50"
        />
      </div>
      <div class="form-item">
        <label for="body" class="block text-sm font-medium text-gray-700">Mensaje</label>
        <textarea
          id="body"
          v-model="form.body"
          rows="4"
          required
          maxlength="255"
          class="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-indigo-300 focus:ring focus:ring-indigo-200 focus:ring-opacity-50"
        ></textarea>
      </div>
      <div>
        <button
          type="submit"
          class="w-full flex justify-center py-2 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500"
        >
          Enviar
        </button>
      </div>
    </form>
    <p v-if="message" :class="{'text-green-600': !error, 'text-red-600': error}" class="mt-4 text-center">
      {{ message }}
    </p>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import axios from 'axios'

const form = reactive({
  name: '',
  mail: '',
  body: ''
})

const message = ref('')
const error = ref(false)

const validateForm = () => {
  if (!form.name || !form.mail || !form.body) {
    throw new Error('Por favor, complete todos los campos.')
  }

  if (/[^a-zA-Z\s]/.test(form.name)) {
    throw new Error('El nombre solo debe contener letras y espacios.');
  }


  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  if (!emailRegex.test(form.mail)) {
    throw new Error('Por favor, ingrese una dirección de correo electrónico válida.')
  }
}

const validateAndSubmit = async () => {
  try {
    validateForm()
    await submitForm()
  } catch (err) {
    message.value = err.message
    error.value = true
  }
}

const submitForm = async () => {
  try {
    console.log('Enviando datos:', form)
    const response = await axios.post('/api/contacts/', form, {
      headers: {
        'Content-Type': 'application/json'
      }
    })
    
    if (response.data.status === 'success') {
      message.value = 'Gracias por su mensaje. Nos pondremos en contacto pronto.'
      error.value = false
      Object.keys(form).forEach(key => form[key] = '')
    } else {
      throw new Error('El envío falló')
    }
  } catch (err) {
    message.value = err.response?.data?.error || 'Ocurrió un error. Por favor, intente nuevamente más tarde.'
    error.value = true
    console.error('Error al enviar el formulario:', err.response?.data || err.message)
  }
}
</script>

<style> 

.main-content{  
  display:flex;
  justify-content: center;
  align-items: center;
}

.container-body{
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    width: 50%;
    background-color: var(--color-bg);
    padding: 20px;
    border-radius: 8px;
}

form {
    display:flex;
    flex-direction: column;
    justify-content: space-between;
    align-items: center;
    width: 100%;
    background-color: var(--color-bg);
    padding: 10px;
    border-radius: 0.5rem;
}

input, textarea {
    background-color: var(--color-bg);
    border: 1px solid var(--color-stone-gray);
    border-radius: 0.375rem;
    padding: 0.5rem;
    font-size: 1rem;
    color: var(--color-text);
    transition: border-color 0.3s ease, box-shadow 0.3s ease;
}

.form-item{
    width: 100%;
    padding: 10px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

input:focus, textarea:focus {
    border-color: var(--color-dark-sky-blue);
    box-shadow: 0 0 0 3px rgba(166, 219, 235, 0.5);
    outline: none;
}

label {
    color: var(--color-dark-sunset-orange);
    font-weight: bold;
}

button {
    background-color: var(--color-sky-blue);
    color: var(--color-bg);
    border: none;
    border-radius: 0.375rem;
    padding: 0.5rem 1rem;
    font-size: 1rem;
    font-weight: bold;
    text-align: center;
    cursor: pointer;
    transition: background-color 0.3s ease, transform 0.2s ease;
}

button:hover {
    background-color: var(--color-dark-sky-blue);
    transform: scale(1.05);
}

button:focus {
    outline: none;
    box-shadow: 0 0 0 3px rgba(166, 219, 235, 0.5);
}

.text-grass-green {
    color: var(--color-grass-green);
}

.text-red-600 {
    color: red;
}

@media (max-width: 768px) {
  .container-body{
    width: 95%;
  }
}

</style>
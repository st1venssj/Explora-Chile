# Explora Chile — Plataforma de Experiencias Turísticas

Aplicación web desarrollada en **Django** y **Django REST Framework** para la gestión, búsqueda y reserva de experiencias turísticas en Chile, integrando pronóstico meteorológico en tiempo real.

---

## Características principales

- **Catálogo y Filtros:** Listado de experiencias publicadas con búsqueda por texto, filtro por categoría, rango de fechas y precio máximo.
- **Integración con API del Clima (Open-Meteo):** Consulta automática del pronóstico meteorológico (condición y temperaturas mínima/máxima) para experiencias programadas dentro de los próximos 14 días según sus coordenadas geográficas.
- **Gestión de Reservas y Cupos:** Registro e inicio de sesión de clientes, reserva de experiencias con validación de disponibilidad en tiempo real, cálculo automático de costo total y cancelación con liberación de cupos.
- **Panel de Administración:** Gestión de categorías, experiencias (con carga de imágenes y publicación) y reservas mediante Django Admin.
- **API REST:** Endpoints de consulta para experiencias y datos del sistema.

---

## Requisitos previos

- Python 3.10 o superior
- `pip` (gestor de paquetes de Python)
- Conexión a internet (para consultar la API externa del clima)

---

## Instalación y ejecución local

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/st1venssj/Explora-Chile.git](https://github.com/st1venssj/Explora-Chile.git)
   cd Explora-Chile
   ```

2. **Instalar dependencias:**
   ```bash
   py -m pip install -r requirements.txt
   ```

3. **Aplicar migraciones de la base de datos:**
   ```bash
   py manage.py migrate
   ```

4. **Crear un superusuario para acceder al panel administrativo:**
   ```bash
   py manage.py createsuperuser
   ```

5. **Iniciar el servidor de desarrollo:**
   ```bash
   py manage.py runserver
   ```

6. **Abrir en el navegador:**
   - **Catálogo público:** `http://127.0.0.1:8000/`
   - **Panel de administración:** `http://127.0.0.1:8000/admin/`

---

## Rutas principales del sistema

| Ruta | Descripción |
| :--- | :--- |
| `/` | Catálogo de experiencias turísticas con buscador y filtros |
| `/experiencia/<id>/` | Detalle de la experiencia, pronóstico del clima y formulario de reserva |
| `/mis-reservas/` | Historial de reservas del cliente autenticado y opción de cancelación |
| `/registro/` | Creación de cuenta para nuevos clientes |
| `/login/` | Inicio de sesión |
| `/admin/` | Panel administrativo de Django |

---

## Integrantes

- **Steven Zurita** — Modelos, panel administrativo, autenticación de clientes y módulo de reservas.
- **Dante** — Catálogo, filtros, integración con API de clima y endpoints de API REST.
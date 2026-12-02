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

## Preparación de datos de demostración

El repositorio ya incluye `db.sqlite3` con datos precargados. Si deseas cargar o modificar registros para la demostración:

1. Crea un superusuario con `py manage.py createsuperuser` e ingresa a `http://127.0.0.1:8000/admin/`.
2. Crea **Categorías** y **Experiencias** (con nombre, descripción, ubicación, latitud y longitud, imagen, fecha, duración, precio, capacidad máxima, categorías y estado **Publicada**).
3. Para probar el clima (próximos 14 días), crea al menos una experiencia dentro de los próximos 14 días y otra fuera de ese rango.
4. Crea usuarios clientes en Django Admin (o usa `/registro/`) para probar reservas y cancelaciones.

---

## Documentación de la API REST

API pública, de solo lectura y sin autenticación (solo método `GET`; retorna `200 OK` en éxito, `404 Not Found` si no existe o no está publicada, y `405 Method Not Allowed` en otros métodos).

* `GET /api/experiencias/` – Lista experiencias publicadas. Filtros opcionales: `q`, `categoria`, `fecha_desde`, `precio_max` (ej. `/api/experiencias/?categoria=1&precio_max=60000`).
* `GET /api/experiencias/<id>/` – Detalle de una experiencia publicada por `id`.

Ejemplo de respuesta (`200 OK` en `/api/experiencias/`):
```json
[
  {
    "id": 1,
    "nombre": "Trekking Base Torres del Paine",
    "ubicacion": "Torres del Paine, Magallanes",
    "latitud": -50.9423,
    "longitud": -73.4068,
    "fecha": "2026-12-10",
    "precio": 55000,
    "capacidad_maxima": 15,
    "cupos_disponibles": 12,
    "publicada": true,
    "categorias": [{"id": 1, "nombre": "Aventura"}]
  }
]
```

## Integrantes

- **Steven Zurita** — Modelos, panel administrativo, autenticación de clientes y módulo de reservas.
- **Dante** — Catálogo, filtros, integración con API de clima y endpoints de API REST.
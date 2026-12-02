import requests
from django.utils import timezone

# Diccionario de codigos WMO de Open-Meteo a descripciones en español
CODIGOS_CLIMA = {
    0: "Despejado",
    1: "Mayormente despejado",
    2: "Parcialmente nublado",
    3: "Nublado",
    45: "Neblina",
    48: "Niebla con escarcha",
    51: "Llovizna ligera",
    53: "Llovizna moderada",
    55: "Llovizna intensa",
    61: "Lluvia ligera",
    63: "Lluvia moderada",
    65: "Lluvia fuerte",
    71: "Nieve ligera",
    73: "Nieve moderada",
    75: "Nieve intensa",
    80: "Chubascos ligeros",
    81: "Chubascos moderados",
    82: "Chubascos fuertes",
    95: "Tormenta eléctrica",
}


def obtener_pronostico_14_dias(latitud, longitud, fecha_experiencia):
    """
    Consulta el pronostico diario para una experiencia si su fecha
    esta dentro de los proximos 14 días.
    Retorna un diccionario con temp_min, temp_max y condicion, o None.
    """
    # Obtiene la fecha actual segun la zona horaria configurada (Chile)
    hoy = timezone.localdate()
    # Calcula cuantos dias faltan desde hoy hasta la experiencia
    dias_diferencia = (fecha_experiencia - hoy).days

    # Solo mostrar pronostico para experiencias dentro de los proximos 14 días
    if dias_diferencia < 0 or dias_diferencia > 14:
        return None

    # Convierte la fecha a texto YYYY-MM-DD para la API
    fecha_str = fecha_experiencia.strftime("%Y-%m-%d")
    # Endpoint base de pronóstico de Open-Meteo
    url = "https://api.open-meteo.com/v1/forecast"
    # Parametros de consulta enviados a la API externa
    params = {
        "latitude": latitud,
        "longitude": longitud,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min", # Variables diarias solicitadas: codigo de clima y temps max/mín
        "timezone": "America/Santiago",
        "start_date": fecha_str,
        "end_date": fecha_str,
    }

    # Intenta realizar la petición HTTP y procesar la respuesta JSON
    try:
        # Envía el GET con límite de espera de 5 segundos
        respuesta = requests.get(url, params=params, timeout=5)
        # Lanza excepcion si el codigo HTTP indica error (4xx o 5xx)
        respuesta.raise_for_status()
        # Parsea el cuerpo de la respuesta como diccionario/JSON
        datos = respuesta.json()

        # Extrae el bloque de datos diarios (o diccionario vacío si no viene)
        daily = datos.get("daily", {})
        # Extrae la lista de fechas devueltas por la API
        fechas = daily.get("time", [])
        # Verifica que exista al menos un día en la respuesta
        if not fechas:
            return None

        # Obtiene el codigo meteorologico WMO del día consultado
        codigo = daily["weather_code"][0]
        # Obtiene la temperatura mínima estimada del dia
        temp_min = daily["temperature_2m_min"][0]
        # Obtiene la temperatura máxima estimada del dia
        temp_max = daily["temperature_2m_max"][0]

        # Construye y retorna el diccionario con los datos listos para la vista
        return {
            "temp_min": temp_min,
            "temp_max": temp_max,
            "condicion": CODIGOS_CLIMA.get(codigo, "Condición variable"), # Traduce el código WMO o usa texto por defecto
        }
    # Captura errores de red, JSON incompleto o formato
    except (requests.RequestException, KeyError, IndexError, ValueError):
        # Si la API externa falla o tarda mucho, no rompemos la vista
        return None # Devuelve None para que la vista siga funcionando sin caerse
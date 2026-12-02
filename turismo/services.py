from datetime import date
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
    Consulta el pronóstico diario para una experiencia si su fecha
    está dentro de los próximos 14 días.
    Retorna un diccionario con temp_min, temp_max y condicion, o None.
    """
    hoy = timezone.localdate()
    dias_diferencia = (fecha_experiencia - hoy).days

    # Solo mostrar pronostico para experiencias dentro de los proximos 14 días
    if dias_diferencia < 0 or dias_diferencia > 14:
        return None

    fecha_str = fecha_experiencia.strftime("%Y-%m-%d")
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": latitud,
        "longitude": longitud,
        "daily": "weather_code,temperature_2m_max,temperature_2m_min",
        "timezone": "America/Santiago",
        "start_date": fecha_str,
        "end_date": fecha_str,
    }

    try:
        respuesta = requests.get(url, params=params, timeout=5)
        respuesta.raise_for_status()
        datos = respuesta.json()

        daily = datos.get("daily", {})
        fechas = daily.get("time", [])
        if not fechas:
            return None

        codigo = daily["weather_code"][0]
        temp_min = daily["temperature_2m_min"][0]
        temp_max = daily["temperature_2m_max"][0]

        return {
            "temp_min": temp_min,
            "temp_max": temp_max,
            "condicion": CODIGOS_CLIMA.get(codigo, "Condición variable"),
        }
    except (requests.RequestException, KeyError, IndexError, ValueError):
        # Si la API externa falla o tarda mucho, no rompemos la vista
        return None
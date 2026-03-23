import math
import os

import requests
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# Pode trocar por variável de ambiente no Render/GitHub se quiser.
WINDY_API_KEY = os.getenv("WINDY_API_KEY", "rQKxyqtaerg4AmTLG3MaMpFd9uTYLYWO")
WINDY_URL = "https://api.windy.com/api/point-forecast/v2"


def ms_to_knots(value: float) -> float:
    return value * 1.943844


def direction_from_uv(u: float, v: float) -> float:
    # Direção METEOROLÓGICA: de onde o vento vem.
    ang = math.degrees(math.atan2(-u, -v))
    return ang % 360


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/health")
def health():
    return jsonify({"ok": True})


@app.get("/meteo")
def meteo():
    lat = request.args.get("lat", type=float)
    lon = request.args.get("lon", type=float)

    if lat is None or lon is None:
        return jsonify({"ok": False, "error": "Parâmetros lat e lon são obrigatórios."}), 400

    try:
        response = requests.post(
            WINDY_URL,
            headers={"Content-Type": "application/json"},
            json={
                "lat": lat,
                "lon": lon,
                "model": "gfs",
                "parameters": ["wind", "waves", "pressure", "rh"],
                "levels": ["surface"],
                "key": WINDY_API_KEY,
            },
            timeout=25,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException as exc:
        return jsonify({"ok": False, "error": f"Erro ao consultar Windy: {exc}"}), 502

    wind_u = (data.get("wind_u-surface") or [None])[0]
    wind_v = (data.get("wind_v-surface") or [None])[0]
    wave_height = (data.get("waves_height-surface") or [None])[0]
    wave_direction = (data.get("waves_direction-surface") or [None])[0]
    pressure = (data.get("pressure-surface") or [None])[0]
    humidity = (data.get("rh-surface") or [None])[0]

    wind_payload = None
    if wind_u is not None and wind_v is not None:
        speed_ms = math.sqrt(wind_u ** 2 + wind_v ** 2)
        wind_payload = {
            "u_ms": wind_u,
            "v_ms": wind_v,
            "speed_ms": round(speed_ms, 3),
            "speed_knots": round(ms_to_knots(speed_ms), 1),
            "direction_from_deg": round(direction_from_uv(wind_u, wind_v), 1),
        }

    wave_payload = None
    if wave_height is not None or wave_direction is not None:
        wave_payload = {
            "height_m": round(wave_height, 2) if wave_height is not None else None,
            "direction_deg": round(wave_direction, 1) if wave_direction is not None else None,
        }

    meteo_payload = {
        "pressure_hpa": round(pressure / 100, 1) if pressure is not None else None,
        "humidity_pct": round(humidity, 1) if humidity is not None else None,
    }

    return jsonify(
        {
            "ok": True,
            "lat": lat,
            "lon": lon,
            "wind": wind_payload,
            "wave": wave_payload,
            "meteo": meteo_payload,
            "raw_keys": sorted(list(data.keys())),
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)

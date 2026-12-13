from flask import Flask, render_template, request
import requests

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def home():

    city = "Rawalpindi"

    if request.method == "POST":
        city = request.form["city"]

    weather = None
    forecast = None
    error = None

    try:
        # Find the city
        url = "https://geocoding-api.open-meteo.com/v1/search"
        response = requests.get(url, params={"name": city})
        data = response.json()

        if "results" not in data:
            error = "City not found!"
        else:
            latitude = data["results"][0]["latitude"]
            longitude = data["results"][0]["longitude"]
            city = data["results"][0]["name"]

            # Get weather information
            url = "https://api.open-meteo.com/v1/forecast"

            response = requests.get(url, params={
                "latitude": latitude,
                "longitude": longitude,
                "current": [
                    "temperature_2m",
                    "relative_humidity_2m",
                    "apparent_temperature",
                    "wind_speed_10m",
                    "weather_code"
                ],
                "daily": [
                    "weather_code",
                    "temperature_2m_max",
                    "temperature_2m_min",
                    "precipitation_sum"
                ],
                "forecast_days": 5,
                "timezone": "auto"
            })

            data = response.json()

            current = data["current"]
            daily = data["daily"]

            # Current weather
            weather = {
                "time": current["time"],
                "temperature": round(current["temperature_2m"]),
                "feels_like": round(current["apparent_temperature"]),
                "humidity": current["relative_humidity_2m"],
                "wind": current["wind_speed_10m"],
                "description": "Weather code: " + str(current["weather_code"])
            }

            # Five-day forecast
            forecast = []

            for i in range(5):
                day = {
                    "date": daily["time"][i],
                    "description": "Weather code: " + str(daily["weather_code"][i]),
                    "max_temp": round(daily["temperature_2m_max"][i]),
                    "min_temp": round(daily["temperature_2m_min"][i]),
                    "rain": daily["precipitation_sum"][i]
                }

                forecast.append(day)

    except requests.RequestException:
        error = "Internet connection problem!"

    except (KeyError, IndexError, TypeError, ValueError):
        error = "Weather information is unavailable!"

    return render_template(
        "index.html",
        city=city,
        weather=weather,
        forecast=forecast,
        error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
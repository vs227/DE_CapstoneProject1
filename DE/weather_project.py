import requests
import psycopg2
from datetime import datetime
import matplotlib.pyplot as plt

API_KEY = "c1388c1ee21ea0bfb266ebd925dc3d4c"
CITY = "Mumbai"

url = f"http://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}&units=metric"

res = requests.get(url).json()
print("API Response:", res) 

if "main" not in res:
    print("Error fetching weather data:", res.get("message", "Unknown error"))
    exit()

temperature = res['main']['temp']
humidity = res['main']['humidity']
description = res['weather'][0]['description']
obs_time = datetime.fromtimestamp(res['dt'])

print(f"Weather in {CITY}: {temperature}°C, {humidity}%, {description} at {obs_time}")

try:
    conn = psycopg2.connect(
        dbname="weatherdb",
        user="weatheruser",
        password="weatherpass",  
        host="localhost",
        port="5432"
    )
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO weather_data (city, temperature, humidity, description, obs_time)
        VALUES (%s, %s, %s, %s, %s)
    """, (CITY, temperature, humidity, description, obs_time))

    conn.commit()
    print("Weather data inserted into PostgreSQL successfully!")

    cur.execute("""
        SELECT obs_time, temperature, humidity
        FROM weather_data
        ORDER BY obs_time DESC
        LIMIT 10;
    """)
    rows = cur.fetchall()

    cur.close()
    conn.close()

    times = [row[0] for row in rows][::-1]   
    temps = [row[1] for row in rows][::-1]
    hums  = [row[2] for row in rows][::-1]

    plt.figure(figsize=(10,5))
    plt.plot(times, temps, marker="o", label="Temperature (°C)")
    plt.plot(times, hums, marker="s", label="Humidity (%)")

    plt.title(f"Weather Trends in {CITY}")
    plt.xlabel("Observation Time")
    plt.ylabel("Values")
    plt.legend()
    plt.grid(True)
    plt.xticks(rotation=45)

    plt.tight_layout()
    plt.show()

except Exception as e:
    print("Database error:", e)
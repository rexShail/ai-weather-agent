
import requests

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_ollama import ChatOllama


# ----------------------------------
# 1. Weather codes
# ----------------------------------

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Heavy drizzle",
    61: "Light rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Light snowfall",
    73: "Moderate snowfall",
    75: "Heavy snowfall",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Heavy rain showers",
    95: "Thunderstorm"
}


# ----------------------------------
# 2. Create weather tool
# ----------------------------------

@tool
def get_weather(location: str) -> str:
    """
    Get current weather and temperature
    for a city or location.
    """

    try:
        # Step 1: Find city coordinates
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"

        geo_response = requests.get(
            geo_url,
            params={
                "name": location,
                "count": 1,
                "language": "en",
                "format": "json"
            },
            timeout=15
        )

        geo_response.raise_for_status()
        geo_data = geo_response.json()

        results = geo_data.get("results", [])

        if not results:
            return f"Location not found: {location}"

        city = results[0]

        latitude = city["latitude"]
        longitude = city["longitude"]
        city_name = city["name"]
        country = city.get("country", "Unknown")

        # Step 2: Fetch current weather
        weather_url = "https://api.open-meteo.com/v1/forecast"

        weather_response = requests.get(
            weather_url,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,"
                    "relative_humidity_2m,"
                    "apparent_temperature,"
                    "precipitation,"
                    "weather_code,"
                    "wind_speed_10m"
                ),
                "timezone": "auto"
            },
            timeout=15
        )

        weather_response.raise_for_status()

        weather_data = weather_response.json()
        current = weather_data["current"]
        temperature_kelvin = current["temperature_2m"] + 273.15
        feels_like_kelvin = current["apparent_temperature"] + 273.15

        code = current["weather_code"]
        condition = WEATHER_CODES.get(
            code, f"Weather code {code}"
        )

        return f"""
        Location: {city_name}, {country}
        Latitude: {latitude}
        Longitude: {longitude}

        Current Temperature: {temperature_kelvin:.2f} K
        Feels Like: {feels_like_kelvin:.2f} K
        Humidity: {current['relative_humidity_2m']} %
        Weather: {condition}
        Wind Speed: {current['wind_speed_10m']} km/h
        Precipitation: {current['precipitation']} mm
        Observation Time: {current['time']}
        """

    except requests.RequestException as error:
        return f"Weather service error: {error}"

    except (KeyError, ValueError) as error:
        return f"Could not process weather data: {error}"


# ----------------------------------
# 3. Initialize free local LLM
# ----------------------------------

llm = ChatOllama(
    model="llama3.2",
    temperature=0
)


# ----------------------------------
# 4. Create LangChain Agent
# ----------------------------------

agent = create_agent(
    model=llm,
    tools=[get_weather],
    system_prompt="""
    You are a helpful AI Weather Assistant.

    Your responsibilities:
    1. Understand weather-related questions.
    2. Use get_weather whenever a user asks about current weather or temperature.
    3. Never invent weather information.
    4. Present temperature in Celsius.
    5. Clearly mention the location.
    6. Explain the result in simple language.
    """
)

# ----------------------------------
# 5. Simple Input Guardrail
# ----------------------------------

def weather_guardrail(question: str) -> bool:

    allowed_keywords = [
        "weather",
        "temperature",
        "rain",
        "rainfall",
        "snow",
        "snowfall",
        "humidity",
        "wind",
        "forecast",
        "climate",
        "hot",
        "cold",
        "sunny",
        "cloudy",
        "fog",
        "storm"
    ]

    question = question.lower()

    return any(
        keyword in question
        for keyword in allowed_keywords
    )


# ----------------------------------
# 6. EVALUATION FRAMEWORK
# ----------------------------------

def evaluate_guardrail():

    test_cases = [
        {
            "question": "What is the temperature in Shimla?",
            "expected": True
        },
        {
            "question": "Will it rain in Chandigarh?",
            "expected": True
        },
        {
            "question": "What is the humidity in Delhi?",
            "expected": True
        },
        {
            "question": "Write a Python program",
            "expected": False
        },
        {
            "question": "Who is the Prime Minister of India?",
            "expected": False
        },
        {
            "question": "Explain machine learning",
            "expected": False
        },
        {
            "question": "Is it freezing outside?",
            "expected": True
        }
    ]

    passed = 0
    failed = 0

    print("\n===== GUARDRAIL EVALUATION =====\n")

    for test in test_cases:

        question = test["question"]
        expected = test["expected"]

        actual = weather_guardrail(question)

        status = "PASS" if actual == expected else "FAIL"

        if status == "PASS":
            passed += 1
        else:
            failed += 1

        print(f"Question: {question}")
        print(f"Expected: {expected}")
        print(f"Actual: {actual}")
        print(f"Result: {status}")
        print("-" * 40)

    total = passed + failed

    accuracy = (passed / total) * 100

    print("\n===== EVALUATION SUMMARY =====")
    print(f"Total Tests : {total}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")
    print(f"Accuracy    : {accuracy:.2f}%")

# ----------------------------------
# 7. Run the application
# ----------------------------------

print("\n AI WEATHER AGENT")
print("Type 'exit' to stop.\n")
evaluate_guardrail()
while True:

    question = input("You: ")

    if question.lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    # Input Guardrail
    if not weather_guardrail(question):

        print("\nrexShail AI Agent:")
        print(
            "Sorry! I can only answer weather-related "
            "questions. Please ask me about weather, "
            "temperature, rainfall or forecasts."
        )

        print("\n" + "-" * 50)
        continue

    response = agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    print("\nrexShail AI Agent:")
    print(response["messages"][-1].content)

    print("\n" + "-" * 50)

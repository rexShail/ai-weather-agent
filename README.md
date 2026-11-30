# AI Weather Agent

An interactive command-line weather assistant built with LangChain, Ollama, and Open-Meteo. It uses a local Llama 3.2 model to answer weather questions and calls a weather tool to retrieve current conditions for a requested location.

## Features

- Uses a local Ollama model, so no LLM API key is required
- Resolves city names through the Open-Meteo geocoding API
- Reports temperature, apparent temperature, humidity, precipitation, wind speed, weather condition, coordinates, and observation time
- Handles unknown locations and API or response errors
- Runs in an interactive terminal session

## Prerequisites

- Python 3.10 or newer
- [Ollama](https://ollama.com/) running locally
- Internet access for the Open-Meteo APIs

## Installation

1. Clone the repository and enter the project directory:

   ```bash
   git clone <repository-url>
   cd ai-weather-agent
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   On Windows:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install the Python dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Install and start Ollama, then download the Llama 3.2 model:

   ```bash
   ollama pull llama3.2
   ollama serve
   ```

   Keep Ollama running in a separate terminal.

## Usage

Start the weather agent:

```bash
python app.py
```

Enter a weather question at the prompt, for example:

```text
You: What is the weather in London?
You: How hot is it in Tokyo right now?
You: Check the temperature and wind speed in Mumbai
```

Type `exit` or `quit` to stop the application.

## Example

```text
You: What is the weather in Paris?

rexShail AI Agent:
The current temperature in Paris, France is 18 °C and it feels like 17 °C.
The sky is partly cloudy, humidity is 62%, and wind speed is 12 km/h.
```

## How It Works

1. The LangChain agent receives a question from the terminal.
2. When the question requires current weather data, the agent calls `get_weather`.
3. The tool uses the Open-Meteo geocoding API to find the location's coordinates.
4. It requests current weather data from the Open-Meteo forecast API.
5. The agent presents the returned data in Celsius and in simple language.

## Project Structure

```text
ai-weather-agent/
├── app.py           # Agent, weather tool, and interactive CLI
├── requirements.txt # Python dependencies
└── README.md
```

## Dependencies

- `langchain` — creates and runs the agent
- `langchain-ollama` — connects LangChain to the local Ollama model
- `requests` — calls the Open-Meteo geocoding and forecast APIs

## Notes

- The application uses the `llama3.2` Ollama model. It must be available locally before running `app.py`.
- Weather data is supplied by [Open-Meteo](https://open-meteo.com/) and does not require an API key.
- The default Ollama configuration is used. Ollama must be reachable at `http://localhost:11434`.
- API requests have a 15-second timeout.
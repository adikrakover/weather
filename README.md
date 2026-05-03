# MCP Weather Agent 🌦️

An intelligent AI agent that leverages the **Model Context Protocol (MCP)** to provide real-time weather information using Google's Gemini 2.0 Flash model.

## 🚀 Overview

This project demonstrates a sophisticated implementation of **Function Calling** and **Tool Use** in AI. The agent acts as a "Host" that connects to a specialized "Weather Server" via MCP. When a user asks about the weather, Gemini identifies the need for external data, calls the appropriate tool, and processes the live output from the server.

### Key Features
*   **MCP Architecture:** Uses the Model Context Protocol for seamless communication between the LLM and local tools.
*   **Real-time Interaction:** Fetches live weather data through automated browser actions or API calls (depending on your server implementation).
*   **Modern Python Stack:** Built with `uv` for lightning-fast dependency management and `asyncio` for non-blocking operations.
*   **Secure Configuration:** Implements `.env` integration to protect sensitive API keys.

## 🛠️ Tech Stack
*   **Language:** Python 3.10+
*   **LLM:** Google Gemini 2.0 Flash
*   **Frameworks:** 
    *   `mcp` (Model Context Protocol SDK)
    *   `google-genai`
    *   `python-dotenv`
*   **Tooling:** `uv` (Package Manager)

## 📦 Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/mcp-weather-project.git](https://github.com/YOUR_USERNAME/mcp-weather-project.git)
   cd mcp-weather-project
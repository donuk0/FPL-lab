
### **FPL AI Assistant**

An intelligent chatbot for Fantasy Premier League that provides data-driven, strategic advice.

This project is a Streamlit web application that serves as a personalized FPL assistant. It leverages a hybrid approach, combining a deterministic, heuristic-based engine for core FPL logic with a conversational AI powered by Google Gemini. The app helps FPL managers make smarter decisions by turning real-time data into actionable insights.

-----

### **Key Features**

  * **Personalized Team Analysis:** Input your FPL ID to get a detailed overview of your team, including player stats, form, and team value.
  * **Intelligent Chatbot:** A context-aware conversational agent that understands natural language queries and provides strategic FPL advice.
  * **Heuristic-Based Recommendations:** The app uses custom algorithms to suggest optimal transfers and captain picks based on player form, fixture difficulty, and user-defined preferences.
  * **Professional UI:** A clean, responsive user interface with player photos and a tab-based layout for a seamless user experience.
  * **Scalable Architecture:** The project is designed with a modular structure, making it easy to extend and maintain.

-----

### **Technical Stack**

  * **Python 3.11+** - Primary development language.
  * **Streamlit** - Web framework for rapid prototyping and interactive UI.
  * **Google Gemini API** - Large language model for AI responses.
  * **Pandas** - Data processing and analysis.
  * **PuLP** - Transfer optimization algorithms.
  * **FPL API** - Real-time player and team data.

-----

### **Local Setup & Run**

Follow these steps to get the app running on your local machine.

#### **Prerequisites**

  - Python 3.11+
  - Git

#### **Step-by-Step Instructions**

1.  **Clone the repository and set up a virtual environment:**
    ```bash
    git clone https://github.com/your-username/fpl-ai-assistant.git
    cd fpl-ai-assistant
    python -m venv .venv
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    ```
2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
3.  **Configure API keys:**
    Create a file named `.env` in the root directory and add your Google Gemini API key.
    ```ini
    GEMINI_API_KEY="your_gemini_api_key_here"
    ```
4.  **Run the app:**
    ```bash
    streamlit run app.py
    ```
5.  **Enter your FPL ID:**
    When the app opens, you will see a text box to enter your FPL ID. Use your own ID or the example below.
      - **Example ID:** 123456
6.  **Access the app:**
    Open your web browser and navigate to `http://localhost:8501`.

-----

### **Project Structure**

The codebase is organized into a clean, modular structure to ensure maintainability and scalability.

```
fpl-ai-assistant/
├── README.md                 # Main project documentation
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore file
├── app.py                    # Main Streamlit application
├── config.py                 # Configuration settings
└── app/
    ├── core/                 # Core business logic
    │   ├── fpl_data_client.py    # FPL API client
    │   └── data_processor.py     # Data processing utilities
    ├── services/             # Business services
    │   └── ai_fpl_agent.py       # Enhanced AI agent
    └── ui/                   # UI components
        ├── welcome.py            # Welcome page
        └── team_display.py       # Team visualization
```
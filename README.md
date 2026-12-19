# DealMind AI 🚀
### Your AI Sales Partner That Never Forgets.

DealMind AI is an AI-powered Sales Deal Intelligence Agent that helps sales teams manage customer conversations, remember important deal information, prepare for meetings, and identify potential deal risks.

Unlike traditional sales tools that require representatives to manually track every interaction, DealMind AI uses long-term AI memory to retain customer history and retrieve relevant information whenever needed.

## 🎯 Problem Statement

Sales representatives interact with multiple customers and handle numerous meetings, requirements, objections, and follow-ups.

Important information can easily get lost between conversations, leading to:
- Forgotten customer requirements.
- Repeated questions during meetings.
- Missed objections and follow-ups.
- Difficulty tracking deal progress.
- Lack of visibility into potential deal risks.

Traditional tools often depend on manual record-keeping, making it difficult to maintain complete customer context.

## 💡 Our Solution

DealMind AI acts as an intelligent sales assistant that remembers customer interactions using Hindsight's long-term memory.

It retrieves relevant historical information and uses an LLM to generate contextual insights, helping sales representatives make better-informed decisions.

## ✨ Key Features

### 1. Customer Dashboard
- View customer information and meeting history.
- Track customer interactions.
- Access previously stored requirements and important details.

### 2. Add Meeting Notes
- Store new customer meeting notes.
- Retain important information in long-term memory.
- Maintain customer-specific conversation history.

### 3. AI Meeting Preparation
- Retrieve relevant information from previous meetings.
- Understand customer requirements and pain points.
- Prepare contextual insights for upcoming meetings.

### 4. Deal Risk Analysis
- Identify confirmed and potential deal risks.
- Display supporting evidence from customer history.
- Highlight missing information.
- Generate recommended actions for sales representatives.

### 5. Persistent AI Memory
- Uses Hindsight Cloud for long-term memory.
- Retains information across multiple interactions.
- Retrieves relevant historical context when required.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive web application |
| Hindsight Cloud | Long-term AI memory |
| Groq API | LLM-powered analysis and responses |

## 🏗️ System Architecture

```text
       Sales Representative
                |
                v
       Streamlit Frontend
                |
                v
        DealMind Backend
                |
         +------+------+
         |             |
         v             v
    Hindsight Cloud   Groq API
    (Long-term        (AI Analysis
      Memory)          & Responses)
         |             |
         +------+------+
                |
                v
       Contextual AI Insights
                |
                v
       Sales Decision Support
```

### How It Works

1. The sales representative enters customer meeting notes.
2. DealMind AI stores the information using Hindsight Cloud.
3. When preparing for a meeting or analyzing a deal, the application retrieves relevant customer history.
4. Retrieved context is provided to the Groq-powered LLM.
5. The application generates contextual meeting insights, risk analysis, and recommended actions.

## 📂 Project Structure

```text
DealMind-AI/
│
├── app.py
├── backend/
│   ├── __init__.py
│   ├── config.py
│   ├── dealmind_service.py
│   ├── groq_service.py
│   └── hindsight_service.py
│
├── data/
│   └── .gitkeep
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### Prerequisites
- Python 3.10 or later (depending on dependency compatibility).
- Groq API key.
- Hindsight Cloud API key and an existing memory bank.

### 1. Clone the Repository

```bash
git clone https://github.com/SuruguriSaiHamsini/DealMind-AI.git
cd DealMind-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

Windows:
```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Add your credentials:

```env
GROQ_API_KEY=your_groq_api_key
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BASE_URL=https://api.hindsight.ai
HINDSIGHT_BANK_ID=your_existing_memory_bank_id
```

Replace the placeholder values with your actual credentials.

**Important:** Never upload your `.env` file or expose API keys publicly.

### 5. Run the Application

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🔐 Security and Data Handling

- API credentials are stored in environment variables.
- `.env` and virtual environment files are excluded through `.gitignore`.
- Customer-specific information is retrieved using customer-based filtering.
- AI-generated insights are grounded in retrieved customer context, with missing information identified rather than assumed.

## 🚀 Future Scope

- CRM platform integrations.
- Automated follow-up reminders.
- Sales pipeline forecasting.
- Advanced deal health scoring.
- Multi-user collaboration.
- More detailed sales performance analytics.

## 👩‍💻 Project

**DealMind AI — Your AI Sales Partner That Never Forgets.**

Built using Python, Streamlit, Hindsight Cloud, and Groq.

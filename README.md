<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/66c627ec-4b4f-4dca-a075-9c9916473e64" />
<img width="1920" height="1080" alt="image" src="https://github.com/user-attachments/assets/6746eeb3-451c-4beb-8073-e713537c1ddc" />


# ⚡ AI Sales Agent — Autonomous Outbound Sales Automation

An end-to-end autonomous AI SDR (Sales Development Representative) built using LangGraph that discovers potential leads, enriches company profiles, scores buying intent, generates personalized cold emails, executes outreach campaigns, and creates automated follow-up sequences.

Built with **LangGraph**, **LangChain**, **Groq (Llama 3.3 70B)**, **Tavily Search**, **SMTP**, and **Streamlit**.

---

# 🚀 Features

* Autonomous lead discovery using real-time market signals
* Company profile enrichment and contact research
* LLM-powered intent scoring (0-100)
* Personalized cold email generation
* SMTP-based email delivery
* Automated Day 3 / Day 7 / Day 14 follow-up generation
* Interactive Streamlit dashboard
* Dry-run mode for safe testing
* Conditional workflow orchestration using LangGraph

---

# 🏗️ Architecture

```text
[Signal Scanner]
        │
        ▼
[Profile Enricher]
        │
        ▼
[Email Writer]
        │
        ▼
[Outreach Executor]
        │
        ▼
[Follow-up Manager]
```

Conditional routing:

```text
No Leads Found
      │
      ▼
     END

No Qualified Leads
      │
      ▼
     END
```

Each component is implemented as an independent LangGraph node with shared typed state.

---

# 🧠 Workflow

### 1. Signal Scanner

Searches the web for:

* Funding announcements
* Hiring signals
* Product launches
* Expansion activities
* Growth indicators

using Tavily Search.

---

### 2. Profile Enricher

Enriches discovered companies with:

* Industry
* Employee count
* Decision-maker roles
* Contact information
* Company context
* Business pain points

Calculates an intent score between 0-100.

---

### 3. Email Writer

Generates:

* Personalized cold email subject lines
* Personalized email body
* Context-aware messaging
* Pain-point-driven outreach

based on enriched lead information.

---

### 4. Outreach Executor

Handles:

* SMTP email delivery
* Email status tracking
* Dry-run simulation mode
* Delivery logging

---

### 5. Follow-up Manager

Automatically generates:

* Day 3 follow-up
* Day 7 follow-up
* Day 14 follow-up

for each qualified lead.

---

# 📁 Project Structure

```text
ai-sales-agent/
│
├── app.py
├── main.py
├── state.py
├── requirements.txt
│
├── nodes/
│   ├── signal_scanner.py
│   ├── profile_enricher.py
│   ├── email_writer.py
│   ├── outreach_executor.py
│   └── followup_manager.py
│
├── prompts/
│   └── email_prompts.py
│
├── tools/
│   ├── search_tools.py
│   └── email_tools.py
│
└── .env.example
```

---

# ⚙️ Installation

## Clone Repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-sales-agent.git

cd ai-sales-agent
```

---

## Create Virtual Environment

```bash
python -m venv venv
```

Linux / Mac:

```bash
source venv/bin/activate
```

Windows:

```bash
venv\Scripts\activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 🔑 Environment Variables

Create a `.env` file:

```bash
cp .env.example .env
```

Example:

```env
GROQ_API_KEY=your_groq_key

TAVILY_API_KEY=your_tavily_key

DRY_RUN=true

SMTP_EMAIL=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

---

# 📧 Sending Real Emails

By default:

```env
DRY_RUN=true
```

No emails are actually sent.

The system only simulates delivery.

---

## Enable Real Email Sending

Change:

```env
DRY_RUN=false
```

---

## Gmail SMTP Setup

### Step 1

Enable 2-Factor Authentication on your Google Account.

---

### Step 2

Generate an App Password:

Google Account

→ Security

→ App Passwords

→ Mail

→ Generate Password

---

### Step 3

Use the generated password:

```env
SMTP_EMAIL=youremail@gmail.com

SMTP_PASSWORD=abcd efgh ijkl mnop
```

---

### Step 4

Run the application:

```bash
streamlit run app.py
```

Emails will now be delivered through Gmail SMTP.

---

# 🖥️ Running The Application

## Streamlit Dashboard

```bash
streamlit run app.py
```

---

## LangGraph Pipeline

```bash
python main.py
```

---

# 📊 Dashboard Metrics

The dashboard displays:

* Leads Found
* Qualified Leads
* Emails Generated
* Average Enrichment Time
* Lead Profiles
* Outreach Emails
* Follow-up Sequences

---

# 🛠️ Tech Stack

### Frameworks

* LangGraph
* LangChain
* Streamlit

### LLM

* Groq
* Llama 3.3 70B Versatile

### Search

* Tavily Search API

### Communication

* SMTP
* Gmail App Passwords

### Language

* Python

---

# 🎯 Use Cases

* AI SDR Automation
* Lead Generation
* Outbound Prospecting
* Sales Automation
* Startup Growth Teams
* B2B SaaS Outreach
* Business Development

---

# 📈 Potential Impact

This project demonstrates:

* Agentic AI workflows
* Multi-step autonomous systems
* LLM-powered decision making
* Personalized content generation
* Tool calling and external integrations
* Production-style workflow orchestration

---

# 📝 Resume Bullet

Built an autonomous AI SDR agent using LangGraph that discovers leads, enriches company profiles, scores buying intent, generates personalized outreach emails, automates follow-up sequences, and executes outbound sales workflows through a Streamlit dashboard.

---

# 🔮 Future Improvements

* LinkedIn lead sourcing
* CRM integrations (HubSpot, Salesforce)
* Email open tracking
* Multi-channel outreach
* RAG-based company research
* Human-in-the-loop approval workflow
* Campaign analytics dashboard

---

# 📄 License

MIT License

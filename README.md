<div align="center">

# AgentOps

### AI-Powered Business Operations & Delivery Intelligence Platform

Machine Learning · Agentic AI · Predictive Analytics · Workflow Automation

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://ai-agentops-akshay.streamlit.app)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github)](https://github.com/AKsHAY-528/AgentOps)
[![CI](https://github.com/AKsHAY-528/AgentOps/actions/workflows/ci.yml/badge.svg)](https://github.com/AKsHAY-528/AgentOps/actions)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![ScikitLearn](https://img.shields.io/badge/Scikit--Learn-F7931E?logo=scikitlearn&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-4285F4?logo=googlegemini&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-1C3C3C)
![Tests](https://img.shields.io/badge/Automated%20Tests-84-success)

---

[Live Application](https://ai-agentops-akshay.streamlit.app) ·
[Architecture](#system-architecture) ·
[ML Results](#machine-learning-results) ·
[Installation](#installation) ·
[Application Gallery](#application-gallery)

</div>

---

## Overview

AgentOps is an end-to-end AI business operations platform that
combines predictive machine learning, SQL analytics, intelligent
agents and automated reporting.

The application analyzes historical e-commerce delivery performance,
predicts potential delays for pending orders and helps operations
teams prioritize shipments requiring attention.

The project covers the complete development lifecycle, including
data generation, exploratory analysis, model experimentation,
agent orchestration, API development, automated testing,
containerization and cloud deployment.

![AgentOps Dashboard](docs/screenshots/overview.png)

## Live Demonstration

Access the deployed application without installing any software.

**[Launch AgentOps](https://ai-agentops-akshay.streamlit.app)**

The public application uses synthetic data and a trained machine
learning pipeline. It includes interactive analytics, individual
order predictions, rule-based business queries, PDF generation and
simulated email approval.

The full local implementation includes Gemini-powered tool calling,
LangGraph orchestration, FastAPI services and conversation memory.

## Project Highlights

| Category | Achievement |
|---|---:|
| Synthetic orders | 10,000 |
| Historical deliveries | 9,000 |
| Pending orders | 1,000 |
| ML models evaluated | 5 |
| ML input features | 9 |
| AI tools | 13 |
| FastAPI endpoints | 24 |
| Automated tests passed locally | 84 |
| Dashboard modules | 6 |
| Optimized test recall | 72.27% |
| Test ROC AUC | 0.7133 |

## Business Problem

E-commerce operations teams frequently encounter challenges involving
delivery delays, warehouse congestion, logistics partner performance
and manual reporting.

AgentOps addresses these challenges through four capabilities.

- **Descriptive analytics** — Understand historical delivery performance.
- **Predictive analytics** — Estimate delay risk for pending orders.
- **Conversational analytics** — Retrieve business insights using natural language.
- **Workflow automation** — Generate reports and prepare communications for review.

## Core Features

### Business Intelligence

- Historical delivery performance analysis
- City-level delivery comparisons
- Delivery partner benchmarking
- Weather and traffic analysis
- Warehouse utilization analysis
- Interactive charts and downloadable CSV files

### Machine Learning

- Automated preprocessing pipelines
- Numerical and categorical feature transformation
- Multiple classification algorithms
- Cross-validation and hyperparameter tuning
- Decision threshold optimization
- Batch and individual order predictions
- Risk-based order prioritization
- Model serialization and evaluation

### Agentic AI

- Google Gemini integration
- Dynamic function calling
- Structured tool schemas
- Intent classification and routing
- LangGraph workflow orchestration
- Multi-step business analysis
- Conversation memory
- Session isolation
- Grounded answers using operational data

### Workflow Automation

- Automated business chart generation
- PDF business reports
- Email draft generation
- Human approval and rejection workflows
- Simulated email delivery
- Approved live email delivery through the local CLI

### Software Engineering

- Modular Python architecture
- FastAPI REST services
- Interactive Swagger documentation
- Streamlit dashboard
- Docker containerization
- Docker Compose networking
- Health checks
- Automated testing
- GitHub Actions continuous integration

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Programming | Python 3.12 |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Database | SQLite, SQLAlchemy |
| Generative AI | Google Gemini |
| Agent Orchestration | LangGraph |
| Backend | FastAPI, Uvicorn |
| Frontend | Streamlit |
| Visualization | Plotly, Matplotlib |
| Reporting | ReportLab |
| Model Persistence | Joblib |
| Testing | Unittest |
| Containerization | Docker, Docker Compose |
| Continuous Integration | GitHub Actions |
| Demo Hosting | Streamlit Community Cloud |
| Version Control | Git, GitHub |

---

## System Architecture

The full application separates the presentation layer, API services,
agent orchestration, business tools and data storage.

```mermaid
flowchart TB

    USER([Business User])

    subgraph UI["Presentation Layer"]
        ST[Streamlit Dashboard]
        SW[Swagger UI]
    end

    subgraph API["Application Layer"]
        FAST[FastAPI Backend]
        SESSION[Session Manager]
        ROUTES[API Routes]
    end

    subgraph AGENT["Intelligent Agent Layer"]
        GRAPH[LangGraph Workflow]
        ROUTER[Intent Router]
        GEMINI[Gemini Tool Agent]
        MEMORY[Conversation Memory]
        MULTI[Multi-Step Workflow]
    end

    subgraph TOOLS["Business Tools"]
        SQL[SQL Analytics]
        PRED[ML Predictions]
        REPORT[PDF Reporting]
        EMAIL[Email Automation]
    end

    subgraph DATA["Data and Model Layer"]
        DB[(SQLite Database)]
        MODEL[Trained ML Pipeline]
        FILES[(Generated Reports)]
    end

    USER --> ST
    USER --> SW

    ST --> FAST
    SW --> FAST

    FAST --> ROUTES
    ROUTES --> SESSION
    SESSION --> GRAPH

    GRAPH <--> MEMORY
    GRAPH --> ROUTER

    ROUTER --> GEMINI
    ROUTER --> MULTI

    GEMINI --> SQL
    GEMINI --> PRED

    MULTI --> SQL
    MULTI --> PRED

    ROUTES --> SQL
    ROUTES --> PRED
    ROUTES --> REPORT
    ROUTES --> EMAIL

    SQL --> DB
    PRED --> DB
    PRED --> MODEL

    REPORT --> SQL
    REPORT --> PRED
    REPORT --> FILES

    EMAIL --> APPROVAL{Human Approval}

    APPROVAL -->|Approved| PREVIEW[Approved Draft / Dry Run]
    APPROVAL -->|Rejected| CANCEL[Cancel Request]

    style ST fill:#2563eb,color:#fff
    style FAST fill:#059669,color:#fff
    style GRAPH fill:#7c3aed,color:#fff
    style GEMINI fill:#2563eb,color:#fff
    style MODEL fill:#d97706,color:#fff
    style APPROVAL fill:#be123c,color:#fff
```

## Public Cloud Architecture

The public demonstration uses a lightweight deployment architecture
that performs inference directly inside Streamlit.

```mermaid
flowchart LR

    USER([Visitor]) --> APP[Streamlit Cloud]

    APP --> DATA[(Synthetic CSV)]
    APP --> ML[Trained ML Model]
    APP --> QA[Business Query Engine]
    APP --> PDF[PDF Generator]
    APP --> EMAIL[Email Approval Simulation]

    DATA --> ML

    style APP fill:#e11d48,color:#fff
    style ML fill:#2563eb,color:#fff
    style DATA fill:#059669,color:#fff
```

### Deployment Comparison

| Feature | Full Docker Application | Public Cloud Demo |
|---|---|---|
| Interactive dashboard | Yes | Yes |
| ML inference | Yes | Yes |
| Individual predictions | Yes | Yes |
| Business analytics | Yes | Yes |
| Data source | SQLite | Synthetic CSV |
| Gemini integration | Yes | Disabled |
| LangGraph workflows | Yes | Disabled |
| Rule-based queries | Yes | Yes |
| FastAPI backend | Yes | No |
| PDF reports | Five pages | Three pages |
| Email approval | Yes | Simulated |
| Live email | Approved local CLI | Disabled |

---

## Dataset

The project uses a synthetic e-commerce dataset containing
10,000 orders.

| Order Status | Records | Percentage |
|---|---:|---:|
| Delivered | 9,000 | 90% |
| Pending | 1,000 | 10% |
| Total | 10,000 | 100% |

### Input Features

| Feature | Description |
|---|---|
| order_value | Total order value |
| distance_km | Delivery distance |
| warehouse_load | Warehouse utilization |
| customer_city | Destination city |
| product_category | Product classification |
| payment_method | Payment category |
| delivery_partner | Assigned logistics provider |
| weather_condition | Weather conditions |
| traffic_level | Traffic conditions |

### Target Variable

`is_delayed`

- `0` — Delivered on time
- `1` — Delivered late

Pending orders are reserved for inference because their final
delivery outcomes are unknown.

---

## Machine Learning Pipeline

```mermaid
flowchart TD

    A[10000 Synthetic Orders] --> B{Order Status}

    B -->|Delivered| C[9000 Historical Orders]
    B -->|Pending| D[1000 Pending Orders]

    C --> E[Feature Preparation]

    E --> F[Training Set 6300]
    E --> G[Validation Set 1350]
    E --> H[Test Set 1350]

    F --> I[Preprocessing Pipeline]

    I --> J[Train Five Classifiers]

    J --> K[Cross Validation and Tuning]

    K --> L[Threshold Optimization]
    G --> L

    L --> M[Final Model Selection]

    M --> N[Held-Out Test Evaluation]
    H --> N

    N --> O[Serialized ML Pipeline]

    O --> P[Batch Inference]
    D --> P

    P --> Q{Risk Classification}

    Q --> R[High Risk]
    Q --> S[Medium Risk]
    Q --> T[Low Risk]

    style O fill:#2563eb,color:#fff
    style R fill:#dc2626,color:#fff
    style S fill:#d97706,color:#fff
    style T fill:#059669,color:#fff
```

### Models Evaluated

| Algorithm | Purpose |
|---|---|
| Dummy Classifier | Establish a baseline |
| Logistic Regression | Interpretable probability estimation |
| Decision Tree | Nonlinear decision rules |
| Random Forest | Ensemble learning |
| Gradient Boosting | Sequential error correction |

### Model Selection

Logistic Regression and Gradient Boosting were selected for
hyperparameter tuning and threshold analysis.

Logistic Regression was selected for the final pipeline based on
competitive validation performance, interpretability and its
operating characteristics at the selected threshold.

---

## Machine Learning Results

### Final Model Configuration

| Parameter | Value |
|---|---|
| Algorithm | Logistic Regression |
| Model Version | 1.0.0 |
| Training Records | 6,300 |
| Validation Records | 1,350 |
| Testing Records | 1,350 |
| Input Features | 9 |
| Classification Threshold | 0.24 |

### Held-Out Test Performance

| Metric | Default Threshold | Optimized Threshold |
|---|---:|---:|
| Threshold | 0.50 | 0.24 |
| Accuracy | 75.48% | 60.74% |
| Precision | 65.28% | 38.88% |
| Recall | 25.07% | **72.27%** |
| F1 Score | 0.3622 | **0.5056** |
| F2 Score | 0.2859 | **0.6168** |
| ROC AUC | 0.7133 | 0.7133 |
| Average Precision | 0.5162 | 0.5162 |

### Confusion Matrix Comparison

| Outcome | Default | Optimized |
|---|---:|---:|
| True Negatives | 925 | 549 |
| False Positives | 50 | 426 |
| False Negatives | 281 | 104 |
| True Positives | 94 | 271 |
| Total Alerts | 144 | 697 |

### Threshold Optimization Impact

Lowering the classification threshold from 0.50 to 0.24 resulted in:

- 47.20 percentage-point improvement in recall.
- 177 additional delayed orders detected.
- Approximately 63% fewer missed delays.
- Improved F1 and F2 scores.
- 376 additional false alerts.

The optimized threshold prioritizes delay detection while increasing
the manual review workload.

The threshold was selected using validation data and evaluated on a
separate held-out test set.

![Model Performance](docs/screenshots/model_performance.png)

---

## Business Insights

### Historical Delivery Performance

| Metric | Result |
|---|---:|
| Historical Deliveries | 9,000 |
| Delayed Deliveries | 2,497 |
| Historical Delay Rate | 27.74% |
| Highest City Delay Rate | Pune — 29.90% |
| Lowest City Delay Rate | Mumbai — 25.52% |
| Highest Partner Delay Rate | Courier_D — 35.71% |
| Storm Condition Delay Rate | 57.31% |
| High Warehouse Load Delay Rate | 43.26% |

These results describe associations within the synthetic dataset.

### Pending Order Risk Distribution

| Risk Level | Orders | Percentage |
|---|---:|---:|
| High | 32 | 3.20% |
| Medium | 481 | 48.10% |
| Low | 487 | 48.70% |
| Total | 1,000 | 100% |

| Business Metric | Value |
|---|---:|
| Flagged Orders | 513 |
| Flagged Order Rate | 51.30% |
| Average Predicted Risk | 27.56% |
| Flagged Order Value | INR 13,953,049 |
| High-Risk Order Value | INR 1,136,597 |

Risk classifications are predictions. Actual outcomes for pending
orders remain unknown.

Order values should not be interpreted as financial losses or
savings.

---

## Agentic AI Workflow

The full application uses Gemini and LangGraph to select tools,
retrieve operational data and coordinate multi-step tasks.

### Example Business Request

> Find the worst-performing city and show its top five risky orders.

### Workflow Execution

```mermaid
sequenceDiagram

    actor User
    participant UI as Streamlit
    participant API as FastAPI
    participant Agent as LangGraph
    participant SQL as SQL Tool
    participant ML as Prediction Tool

    User->>UI: Submit business question
    UI->>API: Send authenticated session request
    API->>Agent: Execute workflow
    Agent->>SQL: Retrieve city performance
    SQL-->>Agent: Historical delivery statistics
    Agent->>Agent: Identify worst-performing city
    Agent->>ML: Retrieve top risk orders for that city
    ML-->>Agent: Predicted order risks
    Agent->>Agent: Generate combined response
    Agent-->>API: Business insights
    API-->>UI: Return response
    UI-->>User: Display recommendations
```

### Example Queries

- Which delivery partner has the highest delay percentage?
- Which city has the worst delivery performance?
- Show the top five risky pending orders.
- What is the predicted risk for order ORD09597?
- Compare historical delivery delays and pending order risks.
- Find the worst-performing city and show its riskiest orders.

---

## Application Gallery

### 1. Operations Overview

![Overview](docs/screenshots/overview.png)

### 2. Business Analytics

![Analytics](docs/screenshots/analytics.png)

### 3. Machine Learning Predictions

![Predictions](docs/screenshots/predictions.png)

### 4. Individual Order Prediction

![Order Prediction](docs/screenshots/order_prediction.png)

### 5. Operations Assistant

![Assistant](docs/screenshots/assistant.png)

### 6. Automated PDF Reporting

![Reports](docs/screenshots/report.png)

### 7. Human Approval Workflow

![Email Approval](docs/screenshots/email.png)

### 8. FastAPI Documentation

![Swagger](docs/screenshots/swagger.png)

### 9. Continuous Integration

![CI Pipeline](docs/screenshots/ci.png)

---

## Project Structure

```text
AgentOps/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .streamlit/
│   └── config.toml
├── agents/
├── api/
│   ├── routes/
│   ├── main.py
│   └── session_manager.py
├── app/
├── cloud/
│   ├── assets/
│   ├── prepare_cloud.py
│   ├── requirements.txt
│   └── streamlit_app.py
├── data/
├── database/
├── docs/
│   ├── architecture/
│   └── screenshots/
├── experiments/
├── frontend/
├── ml/
├── models/
├── notebooks/
├── reports/
├── tests/
├── tools/
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## Installation

### Prerequisites

- Python 3.12
- Git
- Docker Desktop for the containerized application
- Gemini API credentials for the full AI assistant

### Clone the Repository

```bash
git clone https://github.com/AKsHAY-528/AgentOps.git

cd AgentOps
```

### Option 1 — Run the Standalone Demonstration

The standalone demonstration includes the synthetic dataset,
trained model and configuration.

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r cloud/requirements.txt

python -m streamlit run cloud/streamlit_app.py
```

Open http://localhost:8501

No Gemini credentials are required for this version.

### Option 2 — Full Local Application

Create and activate a Python virtual environment.

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
```

Create the local environment configuration.

```powershell
Copy-Item .env.example .env
```

Configure the required credentials in `.env`.

```env
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
```

Use an available model supported by your Gemini account.

### Runtime Resources

The full application requires a populated SQLite database and
trained machine learning assets.

```text
database/agentops.db
models/delay_model.joblib
models/model_config.json
```

The database and training modules are located in the `database`
and `ml` directories.

The trained demonstration model can be copied into the local
model directory.

```powershell
Copy-Item cloud/assets/delay_model.joblib models/delay_model.joblib
```

Provision the SQLite database using the project's synthetic
data generation and loading workflow before starting the services.

### Run with Docker Compose

```bash
docker compose up --build -d
```

Check the running containers.

```bash
docker compose ps
```

View application logs.

```bash
docker compose logs --tail 50
```

Stop the application.

```bash
docker compose down
```

### Run Without Docker

Start FastAPI.

```bash
python -m uvicorn api.main:app --reload
```

Start Streamlit in a separate terminal.

```bash
python -m streamlit run frontend/dashboard.py
```

## Application URLs

| Service | URL |
|---|---|
| Live Demo | https://ai-agentops-akshay.streamlit.app |
| Local Dashboard | http://localhost:8501 |
| API Documentation | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |

---

## Testing

The project includes 84 automated tests covering core application
workflows.

Testing areas include:

- API integration
- Intent routing
- Tool execution
- Multi-step workflows
- Conversation memory
- Session isolation
- Human approval workflows
- Error handling

Run the complete test suite.

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

## Continuous Integration

GitHub Actions validates changes pushed to the main branch and
pull requests targeting main.

```mermaid
flowchart LR

    A[Git Push] --> B[Install Dependencies]

    B --> C[Syntax Validation]

    C --> D[Automated Tests]

    D --> E{Tests Passed?}

    E -->|Yes| F[Docker Build]

    E -->|No| G[Fail Workflow]

    F --> H[Dependency Validation]

    H --> I[CI Successful]

    style G fill:#dc2626,color:#fff
    style I fill:#059669,color:#fff
```

[View CI Workflow](https://github.com/AKsHAY-528/AgentOps/actions)

---

## Responsible AI and Security

- Synthetic demonstration data
- Environment-based credential management
- Controlled tool execution
- Human approval for sensitive email workflows
- Separation of historical observations and predictions
- Session-based conversation isolation
- Disabled external email delivery in the public demonstration
- Bounded Gemini request retries

## Limitations

- The model was trained on synthetic data.
- Performance on real operational data remains unvalidated.
- Higher prediction recall increases false alerts.
- Gemini functionality depends on API availability and quotas.
- The public assistant supports predefined analytical query patterns.
- SQLite is intended for the current demonstration workload.

## Future Improvements

- PostgreSQL integration
- Model drift detection
- Automated model retraining
- SHAP-based prediction explanations
- Role-based access control
- Persistent conversation storage
- Centralized monitoring and observability
- Automated deployment pipelines
- Cloud deployment of the full agentic backend

---

## Author

**Akshay Sharma**

Machine Learning | Generative AI | Agentic AI | Python Development

[GitHub](https://github.com/AKsHAY-528) ·
[Live Application](https://ai-agentops-akshay.streamlit.app)

---

<div align="center">

Built with Python, Machine Learning and Agentic AI.

</div>

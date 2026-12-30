# AgentOps | Delivery risk and operations analytics

[![Launch the live demo](https://img.shields.io/badge/Launch_live_demo-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://ai-agentops-akshay.streamlit.app/)
[![AgentOps CI](https://github.com/AKsHAY-528/AgentOps/actions/workflows/ci.yml/badge.svg)](https://github.com/AKsHAY-528/AgentOps/actions/workflows/ci.yml)

**Which deliveries should an operations team review first?** AgentOps estimates the risk of delay for pending orders, helps teams investigate past delivery patterns, and turns findings into a PDF report or an email draft for human review.

I built this project with **10,000 synthetic e-commerce orders**. On a held-out test set, lowering the alert threshold caught **177 additional delays** and generated **376 additional false alerts**. That trade-off is central to the design. The dashboard lets a team narrow the review queue by risk and city.

[Try the demo](#try-the-demo) · [Model results](#model-results) · [Architecture](#architecture) · [Run locally](#run-locally) · [Screenshots](#screenshots) · [Testing](#testing)

[![AgentOps home page with an animated delivery route and links to the dashboard and predictions](docs/screenshots/homepage.png)](https://ai-agentops-akshay.streamlit.app/)

## Try the demo

[Open AgentOps in your browser](https://ai-agentops-akshay.streamlit.app/). No sign-in or API key is needed.

1. **Start with a decision.** Open **Overview** and select **High risk**. The demo filters 1,000 pending orders down to 32 that merit an early review.
2. **Inspect one shipment.** In **ML Predictions**, choose **Individual Prediction** and select `ORD09597`. Look at its distance, weather, risk score and recommended action.
3. **Investigate a pattern.** Open **Business Analytics** and compare delivery partners. Courier_D recorded 790 delays across 2,212 deliveries, a rate of 35.71%.
4. **Ask a follow-up question.** In **AI Assistant**, try “Find the worst city and show its top 5 risky orders.” The demo identifies the city with the highest historical delay rate and ranks its pending orders.
5. **Share the findings.** Generate a PDF in **Reports**, then approve or reject a draft in **Email Automation**. The public demo never sends email.

The **Dataset** page explains the data source. The **Model Performance** view shows the test metrics and confusion matrix. On Home, the animated route illustrates the risk check between dispatch and delivery and respects reduced-motion preferences.

## What runs where

The public demo performs real inference with the saved classifier. The full application adds a separate API, conversational workflows and an approval process.

| Capability | Public Streamlit demo | Full local application |
|---|---|---|
| Data | Synthetic CSV bundled with the demo | SQLite accessed through SQLAlchemy |
| Predictions | Scikit-learn pipeline inside Streamlit | Prediction tools served through FastAPI |
| Assistant | Rule-based questions and answers | Gemini tool calling, LangGraph routing and session memory |
| Reporting | Three-page downloadable PDF | Five-page report with six generated charts |
| Email | Draft preview and simulated approval | API dry run and a separate human-approved CLI delivery flow |
| Runtime | Streamlit Community Cloud | FastAPI and Streamlit services managed by Docker Compose |

The full project includes **13 tools**, **24 API endpoints** and **84 automated tests** in the recorded local run. The API assistant uses a restricted set of read-only analytics and prediction tools.

## Model results

### How the model was selected

Of the 10,000 orders, 9,000 have delivery outcomes and 1,000 are pending. Only completed orders were used for model development.

| Split | Orders | Purpose |
|---|---:|---|
| Training | 6,300 | Fit preprocessing and classifiers, tune with cross-validation |
| Validation | 1,350 | Compare candidates and select the alert threshold |
| Test | 1,350 | Evaluate the selected model and compare thresholds |
| Pending | 1,000 | Score orders with unknown outcomes |

I compared a dummy baseline, Logistic Regression, Decision Tree, Random Forest and Gradient Boosting. The two tuned finalists were close. Gradient Boosting led on cross-validation average precision (0.4818 vs. 0.4814), while Logistic Regression led on validation average precision (0.4734 vs. 0.4718). I selected **Logistic Regression** for its competitive results and interpretable coefficients.

The pipeline takes nine inputs: order value, distance, warehouse load, city, product category, payment method, delivery partner, weather and traffic. The saved pipeline applies the fitted preprocessing steps when scoring new orders.

### What changing the threshold did

The selected **0.24** cutoff met the validation recall target of 70%. Both columns below use the same 1,350 held-out orders, including 375 actual delays.

| Test metric | Default 0.50 | Selected 0.24 |
|---|---:|---:|
| Delays detected | 94 | **271** |
| Delays missed | 281 | **104** |
| False alerts | 50 | 426 |
| Correct on-time predictions | 925 | 549 |
| Total alerts | 144 | 697 |
| Recall | 25.07% | **72.27%** |
| Precision | 65.28% | 38.88% |
| Accuracy | 75.48% | 60.74% |
| F1 score | 0.3622 | 0.5056 |
| F2 score | 0.2859 | 0.6168 |

**Operational implication.** At the selected cutoff, about 39 of every 100 alerts corresponded to actual delays in this test. A team with limited capacity could review the highest scores first. Choosing a real operating threshold would require the cost of a missed delay, the cost of a review and the team's daily capacity.

ROC AUC was **0.7133** and average precision was **0.5162** at both cutoffs because the underlying risk scores stayed the same.

![Held-out model metrics and confusion matrix](docs/screenshots/model_performance.png)

### How to read the pending queue

| Risk band | Estimated delay risk | Orders | Suggested action |
|---|---:|---:|---|
| High | 60% or above | 32 | Review first |
| Medium | 24% to below 60% | 481 | Monitor progress |
| Low | Below 24% | 487 | Continue standard fulfillment |

The model flagged **513 of 1,000 pending orders**. This is the share crossing the review threshold. The average predicted risk was **27.56%**. Actual outcomes for these orders are unknown. For comparison, **2,497 of 9,000 completed orders** arrived late (27.74%).

## Architecture

### Full application

```mermaid
flowchart TB
    UI["Streamlit dashboard"] --> API["FastAPI routes"]
    API --> S["Session manager"]
    S --> G["LangGraph workflow"]
    G <--> M["Conversation memory"]
    G --> R{"Intent router"}
    R --> A["Gemini tool agent"]
    R --> W["Multi-step analysis"]
    A --> T["Read-only analytics and prediction tools"]
    W --> T
    API --> T
    T --> DB[("SQLite")]
    T --> ML["Saved ML pipeline"]
    API --> P["PDF reporting"]
    P --> T
    API --> E["Email draft"]
    E --> H{"Human decision"}
    H -->|Approve| D["API dry run"]
    H -->|Reject| C["Cancel"]
```

For a question about the worst-performing city, the workflow retrieves city-level delivery statistics, selects the city with the highest delay rate, then passes that city to the prediction tool. The response distinguishes observed delays from predicted risks.

### Public demo

```mermaid
flowchart LR
    CSV["Synthetic orders"] --> UI["Streamlit app"]
    Model["Saved classifier and configuration"] --> UI
    UI --> Charts["Analytics and risk filters"]
    UI --> QA["Rule-based assistant"]
    UI --> PDF["PDF and email preview"]
```

### Where to start reading the code

| Area | Entry point |
|---|---|
| Public demo and navigation | [cloud/streamlit_app.py](cloud/streamlit_app.py) |
| Demo asset export and verification | [cloud/prepare_cloud.py](cloud/prepare_cloud.py) |
| Model development | [Preprocessing](ml/preprocess.py) · [Training](ml/train.py) · [Tuning](ml/tune.py) · [Threshold selection](ml/threshold.py) |
| Evaluation and inference | [Evaluation](ml/evaluate.py) · [Prediction](ml/predict.py) |
| SQL and data loading | [Database modules](database/) |
| Agent orchestration | [Graph](agents/graph.py) · [Router](agents/router.py) · [Multi-step workflow](agents/multi_step.py) |
| Tool definitions | [Tool schemas](tools/tools_schema.py) · [Implementations](tools/) |
| API and sessions | [FastAPI entry point](api/main.py) · [Routes](api/routes/) · [Session manager](api/session_manager.py) |
| Full dashboard | [Frontend](frontend/dashboard.py) · [API client](frontend/api_client.py) |
| Quality checks | [Tests](tests/) · [GitHub Actions](.github/workflows/ci.yml) |

## Run locally

The commands below use Windows PowerShell and Python 3.12. Start from a fresh clone.

```powershell
git clone https://github.com/AKsHAY-528/AgentOps.git
Set-Location AgentOps
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

### Option A — Standalone demo

This is the shortest path to reproducing the public app. The CSV, model and configuration are included in [cloud/assets](cloud/assets/).

```powershell
python -m pip install -r cloud/requirements.txt
python -m streamlit run cloud/streamlit_app.py --server.port 8502
```

Open [localhost:8502](http://localhost:8502). No Docker, database setup or external API credentials are required. Load Joblib models only from sources you trust.

### Option B — Full application with Docker Compose

Install Docker Desktop and start its engine. Use the root requirements for local tooling. If you already ran Option A, a separate virtual environment keeps the two dependency sets isolated.

```powershell
python -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

Configure the Gemini API key and an available model in your local `.env` for conversational features. Keep credentials out of Git. Live email requires separate SMTP configuration and explicit approval.

**Prepare the runtime files before starting Compose.** The full SQLite database is excluded from Git. The demo CSV is a selected-column export. Use the [synthetic data generator](database/seed_data.py) and [database loader](database/load_data.py) for the full dataset. For a fresh setup, run the following from the repository root.

```powershell
python -m database.seed_data
python -m database.load_data
if (!(Test-Path models/delay_model.joblib)) {
    Copy-Item cloud/assets/delay_model.joblib models/delay_model.joblib
}
python -m database.queries
```

Check that the queries return historical orders. The recorded dataset had 9,000 delivered orders. Verify all three runtime files before continuing.

```powershell
foreach ($file in @("database/agentops.db", "models/delay_model.joblib", "models/model_config.json")) {
    if (!(Test-Path $file -PathType Leaf)) { throw "Missing file $file" }
}
docker compose config --quiet
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://localhost:8000/health
```

| Service | Address |
|---|---|
| Dashboard | [localhost:8501](http://localhost:8501) |
| Interactive Swagger UI | [localhost:8000/docs](http://localhost:8000/docs) |
| Health check | [localhost:8000/health](http://localhost:8000/health) |

The frontend reaches FastAPI at `http://backend:8000` inside the Compose network. The backend reads mounted data and model files and writes generated reports to `reports/`.

To inspect logs or stop the services, run the relevant command.

```powershell
docker compose logs --tail 50
docker compose down
```

### Try the API

Start with a read-only request.

```powershell
Invoke-RestMethod http://localhost:8000/analytics/partners
```

For chat, open Swagger UI, execute `POST /chat/session`, and enter the returned session token through **Authorize**. Use the request schema shown for `POST /chat/ask`. Keep the session token out of screenshots.

| Endpoint | Purpose |
|---|---|
| `GET /analytics/overall` | Historical delivery totals |
| `GET /analytics/partners` | Compare couriers |
| `GET /predictions/summary` | Review pending risk bands |
| `GET /predictions/top?limit=5` | Retrieve the five highest risk scores |
| `POST /chat/session` | Start a conversation |
| `POST /chat/ask` | Ask a question within a session |

## Screenshots

Expand a section to see the full interface. The app images show the standalone demo. Swagger and CI show the development tools.

<details>
<summary><strong>Operations overview and business analytics</strong></summary>

![Overview with clickable risk cards, courier comparison and pending risk distribution](docs/screenshots/overview.png)

![Business analytics showing historical delay rates and a detailed breakdown](docs/screenshots/analytics.png)

</details>

<details>
<summary><strong>Pending orders and individual risk assessment</strong></summary>

![Pending orders with city and risk filters](docs/screenshots/predictions.png)

![Individual order details, predicted risk and recommended action](docs/screenshots/order_prediction.png)

</details>

<details>
<summary><strong>Business questions, PDF reporting and email approval</strong></summary>

![Demo assistant comparing courier delay rates](docs/screenshots/assistant.png)

![Report generation screen with a downloadable PDF](docs/screenshots/report.png)

![Approved email draft in simulation mode](docs/screenshots/email.png)

</details>

<details>
<summary><strong>FastAPI documentation and continuous integration</strong></summary>

![Swagger UI for the local FastAPI service](docs/screenshots/swagger.png)

![GitHub Actions results for Python tests and Docker build validation](docs/screenshots/ci.png)

</details>

## Testing

With the full project dependencies installed, run the test suite from the repository root.

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

The suite covers API integration, intent routing, multi-step workflows, session isolation, conversation memory and approval handling. [GitHub Actions](https://github.com/AKsHAY-528/AgentOps/actions) runs dependency checks, syntax checks and tests before validating the Docker build and imports. Streamlit Community Cloud deploys the public app separately from `main`.

### Refresh the screenshots

Start the demo on port 8502 and the local API on port 8000. In another terminal, run the [Playwright capture script](scripts/capture_screenshots.py).

```powershell
python -m pip install playwright
python -m playwright install chromium
python scripts/capture_screenshots.py
```

The script captures ten images. Save the latest successful Actions run separately as `docs/screenshots/ci.png`. Review all screenshots for cropping, loading states and private information before committing.

## Limitations and next steps

- **Synthetic data.** The measured results describe this simulation. Real-world performance and financial impact have not been established.
- **Alert volume.** The lower threshold increases manual review. A useful next experiment is to measure recall when the team can review only the top 50 or 100 orders each day.
- **Validation.** Before real use, evaluate on later delivery periods, check that every feature is known when scoring, and measure probability calibration across cities and couriers.
- **Deployment.** The public demo deliberately limits external actions. A shared production backend would need access controls, monitoring and durable session storage.

## Author

**Akshay Sharma** · [GitHub](https://github.com/AKsHAY-528) · [Live demo](https://ai-agentops-akshay.streamlit.app/)

# ============================================================
# 1. BASE IMAGE
# ============================================================

FROM python:3.12-slim


# ============================================================
# 2. ENVIRONMENT CONFIGURATION
# ============================================================

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app \
    MPLBACKEND=Agg \
    MPLCONFIGDIR=/tmp/matplotlib \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false


# ============================================================
# 3. WORKING DIRECTORY
# ============================================================

WORKDIR /app


# ============================================================
# 4. SYSTEM DEPENDENCIES
# ============================================================

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    libgomp1 \
    fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*


# ============================================================
# 5. PYTHON DEPENDENCIES
# ============================================================

COPY requirements.txt .

RUN python -m pip install --upgrade pip && \
    python -m pip install -r requirements.txt


# ============================================================
# 6. APPLICATION FILES
# ============================================================

COPY . .


# ============================================================
# 7. CREATE APPLICATION USER
# ============================================================

RUN useradd --create-home --uid 10001 agentops && \
    mkdir -p /app/reports/charts \
             /app/reports/pdf \
             /app/models \
             /app/data \
             /app/database && \
    chown -R agentops:agentops /app

USER agentops


# ============================================================
# 8. EXPOSE PORTS
# ============================================================

EXPOSE 8000 8501


# ============================================================
# 9. DEFAULT APPLICATION COMMAND
# ============================================================

CMD ["python", "-m", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]

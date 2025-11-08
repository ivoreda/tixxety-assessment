FROM python:3.12-slim


ENV PYTHONDONTWRITEBYTECODE=1 \
PYTHONUNBUFFERED=1


WORKDIR /code
COPY pyproject.toml /code/
RUN pip install --upgrade pip && pip install -r <(python - <<'PY'
import tomllib
print('\n'.join(tomllib.load(open('pyproject.toml','rb'))['project']['dependencies']))
PY
) || true
# fallback because heredoc + tomllib inline can be flaky on some hosts
COPY . /code
RUN pip install --no-cache-dir -e .


CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
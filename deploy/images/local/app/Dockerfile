# Twin API and the jobs, built from the repository root.
# Python 3.14: OR-Tools has no Linux wheels for 3.15 yet.
FROM python:3.14-slim

# LightGBM needs OpenMP at run time.
RUN apt-get update \
    && apt-get install --yes --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# A user of its own; ~/.aws is mounted into its home
# when the assistant runs on Bedrock.
RUN useradd --create-home --uid 1000 twin
WORKDIR /srv/twin

COPY requirements.txt .
RUN pip install --no-cache-dir --requirement requirements.txt

COPY app app
COPY db db

USER twin
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

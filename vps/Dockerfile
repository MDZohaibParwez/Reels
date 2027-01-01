# VPS reel poster. Chromium + its system libraries come from Microsoft's Playwright image,
# so nothing depends on what Ubuntu 26.04 ships.
FROM mcr.microsoft.com/playwright/python:v1.66.1-noble
RUN apt-get update && apt-get install -y --no-install-recommends git openssh-client tzdata \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir requests==2.32.3 tzdata
ENV TZ=Asia/Kolkata PYTHONUNBUFFERED=1 REELPOSTER_REPO=/repo REELPOSTER_STATE=/state \
    REELPOSTER_SECRETS=/secrets/secrets.env \
    GIT_SSH_COMMAND="ssh -i /keys/id_ed25519 -o UserKnownHostsFile=/keys/known_hosts -o IdentitiesOnly=yes"
WORKDIR /app
COPY reelposter /app/reelposter
RUN git config --global --add safe.directory /repo
ENTRYPOINT ["python", "-m", "reelposter"]

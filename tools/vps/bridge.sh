#!/usr/bin/env bash
# One command for the owner, once, as root on the server:
#   curl -fsSL https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/tools/vps/bridge.sh | bash
# 1) clip bridge: every 2 minutes the server fetches the podcast seconds listed in vps_jobs.json
# 2) QuantumEdgeX update (paper trading only) with the ETH team
# Opens no new port, asks for no password, deletes nothing.
R=https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/tools/vps
echo "== 1/2 clip bridge"
if [ -d /opt/clipper/venv ] && id zbot >/dev/null 2>&1; then
  install -d -o zbot -g zbot -m 755 /opt/clipper/out
  curl -fsSL $R/finder.py -o /opt/clipper/finder.py && curl -fsSL $R/fetch.py -o /opt/clipper/fetch.py && chown zbot:zbot /opt/clipper/finder.py /opt/clipper/fetch.py
  cat > /etc/cron.d/clipbridge <<'C'
*/2 * * * * zbot PATH=/home/zbot/.deno/bin:/usr/local/bin:/usr/bin:/bin flock -n /tmp/clipbridge.lock /opt/clipper/venv/bin/python /opt/clipper/fetch.py >> /opt/clipper/logs/fetch.log 2>&1
C
  su - zbot -c '/opt/clipper/venv/bin/pip install -qU "yt-dlp[default]"' && echo "clip bridge OK" || echo "clip bridge: yt-dlp update failed"
else echo "clip bridge FAILED: /opt/clipper not found"; fi
echo "== 2/2 QuantumEdgeX (paper only)"
if cd /opt/quantumedgex 2>/dev/null; then
  if git pull --ff-only && python3 qex/graduate.py config.json && docker compose up -d --build; then docker compose restart caddy; echo "QuantumEdgeX OK"; else echo "QuantumEdgeX FAILED (old version keeps running)"; fi
else echo "QuantumEdgeX FAILED: /opt/quantumedgex not found"; fi
echo "== DONE. Take a screenshot of the last 15 lines."

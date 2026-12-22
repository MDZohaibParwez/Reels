#!/usr/bin/env bash
# QuantumEdgeX / clipper VPS setup (Ubuntu). Run once as root:  bash setup.sh
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
echo "== 1/6 updates + security"
apt-get update -y && apt-get upgrade -y
apt-get install -y ufw fail2ban unattended-upgrades python3-venv python3-pip ffmpeg git curl unzip rclone jq
ufw allow OpenSSH && ufw --force enable
systemctl enable --now fail2ban
dpkg-reconfigure -f noninteractive unattended-upgrades || true
echo "== 2/6 worker user"
id zbot >/dev/null 2>&1 || useradd -m -s /bin/bash zbot
echo "== 3/6 deno (yt-dlp needs a JS runtime for YouTube)"
su - zbot -c 'curl -fsSL https://deno.land/install.sh | sh -s -- -y' || true
echo "== 4/6 clipper"
install -d -o zbot -g zbot /opt/clipper /opt/clipper/raw /opt/clipper/logs
su - zbot -c 'python3 -m venv /opt/clipper/venv && /opt/clipper/venv/bin/pip install -U "yt-dlp[default]"'
curl -fsSL https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/tools/vps/finder.py -o /opt/clipper/finder.py
chown zbot:zbot /opt/clipper/finder.py
echo "== 5/6 daily cron 01:30 IST (20:00 UTC) + yt-dlp self-update"
cat > /etc/cron.d/clipper <<'C'
0 20 * * * zbot /opt/clipper/venv/bin/pip install -qU "yt-dlp[default]" && PATH=/home/zbot/.deno/bin:$PATH /opt/clipper/venv/bin/python /opt/clipper/finder.py >> /opt/clipper/logs/finder.log 2>&1
C
echo "== 6/6 done"
echo "NEXT (you): 1) su - zbot -c 'rclone config'  -> new remote named gdrive, type drive, login in browser yourself"
echo "           2) agar YouTube 'not a bot' bole: cookies.txt khud export karke /opt/clipper/cookies.txt me daalna"
echo "TEST: su - zbot -c 'PATH=/home/zbot/.deno/bin:\$PATH /opt/clipper/venv/bin/python /opt/clipper/finder.py --dry'"

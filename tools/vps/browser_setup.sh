#!/usr/bin/env bash
# Always-on YouTube browser on the VPS (owner 22 Dec 2026). Fallback ONLY: used when YouTube blocks plain yt-dlp.
# Chrome runs 24x7 on a virtual screen (:1) as user zbot with ONE YouTube tab that never closes (systemd restarts it).
# The owner logs in ONCE with a NEW Google account (never his main one) through noVNC in his own browser.
# yt-dlp then reads that session's cookies (finder.py fallback 3: --cookies-from-browser chrome:<profile>).
# Run as root:  bash browser_setup.sh
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
echo "== 1/4 packages"
apt-get install -y xvfb x11vnc novnc websockify fonts-noto-core wget >/dev/null
if ! command -v google-chrome >/dev/null; then
  wget -q https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb -O /tmp/chrome.deb
  apt-get install -y /tmp/chrome.deb >/dev/null
fi
echo "== 2/4 services (virtual screen + chrome with a YouTube tab, restarts forever)"
cat > /etc/systemd/system/zscreen.service <<'U'
[Unit]
Description=virtual screen :1
[Service]
User=zbot
ExecStart=/usr/bin/Xvfb :1 -screen 0 1366x768x24
Restart=always
[Install]
WantedBy=multi-user.target
U
cat > /etc/systemd/system/zchrome.service <<'U'
[Unit]
Description=always-on YouTube tab
After=zscreen.service
[Service]
User=zbot
Environment=DISPLAY=:1
ExecStart=/usr/bin/google-chrome --user-data-dir=/home/zbot/.config/google-chrome --password-store=basic --no-first-run --no-default-browser-check --disable-dev-shm-usage https://www.youtube.com
Restart=always
RestartSec=5
[Install]
WantedBy=multi-user.target
U
systemctl daemon-reload
systemctl enable --now zscreen.service zchrome.service
echo "== 3/4 remote view (noVNC) - OFF by default, only opened for the one-time login"
cat > /usr/local/bin/zview <<'U'
#!/usr/bin/env bash
# zview on  -> asks YOU for a view password (you type it), opens http://SERVER_IP:6080/vnc.html for 30 minutes
# zview off -> closes it now
if [ "${1:-}" = "on" ]; then
  [ -f /home/zbot/.vncpass ] || su - zbot -c 'x11vnc -storepasswd /home/zbot/.vncpass'
  su - zbot -c 'nohup x11vnc -display :1 -rfbauth /home/zbot/.vncpass -localhost -forever -shared -rfbport 5901 >/tmp/x11vnc.log 2>&1 &'
  nohup websockify --web=/usr/share/novnc 6080 localhost:5901 >/tmp/novnc.log 2>&1 &
  ufw allow 6080/tcp >/dev/null
  ( sleep 1800; /usr/local/bin/zview off ) >/dev/null 2>&1 &
  echo "OPEN: http://$(hostname -I | awk '{print $1}'):6080/vnc.html  (auto-closes in 30 min)"
else
  pkill -f "websockify --web=/usr/share/novnc" || true; pkill -x x11vnc || true
  ufw delete allow 6080/tcp >/dev/null 2>&1 || true; echo "remote view closed"
fi
U
chmod +x /usr/local/bin/zview
echo "== 4/4 done"
systemctl is-active zscreen zchrome
echo "NEXT (owner, once): zview on  -> type a view password -> open the link -> sign in to YouTube with the NEW Google account -> zview off"

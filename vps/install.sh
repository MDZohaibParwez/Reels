#!/usr/bin/env bash
# One-time install of the reel poster on the VPS (run as root). Safe to run again: it keeps keys and secrets.
#   curl -fsSL https://raw.githubusercontent.com/MDZohaibParwez/Reels/main/vps/install.sh -o /root/reelposter-install.sh && bash /root/reelposter-install.sh
set -euo pipefail
BRANCH="${1:-main}"
BASE=/opt/reelposter
REPO_SSH="git@github.com:MDZohaibParwez/Reels.git"

say() { printf '\n\033[1;32m==> %s\033[0m\n' "$*"; }
[ "$(id -u)" = 0 ] || { echo "root se chalao (sudo -i)"; exit 1; }
command -v docker >/dev/null || { echo "Docker nahi mila. Pehle: apt-get install -y docker.io docker-compose-v2"; exit 1; }
docker compose version >/dev/null 2>&1 || { echo "docker compose nahi mila. apt-get install -y docker-compose-v2"; exit 1; }
command -v git >/dev/null || apt-get install -y git
command -v flock >/dev/null || apt-get install -y util-linux

mkdir -p "$BASE"/{state,secrets,keys}
chmod 700 "$BASE/secrets" "$BASE/keys"

say "1/6 GitHub key (sirf Reels repo ke liye, write access)"
if [ ! -f "$BASE/keys/id_ed25519" ]; then
  ssh-keygen -t ed25519 -N "" -C "reelposter-vps" -f "$BASE/keys/id_ed25519" >/dev/null
fi
ssh-keyscan -t ed25519,rsa github.com 2>/dev/null > "$BASE/keys/known_hosts"
export GIT_SSH_COMMAND="ssh -i $BASE/keys/id_ed25519 -o UserKnownHostsFile=$BASE/keys/known_hosts -o IdentitiesOnly=yes"
if ! git ls-remote "$REPO_SSH" HEAD >/dev/null 2>&1; then
  echo
  echo "Ye key GitHub pe add karo:"
  echo "  https://github.com/MDZohaibParwez/Reels/settings/keys/new"
  echo "  Title: VPS reel poster    |    'Allow write access' TICK karo"
  echo
  cat "$BASE/keys/id_ed25519.pub"
  echo
  read -rp "Add karke Enter dabao... " _
  git ls-remote "$REPO_SSH" HEAD >/dev/null || { echo "Key abhi bhi kaam nahi kar rahi. Dobara script chalao."; exit 1; }
fi

say "2/6 Repo (sirf queue files + vps folder, videos nahi)"
if [ ! -d "$BASE/repo/.git" ]; then
  git clone --quiet --filter=blob:none --no-checkout --sparse --branch "$BRANCH" "$REPO_SSH" "$BASE/repo"
  git -C "$BASE/repo" sparse-checkout set --no-cone /queue.json /queue_gaming.json /campaign_status.json /vps/
  git -C "$BASE/repo" checkout --quiet "$BRANCH"
else
  git -C "$BASE/repo" fetch --quiet origin "$BRANCH" && git -C "$BASE/repo" reset --quiet --hard "origin/$BRANCH"
fi

say "3/6 Command 'reelposter'"
cat > /usr/local/bin/reelposter <<'WRAP'
#!/usr/bin/env bash
# reelposter <command> - see: reelposter help
set -e
BASE=/opt/reelposter
COMPOSE="docker compose -f $BASE/repo/vps/compose.yml"
if [ "${1:-}" = "update" ]; then
  export GIT_SSH_COMMAND="ssh -i $BASE/keys/id_ed25519 -o UserKnownHostsFile=$BASE/keys/known_hosts -o IdentitiesOnly=yes"
  git -C "$BASE/repo" fetch --quiet origin main && git -C "$BASE/repo" reset --quiet --hard origin/main
  exec $COMPOSE build --quiet poster
fi
if [ "${1:-}" = "logs" ]; then exec tail -n "${2:-60}" "$BASE/state/reelposter.log"; fi
TTY=-T; [ -t 0 ] && TTY=""
if [ "${1:-}" = "ytwatch" ]; then
  flock -n "$BASE/state/repo.lock" $COMPOSE run --rm $TTY poster "$@" || true
  exit 0
fi
exec flock -w 2400 "$BASE/state/repo.lock" $COMPOSE run --rm $TTY poster "$@"
WRAP
chmod 755 /usr/local/bin/reelposter

say "4/6 Docker image build (pehli baar 3-6 minute)"
docker compose -f "$BASE/repo/vps/compose.yml" build --quiet poster

say "5/6 Setup: Gmail app password, Meta token, YouTube channel"
if [ ! -s "$BASE/secrets/secrets.env" ] || [ "${RESETUP:-}" = 1 ]; then
  reelposter setup
else
  echo "Secrets pehle se hain. Dobara bharne ke liye: reelposter setup"
fi

say "6/6 Timers (Facebook 20:52 22:52 00:52 02:52 05:52 07:52, Instagram 22:50 07:50, 07:15 health; gaming sirf GAMING=1 se)"
cp "$BASE/repo/vps/systemd/"reelposter* /etc/systemd/system/
systemctl daemon-reload
systemctl disable --now reelposter-mictalk.timer >/dev/null 2>&1 || true
systemctl enable --now reelposter-mictalk-fb.timer reelposter-mictalk-ig.timer reelposter-health.timer >/dev/null
if [ "${GAMING:-}" = 1 ]; then
  systemctl enable --now reelposter-gaming.timer reelposter-ytwatch.timer >/dev/null
else
  systemctl disable --now reelposter-gaming.timer reelposter-ytwatch.timer >/dev/null 2>&1 || true
fi

reelposter test || true
echo
echo "Ho gaya. Abhi DRY RUN hai: kuch bhi post nahi hoga."
echo "Claude wala 'reel posting slots' routine band hone ke baad posting chalu karo:   reelposter live on"
echo "Content Rewards login ek baar check karo:                            reelposter cr-login"
echo "Log dekhne ke liye: reelposter logs   |   band karne ke liye: reelposter live off"

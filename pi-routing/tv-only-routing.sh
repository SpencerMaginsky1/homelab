#!/bin/bash
# TV-only exit node: switch, test, keep or undo. Run with sudo. See README.md in this folder.
#   try    add the rules now (not yet surviving a reboot), stop using the Pi for DNS, auto-undo in 10 minutes
#   keep   cancel the auto-undo and install the new dispatcher so the rules survive reboots
#   undo   back to the old design: everything through the Pi
#   test   show where traffic goes (no changes)
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
NEW_DISPATCHER="$HERE/50-policy-routing"
DISPATCHER=/etc/NetworkManager/dispatcher.d/50-policy-routing
BACKUP=/etc/NetworkManager/dispatcher.d.bak-tv-only-50-policy-routing   # outside dispatcher.d so NM never runs it
UNDO_UNIT=tv-only-autoundo
UNDO_MIN=10
. /etc/homelab-healthcheck.conf 2>/dev/null
PI_IP=${EXPECTED_EXIT_IP:-198.51.100.20}
HOME_IP=${HOME_WAN_IP:-203.0.113.10}

[[ $EUID -eq 0 ]] || { echo "Run with sudo: sudo bash $0 ${1:-}"; exit 1; }

del_rules() {
    for p in 5259 5260 5261 5262 5263; do while ip rule del priority $p 2>/dev/null; do :; done; done
    for p in 5260 5262 5263; do while ip -6 rule del priority $p 2>/dev/null; do :; done; done
}

check() {  # check "label" expected actual
    if [[ "$3" == "$2" ]]; then printf '  OK    %-44s %s\n' "$1" "$3"
    else printf '  FAIL  %-44s got %s, expected %s\n' "$1" "${3:-nothing}" "$2"; FAILS=$((FAILS+1)); fi
}

reconnect() {  # long-lived connections keep the old route's source address; restart the ones that don't recover
    echo "Restarting the Cloudflare tunnel (friend-hosted sites) and the ship tracker so they reconnect on the new route..."
    systemctl --user -M spencer@ restart cloudflared-hunt 2>/dev/null || echo "  couldn't restart cloudflared-hunt: run 'systemctl --user restart cloudflared-hunt' as spencer"
    docker restart ships >/dev/null 2>&1 || echo "  couldn't restart ships"
}

run_test() {
    FAILS=0
    echo "Rules:"; ip rule | sed -n '/^52[0-9][0-9]:/p' | sed 's/^/  /'; ip -6 rule | sed -n '/^52[0-9][0-9]:/p' | sed 's/^/  v6 /'
    echo "Where traffic goes:"
    check "server's own traffic (icanhazip.com)" "$HOME_IP" "$(curl -4 -s -m 10 https://icanhazip.com | tr -d '[:space:]')"
    check "Pi path check (ifconfig.me, pinned to Pi)" "$PI_IP" "$(curl -4 -s -m 10 https://ifconfig.me/ip)"
    local c; c=$(docker ps --format '{{.Names}}' | while read -r n; do docker exec "$n" sh -c 'command -v wget >/dev/null' 2>/dev/null && { echo "$n"; break; }; done)
    if [[ -n $c ]]; then check "container traffic ($c)" "$HOME_IP" "$(docker exec "$c" wget -qO- -T 10 https://icanhazip.com 2>/dev/null | tr -d '[:space:]')"
    else echo "  SKIP  no running container has wget"; fi
    check "name lookup (DNS)" "yes" "$(getent ahostsv4 github.com >/dev/null && echo yes)"
    check "tailnet: Pi answers over Tailscale" "yes" "$(ping -c 2 -W 3 "${PI_TS_IP:-100.64.0.20}" >/dev/null && echo yes)"
    check "LAN: router answers" "yes" "$(ping -c 2 -W 2 "${LAN_GW:-192.168.1.1}" >/dev/null && echo yes)"
    check "IPv6 fails fast, not through the Pi" "fast" "$(t0=$(date +%s); curl -6 -s -m 8 -o /dev/null https://www.google.com; (( $(date +%s) - t0 < 2 )) && echo fast || echo slow)"
    echo "Not testable from here: the TV. Play something on it and check it still shows the Pi's location."
    (( FAILS == 0 )) && echo "All checks passed." || echo "$FAILS check(s) failed."
}

case "${1:-}" in
  try)
    bash "$NEW_DISPATCHER" enp2s0 up || { echo "dispatcher failed"; exit 1; }
    tailscale set --accept-dns=false
    systemctl stop "$UNDO_UNIT.timer" 2>/dev/null; systemctl reset-failed "$UNDO_UNIT.service" 2>/dev/null
    reconnect
    systemd-run --quiet --unit="$UNDO_UNIT" --on-active="${UNDO_MIN}min" /bin/bash "$HERE/tv-only-routing.sh" undo
    echo "TV-only routing is ON. It undoes itself in $UNDO_MIN minutes unless you run: sudo bash $0 keep"
    sleep 3; run_test ;;
  keep)
    systemctl stop "$UNDO_UNIT.timer" 2>/dev/null && echo "Auto-undo cancelled."
    ip rule | grep -q '^5262:' || { echo "Rules aren't on; run 'try' first."; exit 1; }
    [[ -e $BACKUP ]] || cp -p "$DISPATCHER" "$BACKUP"
    install -o root -g root -m 755 "$NEW_DISPATCHER" "$DISPATCHER"
    echo "Kept. Dispatcher installed (old one saved as $BACKUP). Rules come back after reboots." ;;
  undo)
    systemctl stop "$UNDO_UNIT.timer" 2>/dev/null
    del_rules
    tailscale set --accept-dns=true
    [[ -e $BACKUP ]] && mv "$BACKUP" "$DISPATCHER"
    reconnect
    logger -t policy-routing "TV-only routing undone: everything through the Pi again"
    echo "Undone: the server's traffic goes through the Pi again." ;;
  test) run_test ;;
  *) sed -n 2,7p "$0"; exit 1 ;;
esac

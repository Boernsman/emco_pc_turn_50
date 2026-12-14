#!/usr/bin/env bash
# Sets up a LinuxCNC PC for the EMCO PC Turn 50 / Mesa 7I76EU configuration.
#
#   ./setup.sh --iface <network interface for the 7I76EU> [--dry-run] [--skip-net] [--skip-install]
#
# Run it on the LinuxCNC PC (LinuxCNC 2.9.1+ ISO, Debian 12) as a normal user; it asks for sudo where needed.
# Steps:
#   1. checks the LinuxCNC version (7I76EU support needs 2.9.1 or newer)
#   2. installs mesaflash and linuxcnc-uspace-dev (for halcompile)
#   3. gives the Mesa interface 192.168.1.100/24 (no gateway, no DNS, IPv6 off) with interrupt
#      coalescing disabled (rx-usecs 0), via a NetworkManager connection "mesa-7i76eu"
#   4. pings the card at 192.168.1.121 and reads its firmware (mesaflash --readhmid)
#   5. copies this config to ~/linuxcnc/configs/emco_pc_turn50_7i76eu and installs emco_turret.comp
# Nothing is overwritten without asking. --dry-run prints the commands instead of running them.

set -euo pipefail

BOARD_IP="192.168.1.121"
HOST_IP="192.168.1.100/24"
CON_NAME="mesa-7i76eu"
CFG_NAME="emco_pc_turn50_7i76eu"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
DST_DIR="$HOME/linuxcnc/configs/$CFG_NAME"

IFACE=""; DRY=0; SKIP_NET=0; SKIP_INSTALL=0
while [ $# -gt 0 ]; do
    case "$1" in
        --iface) IFACE="${2:-}"; shift 2 ;;
        --dry-run) DRY=1; shift ;;
        --skip-net) SKIP_NET=1; shift ;;
        --skip-install) SKIP_INSTALL=1; shift ;;
        -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

say()  { printf '\n\033[1m== %s\033[0m\n' "$*"; }
warn() { printf '\033[33mWARNING: %s\033[0m\n' "$*" >&2; }
die()  { printf '\033[31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }
run()  { if [ "$DRY" = 1 ]; then printf '  [dry-run] %s\n' "$*"; else "$@"; fi; }
ask()  { [ "$DRY" = 1 ] && return 0; read -r -p "$1 [y/N] " a; [ "$a" = y ] || [ "$a" = Y ]; }

# ---------------------------------------------------------------- 1. LinuxCNC version
say "1/5 LinuxCNC version"
ver="$(dpkg-query -W -f='${Version}' linuxcnc-uspace 2>/dev/null || true)"
[ -n "$ver" ] || die "linuxcnc-uspace is not installed. Install the LinuxCNC 2.9.x ISO from linuxcnc.org first."
echo "linuxcnc-uspace $ver"
base="$(printf '%s' "${ver#*:}" | sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+).*/\1/')"
if ! printf '%s\n%s\n' "2.9.1" "$base" | sort -V -C; then
    die "LinuxCNC $base is too old: the 7I76EU needs 2.9.1 or newer."
fi

# ---------------------------------------------------------------- 2. packages
say "2/5 packages: mesaflash, linuxcnc-uspace-dev"
missing=()
for p in mesaflash linuxcnc-uspace-dev ethtool; do
    dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep -q "install ok installed" || missing+=("$p")
done
if [ ${#missing[@]} -gt 0 ]; then
    echo "missing: ${missing[*]}"
    run sudo apt-get update
    run sudo apt-get install -y "${missing[@]}"
else
    echo "all installed"
fi

# ---------------------------------------------------------------- 3. network
if [ "$SKIP_NET" = 0 ]; then
    say "3/5 network interface for the 7I76EU"
    if [ -z "$IFACE" ]; then
        echo "Available interfaces:"; ip -br link | grep -v '^lo ' || true
        die "give the interface the 7I76EU is plugged into: --iface <name> (use one NOT on your normal network)"
    fi
    ip link show "$IFACE" >/dev/null 2>&1 || die "no interface '$IFACE'"
    command -v nmcli >/dev/null || die "nmcli (NetworkManager) not found; configure $IFACE by hand: $HOST_IP, no gateway, ethtool -C $IFACE rx-usecs 0"
    drv="$(basename "$(readlink -f /sys/class/net/"$IFACE"/device/driver 2>/dev/null)" 2>/dev/null || true)"
    echo "interface $IFACE, driver ${drv:-unknown}"
    case "$drv" in
        igb|igc|e1000e|e1000) ;;
        r8169|r8168) warn "Realtek NIC: usually works, but if hm2_eth reports read errors try an Intel NIC." ;;
        *) warn "untested NIC driver '${drv:-unknown}' – Intel NICs (igb/igc/e1000e) work best with hm2_eth." ;;
    esac
    other="$(nmcli -t -f NAME,DEVICE con show --active | awk -F: -v i="$IFACE" '$2==i{print $1}')"
    if [ -n "$other" ] && [ "$other" != "$CON_NAME" ]; then
        warn "$IFACE is currently used by connection '$other'."
        ask "Take $IFACE over for the 7I76EU (that connection will be deactivated)?" || die "aborted"
        run sudo nmcli con down "$other" || true
        run sudo nmcli con mod "$other" connection.autoconnect no
    fi
    if nmcli -t -f NAME con show | grep -qx "$CON_NAME"; then
        run sudo nmcli con mod "$CON_NAME" connection.interface-name "$IFACE"
    else
        run sudo nmcli con add type ethernet con-name "$CON_NAME" ifname "$IFACE"
    fi
    run sudo nmcli con mod "$CON_NAME" \
        ipv4.method manual ipv4.addresses "$HOST_IP" ipv4.gateway "" ipv4.dns "" ipv4.never-default yes \
        ipv6.method disabled connection.autoconnect yes ethtool.coalesce-rx-usecs 0
    run sudo nmcli con up "$CON_NAME"
    run sudo ethtool -C "$IFACE" rx-usecs 0 || warn "ethtool could not set rx-usecs on $IFACE (some drivers don't support it)"
else
    say "3/5 network: skipped"
fi

# ---------------------------------------------------------------- 4. card
say "4/5 7I76EU at $BOARD_IP"
if [ "$DRY" = 1 ]; then
    echo "  [dry-run] ping -c 3 $BOARD_IP; mesaflash --device 7i76eu --addr $BOARD_IP --readhmid"
elif ping -c 3 -W 1 "$BOARD_IP" >/dev/null 2>&1; then
    echo "card answers"
    hmid="$(mesaflash --device 7i76eu --addr "$BOARD_IP" --readhmid 2>&1 || true)"
    printf '%s\n' "$hmid" | sed -n '1,12p'
    sg="$(printf '%s\n' "$hmid" | grep -ci 'StepGen' || true)"
    enc="$(printf '%s\n' "$hmid" | grep -ci 'QCount\|Encoder' || true)"
    ss="$(printf '%s\n' "$hmid" | grep -ci 'SSerial' || true)"
    echo "firmware lines: StepGen $sg, encoder $enc, SSerial $ss (expect 5 step generators, 1 encoder, 1 sserial)"
else
    warn "no answer from $BOARD_IP: check the cable, the card's power (TB1 field + TB3 logic) and jumpers W13/W14 (both down)."
fi

# ---------------------------------------------------------------- 5. config
if [ "$SKIP_INSTALL" = 0 ]; then
    say "5/5 install config to $DST_DIR"
    if [ -e "$DST_DIR" ] && [ "$(cd "$DST_DIR" && pwd)" != "$SRC_DIR" ]; then
        ask "$DST_DIR exists. Overwrite the files that come from this repository (others are kept)?" || die "aborted"
    fi
    run mkdir -p "$DST_DIR"
    if [ "$(cd "$DST_DIR" 2>/dev/null && pwd)" != "$SRC_DIR" ]; then
        for f in "$SRC_DIR"/*.ini "$SRC_DIR"/*.hal "$SRC_DIR"/*.comp "$SRC_DIR"/panel.xml "$SRC_DIR"/tool.tbl "$SRC_DIR"/README.md; do
            run cp "$f" "$DST_DIR/"
        done
    fi
    run sudo halcompile --install "$SRC_DIR/emco_turret.comp"
    run sudo halcompile --install "$SRC_DIR/emco_turret_sim.comp"
    run mkdir -p "$HOME/linuxcnc/nc_files"
else
    say "5/5 config install: skipped"
fi

say "done"
cat <<EOF
Next:
  1. latency test (10 min, while using the PC):  latency-histogram --nobase --sbinterval 25000
     worst case should stay far below the 1 ms servo period; if not, disable C-states/power saving in the BIOS
  2. try the simulation (no card needed):         linuxcnc $DST_DIR/sim.ini
  3. bench start, machine NOT connected:          linuxcnc $DST_DIR/$CFG_NAME.ini
  4. follow the VERIFY list in $DST_DIR/README.md before connecting anything
EOF

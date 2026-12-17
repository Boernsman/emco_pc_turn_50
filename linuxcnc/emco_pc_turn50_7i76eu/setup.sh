#!/usr/bin/env bash
# Sets up a LinuxCNC PC for the EMCO PC Turn 50 / Mesa 7I76EU configuration.
#
#   ./setup.sh --iface <network interface for the 7I76EU> [--dry-run] [--skip-net] [--skip-install]
#              [--skip-services] [--no-autostart] [--autologin] [--host-ip a.b.c.d/24]
#
# Run it on the LinuxCNC PC (LinuxCNC 2.9.x ISO, Debian 13 Trixie or 12 Bookworm) as a normal user; it asks for sudo where needed.
# Steps:
#   1. checks the LinuxCNC version (7I76EU support needs 2.9.1 or newer)
#   2. installs mesaflash and linuxcnc-uspace-dev (for halcompile)
#   3. gives the Mesa interface an address in the card's /24 (card [HOSTMOT2]IPADDR from the INI,
#      default 10.10.10.10 -> PC 10.10.10.100/24; --host-ip a.b.c.d/24 to choose) with no gateway,
#      no DNS, IPv6 off and interrupt coalescing disabled (rx-usecs 0), via NetworkManager "mesa-7i76eu"
#   4. pings the card and reads its firmware (mesaflash --readhmid)
#   5. copies this config (incl. the QtVCP screen qtvcp/screens/bitcrush_lathe and the job status
#      web server) to ~/linuxcnc/configs/emco_pc_turn50_7i76eu and installs emco_turret.comp
#   6. systemd user services (systemd/): emco-job-status (web page, from boot: lingering on) and
#      emco-linuxcnc (LinuxCNC + screen, started after desktop login; --no-autostart leaves it disabled).
#      Settings: ~/.config/emco-pc-turn50/*.env (created once, never overwritten).
#      --autologin also logs the current user into the desktop automatically (LightDM), so LinuxCNC
#      comes up after power-on without a login, and (after asking) turns off the screen saver, screen
#      lock and blanking (XFCE) and masks the sleep targets, so the control PC never locks or sleeps.
# Nothing is overwritten without asking. --dry-run prints the commands instead of running them.

set -euo pipefail

CON_NAME="mesa-7i76eu"
CFG_NAME="emco_pc_turn50_7i76eu"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
# card address: [HOSTMOT2]IPADDR of the INI (one place to change it)
BOARD_IP="$(sed -n 's/^IPADDR *= *"\{0,1\}\([0-9.]*\)"\{0,1\}.*/\1/p' "$SRC_DIR/$CFG_NAME.ini" | head -n 1)"
HOST_IP=""
DST_DIR="$HOME/linuxcnc/configs/$CFG_NAME"

IFACE=""; DRY=0; SKIP_NET=0; SKIP_INSTALL=0; SKIP_SERVICES=0; AUTOSTART=1; AUTOLOGIN=0
while [ $# -gt 0 ]; do
    case "$1" in
        --iface) IFACE="${2:-}"; shift 2 ;;
        --dry-run) DRY=1; shift ;;
        --skip-net) SKIP_NET=1; shift ;;
        --skip-install) SKIP_INSTALL=1; shift ;;
        --skip-services) SKIP_SERVICES=1; shift ;;
        --no-autostart) AUTOSTART=0; shift ;;
        --autologin) AUTOLOGIN=1; shift ;;
        --host-ip) HOST_IP="${2:-}"; shift 2 ;;
        -h|--help) sed -n '2,22p' "$0"; exit 0 ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

say()  { printf '\n\033[1m== %s\033[0m\n' "$*"; }
warn() { printf '\033[33mWARNING: %s\033[0m\n' "$*" >&2; }
die()  { printf '\033[31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }
run()  { if [ "$DRY" = 1 ]; then printf '  [dry-run] %s\n' "$*"; else "$@"; fi; }
ask()  { [ "$DRY" = 1 ] && return 0; read -r -p "$1 [y/N] " a; [ "$a" = y ] || [ "$a" = Y ]; }

# ---------------------------------------------------------------- addresses
printf '%s' "$BOARD_IP" | grep -Eq '^([0-9]{1,3}\.){3}[0-9]{1,3}$' || die "no valid IPADDR in $SRC_DIR/$CFG_NAME.ini"
if [ -z "$HOST_IP" ]; then
    case "$BOARD_IP" in
        *.100) HOST_IP="${BOARD_IP%.*}.101/24" ;;
        *)     HOST_IP="${BOARD_IP%.*}.100/24" ;;
    esac
fi
printf '%s' "$HOST_IP" | grep -Eq '^([0-9]{1,3}\.){3}[0-9]{1,3}/24$' || die "--host-ip must look like a.b.c.d/24"
[ "${HOST_IP%.*}" = "${BOARD_IP%.*}" ] || die "PC address $HOST_IP is not in the card's subnet ${BOARD_IP%.*}.0/24"
[ "${HOST_IP%/*}" != "$BOARD_IP" ] || die "PC address must differ from the card address $BOARD_IP"
echo "7I76EU at $BOARD_IP, Mesa port of this PC: $HOST_IP"

# ---------------------------------------------------------------- 1. LinuxCNC version
say "1/6 LinuxCNC version"
ver="$(dpkg-query -W -f='${Version}' linuxcnc-uspace 2>/dev/null || true)"
[ -n "$ver" ] || die "linuxcnc-uspace is not installed. Install the LinuxCNC 2.9.x ISO from linuxcnc.org first."
echo "linuxcnc-uspace $ver"
base="$(printf '%s' "${ver#*:}" | sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+).*/\1/')"
if ! printf '%s\n%s\n' "2.9.1" "$base" | sort -V -C; then
    die "LinuxCNC $base is too old: the 7I76EU needs 2.9.1 or newer."
fi

# ---------------------------------------------------------------- 2. packages
say "2/6 packages: mesaflash, linuxcnc-uspace-dev, screen fonts"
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
# fonts of the QtVCP screen (optional: Qt falls back to the default fonts)
if [ "$(dpkg-query -W -f='${Status}\n' fonts-inter fonts-jetbrains-mono 2>/dev/null | grep -c 'install ok installed')" = 2 ]; then
    echo "screen fonts installed"
else
    run sudo apt-get install -y fonts-inter fonts-jetbrains-mono || warn "screen fonts not installed; the screen uses the default fonts"
fi

# ---------------------------------------------------------------- 3. network
if [ "$SKIP_NET" = 0 ]; then
    say "3/6 network interface for the 7I76EU"
    if [ -z "$IFACE" ]; then
        echo "Available interfaces:"; ip -br link | grep -v '^lo ' || true
        die "give the interface the 7I76EU is plugged into: --iface <name> (use one NOT on your normal network)"
    fi
    ip link show "$IFACE" >/dev/null 2>&1 || die "no interface '$IFACE'"
    # the Mesa subnet must not be used by any other port (e.g. the company network)
    clash="$(ip -o -4 addr show | awk -v i="$IFACE" -v n="${BOARD_IP%.*}." '$2!=i && index($4,n)==1{print $2" "$4}')"
    [ -z "$clash" ] || die "subnet ${BOARD_IP%.*}.0/24 is already used by: $clash. Give the card another address (INI IPADDR + mesaflash --set ip=...)"
    command -v nmcli >/dev/null || die "nmcli (NetworkManager) not found; configure $IFACE by hand: $HOST_IP, no gateway, ethtool -C $IFACE rx-usecs 0"
    drv="$(basename "$(readlink -f /sys/class/net/"$IFACE"/device/driver 2>/dev/null)" 2>/dev/null || true)"
    echo "interface $IFACE, driver ${drv:-unknown}"
    case "$drv" in
        igb|igc|e1000e|e1000) ;;
        r8169|r8168) warn "Realtek NIC: usually works, but if hm2_eth reports read errors try an Intel NIC." ;;
        *) warn "untested NIC driver '${drv:-unknown}' – Intel NICs (igb/igc/e1000e) work best with hm2_eth." ;;
    esac
    # The Debian installer writes the install-time port into /etc/network/interfaces (ifupdown);
    # NetworkManager then leaves it "unmanaged" and cannot bring mesa-7i76eu up on it.
    if grep -qsE "^[[:space:]]*(auto|allow-hotplug|iface)[[:space:]]+$IFACE([[:space:]]|$)" /etc/network/interfaces; then
        warn "$IFACE is configured in /etc/network/interfaces, so NetworkManager does not manage it."
        ask "Comment out its lines there (backup: /etc/network/interfaces.emco-bak) and hand $IFACE to NetworkManager?" \
            || die "aborted; remove $IFACE from /etc/network/interfaces by hand"
        run sudo cp -n /etc/network/interfaces /etc/network/interfaces.emco-bak
        run sudo sed -i -E "/^[[:space:]]*(auto|allow-hotplug|iface)[[:space:]]+$IFACE([[:space:]]|$)/s/^/# (setup.sh) /" /etc/network/interfaces
        run sudo ip addr flush dev "$IFACE" || true
        run sudo systemctl restart NetworkManager
        [ "$DRY" = 1 ] || sleep 3
    fi
    run sudo nmcli dev set "$IFACE" managed yes || true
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
    if [ "$DRY" != 1 ] && [ "$(cat /sys/class/net/"$IFACE"/carrier 2>/dev/null)" != 1 ]; then
        warn "$IFACE has no link (7I76EU not connected or not powered). '$CON_NAME' comes up by itself once it is."
    else
        run sudo nmcli con up "$CON_NAME" || warn "could not activate '$CON_NAME' now; it comes up by itself once $IFACE has a link"
        run sudo ethtool -C "$IFACE" rx-usecs 0 || warn "ethtool could not set rx-usecs on $IFACE (some drivers don't support it)"
    fi
else
    say "3/6 network: skipped"
fi

# ---------------------------------------------------------------- 4. card
say "4/6 7I76EU at $BOARD_IP"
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
    warn "no answer from $BOARD_IP: check the cable, the card's power (TB1 field + TB3 logic) and jumpers W13 down / W14 UP (IP from EEPROM, as shipped 10.10.10.10). Unknown EEPROM address: see 'Card address' in README.md."
fi

# ---------------------------------------------------------------- 5. config
if [ "$SKIP_INSTALL" = 0 ]; then
    say "5/6 install config to $DST_DIR"
    if [ -e "$DST_DIR" ] && [ "$(cd "$DST_DIR" && pwd)" != "$SRC_DIR" ]; then
        ask "$DST_DIR exists. Overwrite the files that come from this repository (others are kept)?" || die "aborted"
    fi
    run mkdir -p "$DST_DIR"
    if [ "$(cd "$DST_DIR" 2>/dev/null && pwd)" != "$SRC_DIR" ]; then
        for f in "$SRC_DIR"/*.ini "$SRC_DIR"/*.hal "$SRC_DIR"/*.comp "$SRC_DIR"/panel.xml "$SRC_DIR"/tool.tbl "$SRC_DIR"/README.md \
                 "$SRC_DIR"/job_status_server.py; do
            run cp "$f" "$DST_DIR/"
        done
        run mkdir -p "$DST_DIR/qtvcp/screens"
        run cp -r "$SRC_DIR/qtvcp/screens/bitcrush_lathe" "$DST_DIR/qtvcp/screens/"
        run chmod +x "$DST_DIR/job_status_server.py"
    fi
    run sudo halcompile --install "$SRC_DIR/emco_turret.comp"
    run sudo halcompile --install "$SRC_DIR/emco_turret_sim.comp"
    run mkdir -p "$HOME/linuxcnc/nc_files"
else
    say "5/6 config install: skipped"
fi

# ---------------------------------------------------------------- 6. systemd user services
if [ "$SKIP_SERVICES" = 0 ]; then
    say "6/6 systemd user services"
    UNIT_DIR="$HOME/.config/systemd/user"
    ENV_DIR="$HOME/.config/emco-pc-turn50"
    AUTOSTART_DIR="$HOME/.config/autostart"
    run mkdir -p "$UNIT_DIR" "$ENV_DIR" "$AUTOSTART_DIR"
    for f in emco-job-status.service emco-linuxcnc.service emco-desktop.target; do
        run cp "$SRC_DIR/systemd/$f" "$UNIT_DIR/"
    done
    run cp "$SRC_DIR/systemd/emco-desktop.desktop" "$AUTOSTART_DIR/"
    # settings: created once; systemd does not expand %h in environment files, so write the real path
    for f in job-status.env linuxcnc.env; do
        if [ -e "$ENV_DIR/$f" ]; then
            echo "keeping $ENV_DIR/$f"
        elif [ "$DRY" = 1 ]; then
            echo "  [dry-run] write $ENV_DIR/$f"
        else
            sed "s|%h|$HOME|g" "$SRC_DIR/systemd/$f" > "$ENV_DIR/$f"
        fi
    done
    run systemctl --user daemon-reload
    # web page: starts with the user manager; lingering starts that at boot, before any login
    run sudo loginctl enable-linger "$USER"
    run systemctl --user enable --now emco-job-status.service
    if [ "$AUTOSTART" = 1 ]; then
        run systemctl --user enable emco-linuxcnc.service
        echo "LinuxCNC starts after the next desktop login (systemctl --user disable emco-linuxcnc to stop that)"
    else
        run systemctl --user disable emco-linuxcnc.service || true
        echo "LinuxCNC autostart left disabled (systemctl --user enable emco-linuxcnc to turn it on)"
    fi
    if [ "$AUTOLOGIN" = 1 ]; then
        if [ -d /etc/lightdm ]; then
            warn "autologin: anybody at the PC gets the desktop of $USER without a password"
            if ask "Log $USER in automatically at boot (LightDM)?"; then
                run sudo mkdir -p /etc/lightdm/lightdm.conf.d
                if [ "$DRY" = 1 ]; then
                    echo "  [dry-run] write /etc/lightdm/lightdm.conf.d/50-emco-autologin.conf"
                else
                    printf '[Seat:*]\nautologin-user=%s\nautologin-user-timeout=0\n' "$USER" \
                        | sudo tee /etc/lightdm/lightdm.conf.d/50-emco-autologin.conf >/dev/null
                fi
            fi
        else
            warn "no LightDM found: set up automatic login in your display manager by hand"
        fi
        # An unattended control PC must never lock, blank or sleep: the screen is the machine panel.
        if ask "Never lock, blank or suspend this PC (screen saver/lock off for $USER, sleep targets masked)?"; then
            run sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
            if command -v xfconf-query >/dev/null; then
                xfset() {  # channel property type value
                    xfconf-query -c "$1" -p "$2" -n -t "$3" -s "$4" 2>/dev/null || xfconf-query -c "$1" -p "$2" -s "$4"
                }
                xfce_no_lock() {
                    xfset xfce4-screensaver /saver/enabled bool false
                    xfset xfce4-screensaver /saver/idle-activation/enabled bool false
                    xfset xfce4-screensaver /lock/enabled bool false
                    xfset xfce4-screensaver /lock/saver-activation/enabled bool false
                    xfset xfce4-screensaver /lock/sleep-activation bool false
                    xfset xfce4-power-manager /xfce4-power-manager/dpms-enabled bool false
                    xfset xfce4-power-manager /xfce4-power-manager/blank-on-ac int 0
                    xfset xfce4-power-manager /xfce4-power-manager/inactivity-on-ac int 14   # 14 = never
                    xfset xfce4-power-manager /xfce4-power-manager/lock-screen-suspend-hibernate bool false
                    xfset xfce4-session /shutdown/LockScreen bool false
                }
                if [ "$DRY" = 1 ]; then
                    echo "  [dry-run] xfconf-query: xfce4-screensaver saver/lock off, xfce4-power-manager DPMS/blank/suspend off"
                elif [ -S "/run/user/$(id -u)/bus" ]; then
                    # running desktop session: change its live settings (also saved to the profile)
                    DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus" xfce_no_lock
                else
                    # no session yet: a private xfconfd writes the profile files when it exits
                    export -f xfset xfce_no_lock
                    dbus-run-session -- bash -c xfce_no_lock
                fi
            else
                warn "no XFCE (xfconf-query): turn off the screen lock and blanking in your desktop by hand"
            fi
        fi
    fi
else
    say "6/6 systemd services: skipped"
fi

say "done"
cat <<EOF
Next:
  1. latency test (10 min, while using the PC):  latency-histogram --nobase --sbinterval 25000
     worst case should stay far below the 1 ms servo period; if not, disable C-states/power saving in the BIOS
  2. try the simulation (no card needed):         linuxcnc $DST_DIR/sim.ini
  3. bench start, machine NOT connected:          linuxcnc $DST_DIR/$CFG_NAME.ini
     (if LinuxCNC already runs as a service, stop it first: systemctl --user stop emco-linuxcnc)
  4. job status page (status + software STOP):    http://<this PC>:8080/   (service emco-job-status)
     settings: ~/.config/emco-pc-turn50/   logs: journalctl --user -u emco-job-status -u emco-linuxcnc
  5. follow the VERIFY list in $DST_DIR/README.md before connecting anything
EOF

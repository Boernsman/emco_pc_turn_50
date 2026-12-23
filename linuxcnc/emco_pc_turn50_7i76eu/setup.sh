#!/usr/bin/env bash
# Sets up a LinuxCNC PC for the EMCO PC Turn 50 / Mesa 7I76EU configuration.
#
#   ./setup.sh --iface <network interface for the 7I76EU> [--dry-run] [--skip-net] [--skip-install]
#              [--skip-services] [--no-autostart] [--autologin] [--branding] [--samba] [--host-ip a.b.c.d/24]
#   ./setup.sh --only-branding        # just step 7 (look of the PC), no --iface needed
#   ./setup.sh --only-samba           # just the network share for nc_files, no --iface needed
#   ./setup.sh --only-harden [--allow-net a.b.c.d/nn]   # just the hardening below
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
#      and the udev rule for the EMCO USB machine keyboard (udev/60-emco-panel.rules, group plugdev)
#   6. systemd user services (systemd/): emco-job-status (web page, from boot: lingering on) and
#      emco-linuxcnc (LinuxCNC + screen, started after desktop login; --no-autostart leaves it disabled).
#      Settings: ~/.config/emco-pc-turn50/*.env (created once, never overwritten).
#      --autologin also logs the current user into the desktop automatically (LightDM), so LinuxCNC
#      comes up after power-on without a login, and (after asking) turns off the screen saver, screen
#      lock, blanking and the XFCE power manager and masks the sleep targets, so the control PC never
#      locks or sleeps.
#   7. --branding: makes the PC look like a machine control instead of a Debian desktop (branding/):
#      wallpaper (bitcrush logo over a neon horizon, picked to match the screen), dark theme, no desktop
#      icons, no notification pop-ups, auto-hiding panels, mouse pointer hidden while idle (unclutter);
#      with sudo (asked): same picture on the login screen (LightDM), boot splash (Plymouth theme
#      emco-pc-turn50) and a hidden GRUB menu (Esc during boot still shows it).
#   --samba: network share "nc_files" (= ~/linuxcnc/nc_files, where LinuxCNC opens programs) for CAM output:
#      Samba with a password for this user (asked once, smbpasswd), no guest access, NetBIOS off (no
#      broadcasts on the Mesa port). Finder: smb://<PC>/nc_files, Windows: \\<PC>\nc_files.
#   --harden: SSH keys only and no root login (only if ~/.ssh/authorized_keys has a key; checked with
#      sshd -t), a firewall for incoming traffic (service emco-firewall, own nftables table): SSH, the job
#      status page (8080) and Samba (445) only from the shop network (detected, or --allow-net a.b.c.d/nn),
#      the Mesa port open, everything else dropped; offers to change this user's password.
# Nothing is overwritten without asking. --dry-run prints the commands instead of running them.

set -euo pipefail

CON_NAME="mesa-7i76eu"
CFG_NAME="emco_pc_turn50_7i76eu"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
# card address: [HOSTMOT2]IPADDR of the INI (one place to change it)
BOARD_IP="$(sed -n 's/^IPADDR *= *"\{0,1\}\([0-9.]*\)"\{0,1\}.*/\1/p' "$SRC_DIR/$CFG_NAME.ini" | head -n 1)"
HOST_IP=""
DST_DIR="$HOME/linuxcnc/configs/$CFG_NAME"

IFACE=""; DRY=0; SKIP_NET=0; SKIP_INSTALL=0; SKIP_SERVICES=0; AUTOSTART=1; AUTOLOGIN=0; BRANDING=0; ONLY_BRANDING=0; SAMBA=0; HARDEN=0; ALLOW_NET=""
while [ $# -gt 0 ]; do
    case "$1" in
        --iface) IFACE="${2:-}"; shift 2 ;;
        --dry-run) DRY=1; shift ;;
        --skip-net) SKIP_NET=1; shift ;;
        --skip-install) SKIP_INSTALL=1; shift ;;
        --skip-services) SKIP_SERVICES=1; shift ;;
        --no-autostart) AUTOSTART=0; shift ;;
        --autologin) AUTOLOGIN=1; shift ;;
        --branding) BRANDING=1; shift ;;
        --only-branding) BRANDING=1; ONLY_BRANDING=1; shift ;;
        --samba) SAMBA=1; shift ;;
        --only-samba) SAMBA=1; ONLY_BRANDING=1; shift ;;    # skips steps 1-6 like --only-branding
        --harden) HARDEN=1; shift ;;
        --only-harden) HARDEN=1; ONLY_BRANDING=1; shift ;;
        --allow-net) ALLOW_NET="${2:-}"; shift 2 ;;
        --host-ip) HOST_IP="${2:-}"; shift 2 ;;
        -h|--help) sed -n '2,/^set -euo/p' "$0" | sed '$d'; exit 0 ;;
        *) echo "unknown option: $1" >&2; exit 2 ;;
    esac
done

say()  { printf '\n\033[1m== %s\033[0m\n' "$*"; }
warn() { printf '\033[33mWARNING: %s\033[0m\n' "$*" >&2; }
die()  { printf '\033[31mERROR: %s\033[0m\n' "$*" >&2; exit 1; }
run()  { if [ "$DRY" = 1 ]; then printf '  [dry-run] %s\n' "$*"; else "$@"; fi; }
ask()  { [ "$DRY" = 1 ] && return 0; read -r -p "$1 [y/N] " a; [ "$a" = y ] || [ "$a" = Y ]; }
# XFCE settings: create the property if missing, else set it
xfset() {  # channel property type value
    xfconf-query -c "$1" -p "$2" -n -t "$3" -s "$4" 2>/dev/null || xfconf-query -c "$1" -p "$2" -s "$4"
}
# run a shell function against the desktop session's settings daemon (live), or, without a running
# session, against a private one that writes the profile files when it exits
xfce_apply() {  # function name
    if [ "$DRY" = 1 ]; then
        echo "  [dry-run] xfconf-query: $1"
    elif [ -S "/run/user/$(id -u)/bus" ]; then
        DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$(id -u)/bus" "$1" || warn "some XFCE settings could not be set ($1)"
    else
        export -f xfset "$1"
        dbus-run-session -- bash -c "$1" || warn "some XFCE settings could not be set ($1)"
    fi
}

if [ "$ONLY_BRANDING" = 0 ]; then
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
say "1/7 LinuxCNC version"
ver="$(dpkg-query -W -f='${Version}' linuxcnc-uspace 2>/dev/null || true)"
[ -n "$ver" ] || die "linuxcnc-uspace is not installed. Install the LinuxCNC 2.9.x ISO from linuxcnc.org first."
echo "linuxcnc-uspace $ver"
base="$(printf '%s' "${ver#*:}" | sed -E 's/^([0-9]+\.[0-9]+\.[0-9]+).*/\1/')"
if ! printf '%s\n%s\n' "2.9.1" "$base" | sort -V -C; then
    die "LinuxCNC $base is too old: the 7I76EU needs 2.9.1 or newer."
fi

# ---------------------------------------------------------------- 2. packages
say "2/7 packages: mesaflash, linuxcnc-uspace-dev, python3-serial (X9A000 keyboard), screen fonts"
missing=()
for p in mesaflash linuxcnc-uspace-dev ethtool python3-serial; do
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
    say "3/7 network interface for the 7I76EU"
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
    say "3/7 network: skipped"
fi

# ---------------------------------------------------------------- 4. card
say "4/7 7I76EU at $BOARD_IP"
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
    say "5/7 install config to $DST_DIR"
    if [ -e "$DST_DIR" ] && [ "$(cd "$DST_DIR" && pwd)" != "$SRC_DIR" ]; then
        ask "$DST_DIR exists. Overwrite the files that come from this repository (others are kept)?" || die "aborted"
    fi
    run mkdir -p "$DST_DIR"
    if [ "$(cd "$DST_DIR" 2>/dev/null && pwd)" != "$SRC_DIR" ]; then
        for f in "$SRC_DIR"/*.ini "$SRC_DIR"/*.hal "$SRC_DIR"/*.comp "$SRC_DIR"/panel.xml "$SRC_DIR"/tool.tbl "$SRC_DIR"/README.md \
                 "$SRC_DIR"/job_status_server.py "$SRC_DIR"/emco_panel.py; do
            run cp "$f" "$DST_DIR/"
        done
        run mkdir -p "$DST_DIR/qtvcp/screens"
        run cp -r "$SRC_DIR/qtvcp/screens/bitcrush_lathe" "$DST_DIR/qtvcp/screens/"
        run chmod +x "$DST_DIR/job_status_server.py"
        # bin/emco-qtvcp: the [DISPLAY] program, starts the screen scaled to the monitor
        run mkdir -p "$DST_DIR/bin"
        run cp "$SRC_DIR"/bin/* "$DST_DIR/bin/"
        run chmod +x "$DST_DIR"/bin/*
    fi
    # EMCO machine keyboard (USB): hidraw access for the plugdev group, used by emco_panel.py
    if [ ! -f /etc/udev/rules.d/60-emco-panel.rules ] || ! cmp -s "$SRC_DIR/udev/60-emco-panel.rules" /etc/udev/rules.d/60-emco-panel.rules; then
        run sudo install -m 644 "$SRC_DIR/udev/60-emco-panel.rules" /etc/udev/rules.d/60-emco-panel.rules
        run sudo udevadm control --reload
        run sudo udevadm trigger --subsystem-match=hidraw || true
    fi
    id -nG "$USER" | grep -qw plugdev || run sudo usermod -aG plugdev "$USER"
    run sudo halcompile --install "$SRC_DIR/emco_turret.comp"
    run sudo halcompile --install "$SRC_DIR/emco_turret_sim.comp"
    run mkdir -p "$HOME/linuxcnc/nc_files"
else
    say "5/7 config install: skipped"
fi

# ---------------------------------------------------------------- 6. systemd user services
if [ "$SKIP_SERVICES" = 0 ]; then
    say "6/7 systemd user services"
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
                xfce_apply xfce_no_lock   # screen saver/lock off, DPMS/blank/suspend off
                # xfce4-power-manager is not needed with all of that off, and it pops up "AccessDenied"
                # notifications (over the E-STOP button) for the sleep functions masked above: not started
                # at login any more. The power button is then handled by systemd-logind (clean shutdown).
                run mkdir -p "$HOME/.config/autostart"
                if [ "$DRY" = 1 ]; then
                    echo "  [dry-run] write ~/.config/autostart/xfce4-power-manager.desktop (Hidden=true)"
                else
                    printf '[Desktop Entry]\nType=Application\nName=Power Manager\nExec=xfce4-power-manager\nHidden=true\n' \
                        > "$HOME/.config/autostart/xfce4-power-manager.desktop"
                    pkill -u "$USER" -f "^xfce4-power-manager" || true
                fi
            else
                warn "no XFCE (xfconf-query): turn off the screen lock and blanking in your desktop by hand"
            fi
        fi
    fi
else
    say "6/7 systemd services: skipped"
fi
fi  # ONLY_BRANDING

# ---------------------------------------------------------------- network share for nc_files (--samba)
if [ "$SAMBA" = 1 ]; then
    say "network share: nc_files (Samba)"
    NC_DIR="$HOME/linuxcnc/nc_files"
    run mkdir -p "$NC_DIR"
    dpkg-query -W -f='${Status}' samba 2>/dev/null | grep -q "install ok installed" || run sudo apt-get install -y samba
    CONF=/etc/samba/smb.conf
    # the share, between markers, so a second run replaces it
    block="$(printf '%s\n' "# >>> emco-pc-turn50 nc_files (setup.sh --samba)" "[nc_files]" \
        "   comment = LinuxCNC programs of the EMCO PC Turn 50" "   path = $NC_DIR" "   valid users = $USER" \
        "   force user = $USER" "   read only = no" "   browseable = yes" "   guest ok = no" \
        "   create mask = 0644" "   directory mask = 0755" "# <<< emco-pc-turn50 nc_files")"
    if [ "$DRY" = 1 ]; then
        printf '  [dry-run] add to %s:\n%s\n' "$CONF" "$block"
    else
        sudo cp -n "$CONF" "$CONF.emco-bak" 2>/dev/null || true
        tmp="$(mktemp)"
        sudo sed '/^# >>> emco-pc-turn50 nc_files/,/^# <<< emco-pc-turn50 nc_files/d' "$CONF" > "$tmp"
        # no NetBIOS: nothing is broadcast, also not on the Mesa port; Finder/Windows connect by name or IP
        grep -q '^[[:space:]]*disable netbios' "$tmp" || sed -i 's/^\[global\]/[global]\n   # emco-pc-turn50 (setup.sh --samba): no NetBIOS broadcasts\n   disable netbios = yes/' "$tmp"
        printf '\n%s\n' "$block" >> "$tmp"
        testparm -s "$tmp" >/dev/null 2>&1 || { rm -f "$tmp"; die "the new $CONF does not pass testparm; nothing changed"; }
        sudo install -m 644 "$tmp" "$CONF"
        rm -f "$tmp"
    fi
    run sudo systemctl disable --now nmbd 2>/dev/null || true
    run sudo systemctl enable smbd
    run sudo systemctl restart smbd
    if [ "$DRY" = 0 ] && sudo pdbedit -L 2>/dev/null | grep -q "^$USER:"; then
        echo "Samba password for $USER already set (change it with: sudo smbpasswd $USER)"
    else
        echo "Set the password for the network share (user $USER):"
        run sudo smbpasswd -a "$USER"
    fi
    ip4="$(hostname -I 2>/dev/null | tr ' ' '\n' | grep -v "^${BOARD_IP%.*}\." | head -n 1 || true)"
    echo "share ready: Finder smb://${ip4:-<this PC>}/nc_files, Windows \\\\${ip4:-<this PC>}\\nc_files (user $USER)"
fi

# ---------------------------------------------------------------- hardening (--harden)
if [ "$HARDEN" = 1 ]; then
    say "hardening: SSH key-only, firewall"

    # --- SSH: keys only, no root login (only if this user can log in with a key)
    if [ ! -d /etc/ssh/sshd_config.d ]; then
        echo "no OpenSSH server: SSH part skipped"
    elif ! grep -Eq '^(ssh-|ecdsa-|sk-)' "$HOME/.ssh/authorized_keys" 2>/dev/null; then
        warn "no key in $HOME/.ssh/authorized_keys: password logins stay on (add a key with ssh-copy-id first)"
    else
        SSHD_CONF=/etc/ssh/sshd_config.d/50-emco-harden.conf
        if [ "$DRY" = 1 ]; then
            echo "  [dry-run] write $SSHD_CONF: PasswordAuthentication no, KbdInteractiveAuthentication no, PermitRootLogin no"
        else
            printf '%s\n' "# emco-pc-turn50 (setup.sh --harden): keys only, no root login" \
                "PasswordAuthentication no" "KbdInteractiveAuthentication no" "PermitRootLogin no" \
                | sudo tee "$SSHD_CONF" >/dev/null
            if sudo sshd -t; then
                sudo systemctl reload ssh 2>/dev/null || sudo systemctl reload sshd
                echo "SSH: keys only. Keep this session open and test a new login (ssh $USER@<this PC>) first."
                echo "     Undo: sudo rm $SSHD_CONF && sudo systemctl reload ssh"
            else
                sudo rm -f "$SSHD_CONF"
                warn "sshd rejected the settings, nothing changed"
            fi
        fi
    fi

    # --- firewall: incoming only, own nftables table (the hm2_eth rules are left alone)
    command -v nft >/dev/null || run sudo apt-get install -y nftables
    MESA_IF="$(ip -o -4 addr show 2>/dev/null | awk -v n="${BOARD_IP%.*}." 'index($4,n)==1{print $2; exit}' || true)"
    if [ -z "$ALLOW_NET" ]; then
        def_if="$(ip -o -4 route show default 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="dev"){print $(i+1); exit}}')"
        [ -n "$def_if" ] && ALLOW_NET="$(ip -o -4 route show dev "$def_if" scope link 2>/dev/null | awk '$1 ~ /\//{print $1; exit}')"
    fi
    if [ -z "$ALLOW_NET" ]; then
        warn "shop network not found (no default route): firewall skipped; run again with --allow-net a.b.c.d/nn"
    else
        echo "firewall: SSH, job status page (8080) and Samba (445) from $ALLOW_NET; Mesa port ${MESA_IF:-(none found)} open"
        FW=/etc/emco-firewall.nft
        MESA_RULE=""
        [ -n "$MESA_IF" ] && MESA_RULE="iifname \"$MESA_IF\" accept    # Mesa 7I76EU link"
        rules="$(cat <<EOF
# emco-pc-turn50 (setup.sh --harden): incoming traffic only; regenerate with setup.sh --harden
table inet emco_harden
delete table inet emco_harden
table inet emco_harden {
    chain input {
        type filter hook input priority 0; policy drop;
        iifname "lo" accept
        ct state established,related accept
        ct state invalid drop
        $MESA_RULE
        ip protocol icmp accept
        meta l4proto ipv6-icmp accept
        udp sport 67 udp dport 68 accept    # DHCP replies
        ip saddr $ALLOW_NET tcp dport { 22, 8080, 445 } accept
    }
}
EOF
)"
        if [ "$DRY" = 1 ]; then
            printf '  [dry-run] write %s:\n%s\n' "$FW" "$rules"
        else
            printf '%s\n' "$rules" | sudo tee "$FW" >/dev/null
            sudo nft -c -f "$FW" || die "firewall rules rejected by nft, nothing activated ($FW)"
            printf '%s\n' "[Unit]" "Description=EMCO PC Turn 50 firewall (incoming, setup.sh --harden)" \
                "After=network-pre.target" "Before=network-online.target" "" \
                "[Service]" "Type=oneshot" "RemainAfterExit=yes" \
                "ExecStart=/usr/sbin/nft -f $FW" "ExecStop=/usr/sbin/nft delete table inet emco_harden" "" \
                "[Install]" "WantedBy=multi-user.target" | sudo tee /etc/systemd/system/emco-firewall.service >/dev/null
            sudo systemctl daemon-reload
            sudo systemctl enable emco-firewall.service
            sudo systemctl restart emco-firewall.service
            echo "firewall active. Undo: sudo systemctl disable --now emco-firewall"
        fi
    fi

    # --- password
    if ask "Change the password of $USER now (used for sudo; give Samba its own: sudo smbpasswd $USER)?"; then
        run passwd
    fi
fi

# ---------------------------------------------------------------- 7. branding
if [ "$BRANDING" = 1 ]; then
    say "7/7 branding: wallpaper, dark theme, boot splash"
    BR="$SRC_DIR/branding"
    [ -d "$BR" ] || die "no $BR"
    # wallpaper matching the screen, else the largest one (shown zoomed)
    res="$(DISPLAY="${DISPLAY:-:0}" xrandr 2>/dev/null | awk '/\*/{print $1; exit}' || true)"
    WP="$BR/wallpaper_${res:-none}.png"
    [ -f "$WP" ] || WP="$(ls -S "$BR"/wallpaper_*.png | head -n 1)"
    echo "screen ${res:-unknown}, wallpaper $(basename "$WP")"
    WP_DIR="$HOME/.local/share/backgrounds/emco-pc-turn50"
    run mkdir -p "$WP_DIR"
    run cp "$WP" "$WP_DIR/wallpaper.png"
    if command -v xfconf-query >/dev/null; then
        WP_FILE="$WP_DIR/wallpaper.png"
        MONITORS="$(DISPLAY="${DISPLAY:-:0}" xrandr 2>/dev/null | awk '/ connected/{print $1}' | tr '\n' ' ' || true)"
        export WP_FILE MONITORS
        xfce_branding() {
            # wallpaper on every monitor and workspace (xfdesktop 4.18+ names monitors, older ones number them)
            local n m w
            n="$(xfconf-query -c xfwm4 -p /general/workspace_count 2>/dev/null || echo 4)"
            for m in $MONITORS 0 1; do
                for w in $(seq 0 $((n - 1))); do
                    xfset xfce4-desktop "/backdrop/screen0/monitor$m/workspace$w/last-image" string "$WP_FILE"
                    xfset xfce4-desktop "/backdrop/screen0/monitor$m/workspace$w/image-style" int 5   # zoomed
                    xfset xfce4-desktop "/backdrop/screen0/monitor$m/workspace$w/color-style" int 0
                    xfset xfce4-desktop "/backdrop/screen0/monitor$m/workspace$w/rgba1" string "rgba(13,2,33,1)" 2>/dev/null || true
                done
                xfset xfce4-desktop "/backdrop/screen0/monitor$m/last-image" string "$WP_FILE"
                xfset xfce4-desktop "/backdrop/screen0/monitor$m/image-style" int 5
            done
            xfset xfce4-desktop /desktop-icons/style int 0                 # no desktop icons
            xfset xsettings /Net/ThemeName string Adwaita-dark             # dark windows and dialogs
            xfset xsettings /Net/IconThemeName string Adwaita
            xfset xsettings /Gtk/ApplicationPreferDarkTheme bool true 2>/dev/null || true
            xfset xfwm4 /general/theme string Default-hdpi                 # title bars readable at 1440p
            xfset xfce4-panel /panels/dark-mode bool true
            xfset xfce4-panel /panels/panel-1/autohide-behavior uint 1     # top bar: hides when a window covers it
            xfset xfce4-panel /panels/panel-2/autohide-behavior uint 2     # dock: hidden until the pointer touches the edge
            xfset xfce4-notifyd /do-not-disturb bool true                  # no notification pop-ups
        }
        xfce_apply xfce_branding
    else
        warn "no XFCE (xfconf-query): set the wallpaper $WP and a dark theme by hand"
    fi
    # hide the mouse pointer while idle (touch screen); comes back on the first movement
    if ! command -v unclutter >/dev/null; then
        run sudo apt-get install -y unclutter-xfixes || warn "unclutter-xfixes not installed: the pointer stays visible"
    fi
    run mkdir -p "$HOME/.config/autostart"
    if [ "$DRY" = 1 ]; then
        echo "  [dry-run] write ~/.config/autostart/emco-unclutter.desktop"
    else
        printf '[Desktop Entry]\nType=Application\nName=Hide idle mouse pointer\nExec=unclutter --timeout 3 --jitter 2\nX-GNOME-Autostart-enabled=true\n' \
            > "$HOME/.config/autostart/emco-unclutter.desktop"
        pgrep -u "$USER" -x unclutter >/dev/null || (DISPLAY="${DISPLAY:-:0}" setsid unclutter --timeout 3 --jitter 2 >/dev/null 2>&1 &) || true
    fi

    # system-wide part: login screen, boot splash, GRUB
    if ask "Also brand the login screen, the boot splash and hide the GRUB menu (needs sudo)?"; then
        SYS_WP=/usr/share/backgrounds/emco-pc-turn50/wallpaper.png
        run sudo install -D -m 644 "$WP" "$SYS_WP"
        if [ -d /etc/lightdm ]; then
            run sudo mkdir -p /etc/lightdm/lightdm-gtk-greeter.conf.d
            if [ "$DRY" = 1 ]; then
                echo "  [dry-run] write /etc/lightdm/lightdm-gtk-greeter.conf.d/50-emco.conf"
            else
                printf '[greeter]\nbackground=%s\ntheme-name=Adwaita-dark\nicon-theme-name=Adwaita\nuser-background=false\n' "$SYS_WP" \
                    | sudo tee /etc/lightdm/lightdm-gtk-greeter.conf.d/50-emco.conf >/dev/null
            fi
        fi
        if [ -x /usr/sbin/plymouth-set-default-theme ] || command -v plymouth-set-default-theme >/dev/null; then
            TH=/usr/share/plymouth/themes/emco-pc-turn50
            run sudo install -d "$TH"
            run sudo install -m 644 "$BR"/plymouth/emco-pc-turn50/* "$TH/"
            # 1920x1080 keeps the initramfs small; the splash scales it to the screen
            run sudo install -m 644 "$BR/wallpaper_1920x1080.png" "$TH/background.png"
            echo "rebuilding the initramfs with the new splash (takes a minute)"
            run sudo /usr/sbin/plymouth-set-default-theme -R emco-pc-turn50
        else
            warn "plymouth not installed: no boot splash (sudo apt-get install plymouth, then rerun)"
        fi
        if [ -f /etc/default/grub ]; then
            run sudo mkdir -p /etc/default/grub.d
            if [ "$DRY" = 1 ]; then
                echo "  [dry-run] write /etc/default/grub.d/50-emco.cfg; update-grub"
            else
                printf '%s\n' '# setup.sh --branding: no boot menu (Esc during boot shows it), splash instead of kernel text' \
                    'GRUB_TIMEOUT=0' 'GRUB_TIMEOUT_STYLE=hidden' \
                    'GRUB_CMDLINE_LINUX_DEFAULT="$GRUB_CMDLINE_LINUX_DEFAULT splash loglevel=3"' \
                    | sudo tee /etc/default/grub.d/50-emco.cfg >/dev/null
                run sudo /usr/sbin/update-grub
            fi
        fi
    fi
else
    [ "$ONLY_BRANDING" = 1 ] || echo "(look of the PC unchanged; ./setup.sh --only-branding applies it)"
fi

say "done"
if [ "$ONLY_BRANDING" = 1 ]; then
    [ "$BRANDING" = 1 ] && echo "Reboot to see the boot splash and the login screen."
    exit 0
fi
cat <<EOF
Next:
  1. latency test (10 min, while using the PC):  latency-histogram --nobase --sbinterval 25000
     worst case should stay far below the 1 ms servo period; if not, disable C-states/power saving in the BIOS
  2. try the simulation (no card needed):         linuxcnc $DST_DIR/sim.ini
  3. bench start, machine NOT connected:          linuxcnc $DST_DIR/$CFG_NAME.ini
     (if LinuxCNC already runs as a service, stop it first: systemctl --user stop emco-linuxcnc)
  4. job status page (status, software STOP, send job): http://<this PC>:8080/   (service emco-job-status)
     settings: ~/.config/emco-pc-turn50/   logs: journalctl --user -u emco-job-status -u emco-linuxcnc
  5. follow the VERIFY list in $DST_DIR/README.md before connecting anything
EOF

#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════════════════
#  IXIN OS Mobile — le bureau IXIN sur Chromebook, tablette et téléphone Android
#
#    bash ixin-os-mobile.sh                 installe tout (la première fois), puis ouvre le bureau
#    bash ixin-os-mobile.sh --mettre-a-jour met à jour le bureau et ses applications
#    bash ixin-os-mobile.sh --supprimer     retire tout ce qui a été installé
#
#  Android (7 ou plus récent) : dans l'application Termux, avec l'application Termux:X11 pour l'écran.
#  Chromebook : dans le Terminal Linux (Paramètres → À propos de ChromeOS → Développeurs).
#  Marche aussi sur Debian et Ubuntu, processeurs ARM 64 bits et Intel / AMD 64 bits.
#
#  Ces appareils ont presque tous un processeur ARM : IXIN OS pour PC ne peut pas s'y installer. IXIN OS
#  Mobile en reprend le bureau et les applications sur une base Debian, à la vitesse de l'appareil (pas
#  d'émulation). Android ou ChromeOS reste en place, rien n'est déverrouillé. Pas de jeux Windows / Steam.
#
#  Pour les tests : IXIN_ECRAN=:N (écran X déjà ouvert), IXIN_IMAGES=<dossier> (images locales).
# ═══════════════════════════════════════════════════════════════════════════
set -euo pipefail

SITE="https://hashcat-max.github.io/IXIN-GROUP/site"
CONTAINER=debian
UTILISATEUR=ixin

say()  { printf '\e[38;2;25;243;164m==>\e[0m \e[1m%s\e[0m\n' "$*"; }
warn() { printf '\e[33m ! \e[0m%s\n' "$*" >&2; }
fail() { printf '\e[31mErreur :\e[0m %s\n' "$*" >&2; exit 1; }

SELF="$(realpath "${BASH_SOURCE[0]:-$0}" 2>/dev/null || true)"
[[ -f "$SELF" ]] || fail "Enregistrez d'abord ce fichier, puis lancez : bash ixin-os-mobile.sh"

case "$(uname -m)" in
    aarch64|arm64|x86_64) ;;
    *) fail "Cet appareil a un processeur 32 bits ($(uname -m)) : IXIN OS Mobile demande un processeur 64 bits." ;;
esac

free_gb() { local _a _b _c k _d; read -r _a _b _c k _d < <(df -Pk "$1" | tail -n 1); echo $(( k / 1024 / 1024 )); }

# ════ Partie commune : le bureau IXIN, installé dans Debian / Ubuntu (root) ════
PAQUETS=(xfce4-session xfwm4 xfdesktop4 xfce4-panel xfce4-settings xfce4-terminal xfce4-whiskermenu-plugin
         xfce4-notifyd xfconf thunar thunar-archive-plugin xarchiver mousepad ristretto atril galculator
         firefox-esr firefox-esr-l10n-fr keepassxc vlc dbus-x11 at-spi2-core x11-xserver-utils x11-utils
         papirus-icon-theme adwaita-icon-theme gnome-themes-extra arc-theme fonts-inter fonts-noto-core
         fonts-noto-color-emoji pulseaudio-utils locales sudo ca-certificates curl less nano unzip)

bureau_paquets() {
    export DEBIAN_FRONTEND=noninteractive
    say "Installation du bureau et des applications (5 à 20 minutes selon l'appareil)…"
    apt-get update -q
    # Nom des paquets Firefox différent sur Ubuntu : ce qui n'existe pas est laissé de côté
    local p ok=()
    for p in "${PAQUETS[@]}"; do
        apt-cache show "$p" >/dev/null 2>&1 && ok+=("$p") || warn "paquet $p absent de cette distribution : ignoré"
    done
    apt-get install -y -q --no-install-recommends "${ok[@]}"
    if [[ -f /etc/locale.gen ]] && ! grep -q '^fr_FR.UTF-8' /etc/locale.gen; then
        sed -i 's/^# *fr_FR.UTF-8/fr_FR.UTF-8/' /etc/locale.gen
        locale-gen >/dev/null
    fi
}

bureau_fichiers() {
    local share=/usr/share/ixin-mobile f
    install -d "$share" "$share/config/xfce4/xfconf/xfce-perchannel-xml" "$share/config/xfce4/terminal"
    for f in fond.png logo.png; do
        if [[ -n "${IXIN_IMAGES:-}" ]]; then cp "$IXIN_IMAGES/$f" "$share/$f"
        else curl -fsSL --retry 5 -o "$share/$f.new" "$SITE/mobile/$f" && mv "$share/$f.new" "$share/$f"; fi
        chmod 644 "$share/$f"
    done
    local x="$share/config/xfce4/xfconf/xfce-perchannel-xml"
    cat > "$x/xsettings.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xsettings" version="1.0">
  <property name="Net" type="empty">
    <property name="ThemeName" type="string" value="Arc-Dark"/>
    <property name="IconThemeName" type="string" value="Papirus-Dark"/>
  </property>
  <property name="Gtk" type="empty">
    <property name="FontName" type="string" value="Inter 10"/>
    <property name="MonospaceFontName" type="string" value="Monospace 10"/>
  </property>
</channel>
XML
    cat > "$x/xfwm4.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfwm4" version="1.0">
  <property name="general" type="empty">
    <property name="theme" type="string" value="Arc-Dark"/>
    <property name="title_font" type="string" value="Inter Semi-Bold 10"/>
    <property name="use_compositing" type="bool" value="false"/>
    <property name="workspace_count" type="int" value="1"/>
  </property>
</channel>
XML
    cat > "$x/xfce4-session.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-session" version="1.0">
  <property name="general" type="empty">
    <property name="SaveOnExit" type="bool" value="false"/>
  </property>
</channel>
XML
    cat > "$x/xfce4-panel.xml" <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<channel name="xfce4-panel" version="1.0">
  <property name="configver" type="int" value="2"/>
  <property name="panels" type="array">
    <value type="int" value="1"/>
    <property name="dark-mode" type="bool" value="true"/>
    <property name="panel-1" type="empty">
      <property name="position" type="string" value="p=8;x=0;y=0"/>
      <property name="position-locked" type="bool" value="true"/>
      <property name="length" type="uint" value="100"/>
      <property name="size" type="uint" value="46"/>
      <property name="icon-size" type="uint" value="28"/>
      <property name="background-style" type="uint" value="1"/>
      <property name="background-rgba" type="array">
        <value type="double" value="0.043"/><value type="double" value="0.047"/>
        <value type="double" value="0.063"/><value type="double" value="1"/>
      </property>
      <property name="plugin-ids" type="array">
        <value type="int" value="1"/><value type="int" value="2"/><value type="int" value="3"/>
        <value type="int" value="4"/><value type="int" value="5"/><value type="int" value="6"/>
        <value type="int" value="7"/><value type="int" value="8"/>
      </property>
    </property>
  </property>
  <property name="plugins" type="empty">
    <property name="plugin-1" type="string" value="whiskermenu">
      <property name="button-icon" type="string" value="/usr/share/ixin-mobile/logo.png"/>
      <property name="show-button-title" type="bool" value="false"/>
    </property>
    <property name="plugin-2" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="thunar.desktop"/></property>
    </property>
    <property name="plugin-3" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="firefox-esr.desktop"/></property>
    </property>
    <property name="plugin-4" type="string" value="launcher">
      <property name="items" type="array"><value type="string" value="xfce4-terminal.desktop"/></property>
    </property>
    <property name="plugin-5" type="string" value="tasklist">
      <property name="flat-buttons" type="bool" value="true"/>
    </property>
    <property name="plugin-6" type="string" value="separator">
      <property name="expand" type="bool" value="true"/>
      <property name="style" type="uint" value="0"/>
    </property>
    <property name="plugin-7" type="string" value="systray"/>
    <property name="plugin-8" type="string" value="clock">
      <property name="digital-layout" type="uint" value="3"/>
      <property name="digital-time-format" type="string" value="%H:%M"/>
    </property>
  </property>
</channel>
XML
    mkdir -p "$share/config/xfce4/panel"
    printf 'button-icon=/usr/share/ixin-mobile/logo.png\nshow-button-title=false\n' > "$share/config/xfce4/panel/whiskermenu-1.rc"
    local n d
    while read -r n d; do
        install -d "$share/config/xfce4/panel/launcher-$n"
        [[ -f "/usr/share/applications/$d" ]] && cp "/usr/share/applications/$d" "$share/config/xfce4/panel/launcher-$n/"
    done <<< $'2 thunar.desktop\n3 firefox-esr.desktop\n4 xfce4-terminal.desktop'
    chmod -R a+rX "$share"

    # Lance la session sur l'écran $DISPLAY
    cat > /usr/local/bin/ixin-bureau <<'SH'
#!/bin/bash
# IXIN OS Mobile — ouvre le bureau sur l'écran X indiqué par DISPLAY
export LANG=fr_FR.UTF-8 LANGUAGE=fr XDG_CURRENT_DESKTOP=XFCE GDK_BACKEND=x11 QT_QPA_PLATFORM=xcb MOZ_ENABLE_WAYLAND=0
# Isolation de Firefox impossible dans Termux (proot) ; l'application Android isole déjà l'ensemble
[[ -n "${IXIN_TERMUX:-}" ]] && export MOZ_DISABLE_CONTENT_SANDBOX=1 MOZ_DISABLE_GMP_SANDBOX=1
unset WAYLAND_DISPLAY SESSION_MANAGER DBUS_SESSION_BUS_ADDRESS
# Réglages à part : ceux d'un autre bureau de l'appareil ne sont pas touchés
export XDG_CONFIG_HOME="$HOME/.config/ixin-mobile"
if [[ ! -d "$XDG_CONFIG_HOME/xfce4" ]]; then
    mkdir -p "$XDG_CONFIG_HOME"
    cp -r /usr/share/ixin-mobile/config/. "$XDG_CONFIG_HOME/"
fi
if [[ -z "${XDG_RUNTIME_DIR:-}" || ! -w "${XDG_RUNTIME_DIR:-/}" ]]; then
    XDG_RUNTIME_DIR="$(mktemp -d /tmp/ixin-session.XXXXXX)"; export XDG_RUNTIME_DIR
fi
mkdir -p "$XDG_CONFIG_HOME/autostart"
cat > "$XDG_CONFIG_HOME/autostart/ixin-fond.desktop" <<'D'
[Desktop Entry]
Type=Application
Name=Fond d'écran IXIN
Exec=/usr/local/bin/ixin-fond
D
exec dbus-launch --exit-with-session xfce4-session
SH
    # Fond d'écran : la propriété porte le nom de l'écran, différent sur chaque appareil
    cat > /usr/local/bin/ixin-fond <<'SH'
#!/bin/bash
# IXIN OS Mobile — fond d'écran IXIN sur tous les écrans, une seule fois (ensuite, au choix de l'utilisateur)
done="$XDG_CONFIG_HOME/fond-applique"
[[ -e $done ]] && exit 0
for _ in $(seq 20); do pgrep -x xfdesktop >/dev/null && break; sleep 1; done
sleep 2
mapfile -t screens < <(xrandr 2>/dev/null | awk '/ connected/ { print $1 }')
for s in "${screens[@]}" screen builtin; do
    b="/backdrop/screen0/monitor$s/workspace0"
    xfconf-query -c xfce4-desktop -p "$b/last-image" -n -t string -s /usr/share/ixin-mobile/fond.png
    xfconf-query -c xfce4-desktop -p "$b/image-style" -n -t int -s 5
done
touch "$done"
SH
    chmod 755 /usr/local/bin/ixin-bureau /usr/local/bin/ixin-fond
}

# ════ Android (Termux) ════
termux_lancer() {
    cat > "$PREFIX/bin/ixin-os" <<SH
#!$PREFIX/bin/bash
# IXIN OS Mobile — « ixin-os » ouvre le bureau, « ixin-os stop » le ferme
if [[ "\${1:-}" == stop ]]; then
    pkill -f com.termux.x11 ; pkill -f xfce4-session ; pulseaudio --kill 2>/dev/null ; termux-wake-unlock 2>/dev/null
    exit 0
fi
termux-wake-lock 2>/dev/null
pkill -f com.termux.x11 2>/dev/null
pulseaudio --start --exit-idle-time=-1 --load="module-native-protocol-tcp auth-ip-acl=127.0.0.1 auth-anonymous=1" 2>/dev/null
termux-x11 :1 >/dev/null 2>&1 &
sleep 3
am start --user 0 -n com.termux.x11/com.termux.x11.MainActivity >/dev/null 2>&1
echo "IXIN OS s'ouvre dans l'application Termux:X11. Pour fermer : « ixin-os stop »."
proot-distro login $CONTAINER --user $UTILISATEUR --shared-tmp -- env DISPLAY=:1 IXIN_TERMUX=1 PULSE_SERVER=127.0.0.1 /usr/local/bin/ixin-bureau >/dev/null 2>&1
termux-wake-unlock 2>/dev/null
SH
    chmod 755 "$PREFIX/bin/ixin-os"
    mkdir -p "$HOME/.shortcuts" && cp "$PREFIX/bin/ixin-os" "$HOME/.shortcuts/IXIN OS"
}

termux_installer() {
    (( $(free_gb "$HOME") >= 5 )) || fail "Il faut 5 Go libres sur l'appareil (libres : $(free_gb "$HOME") Go)."
    say "Préparation de Termux…"
    export DEBIAN_FRONTEND=noninteractive
    pkg upgrade -y -o Dpkg::Options::=--force-confnew </dev/null || warn "mise à jour de Termux incomplète"
    pkg install -y x11-repo
    pkg install -y proot-distro termux-x11-nightly pulseaudio
    if proot-distro login $CONTAINER -- true >/dev/null 2>&1; then
        say "Debian déjà installé"
    else
        say "Téléchargement de Debian…"
        proot-distro install debian:trixie || proot-distro install debian || fail "Debian n'a pas pu être téléchargé : vérifiez la connexion, puis relancez."
    fi
    termux_bureau
    termux_lancer
}

termux_bureau() {
    cp "$SELF" "$PREFIX/tmp/ixin-os-mobile.sh"
    local images=()
    if [[ -n "${IXIN_IMAGES:-}" ]]; then
        rm -rf "$PREFIX/tmp/ixin-images" && cp -r "$IXIN_IMAGES" "$PREFIX/tmp/ixin-images"
        images=(IXIN_IMAGES=/tmp/ixin-images)
    fi
    proot-distro login $CONTAINER --shared-tmp -- env "${images[@]}" bash /tmp/ixin-os-mobile.sh --bureau $UTILISATEUR
}

termux_fin() {
    # Application qui affiche le bureau
    if ! { cmd package path com.termux.x11 || pm path com.termux.x11; } >/dev/null 2>&1; then
        cat <<'TXT'

Dernière étape : installez l'application Termux:X11, qui affiche le bureau.
  1. Ouvrez https://github.com/termux/termux-x11/releases/tag/nightly
  2. Téléchargez « termux-x11-default-release.apk », ouvrez-le et acceptez l'installation.
  3. Revenez ici et tapez :  ixin-os
TXT
        termux-open-url https://github.com/termux/termux-x11/releases/tag/nightly 2>/dev/null || true
        exit 0
    fi
    say "IXIN OS est prêt. La prochaine fois, ouvrez Termux et tapez : ixin-os"
    exec ixin-os
}

# ════ Chromebook, Debian, Ubuntu ════
sudo_() { if [[ $EUID -eq 0 ]]; then "$@"; else sudo "$@"; fi; }

linux_installer() {
    (( $(free_gb /) >= 3 )) || fail "Il faut 3 Go libres (libres : $(free_gb /) Go). Chromebook : Paramètres → À propos de ChromeOS → Développeurs → Environnement de développement Linux → Taille du disque."
    linux_bureau
    sudo_ install -m 755 "$SELF" /usr/local/bin/ixin-os-mobile
    sudo_ tee /usr/share/applications/ixin-os-mobile.desktop >/dev/null <<'D'
[Desktop Entry]
Type=Application
Name=IXIN OS
Comment=Ouvrir le bureau IXIN OS Mobile
Exec=/usr/local/bin/ixin-os-mobile --demarrer
Icon=/usr/share/ixin-mobile/logo.png
Terminal=false
Categories=System;
StartupWMClass=Xephyr
D
}

linux_bureau() {
    sudo_ env ${IXIN_IMAGES:+IXIN_IMAGES="$IXIN_IMAGES"} bash "$SELF" --bureau
    DEBIAN_FRONTEND=noninteractive sudo_ apt-get install -y -q --no-install-recommends xserver-xephyr
}

linux_demarrer() {
    if [[ -n "${IXIN_ECRAN:-}" ]]; then exec env DISPLAY="$IXIN_ECRAN" /usr/local/bin/ixin-bureau; fi
    [[ -n "${DISPLAY:-}" ]] || fail "Aucun écran graphique : ouvrez « IXIN OS » depuis le lanceur d'applications."
    # Le bureau s'ouvre dans sa propre fenêtre, à la taille de l'écran ; l'agrandir ou la réduire adapte le bureau
    local n=5 size
    while [[ -e /tmp/.X11-unix/X$n ]]; do n=$((n + 1)); done
    size="$(xrandr 2>/dev/null | sed -nE 's/.* connected.* ([0-9]+x[0-9]+)\+.*/\1/p' | head -n 1)"
    Xephyr ":$n" -br -noreset -nolisten tcp -resizeable -title "IXIN OS" -screen "${size:-1280x720}" &
    local x=$!
    trap 'kill $x 2>/dev/null' EXIT
    for _ in $(seq 50); do [[ -e /tmp/.X11-unix/X$n ]] && break; sleep 0.2; done
    DISPLAY=":$n" /usr/local/bin/ixin-bureau
}

# ════ choix ════
if [[ "${1:-}" == --bureau ]]; then          # partie commune, lancée en root dans Debian / Ubuntu
    bureau_paquets
    bureau_fichiers
    if [[ -n "${2:-}" ]] && ! id "$2" >/dev/null 2>&1; then
        useradd -m -s /bin/bash "$2"
        echo "$2 ALL=(ALL) NOPASSWD: ALL" > "/etc/sudoers.d/$2"; chmod 440 "/etc/sudoers.d/$2"
    fi
    say "Bureau IXIN installé"
    exit 0
fi

if [[ "${PREFIX:-}" == *com.termux* ]]; then
    case "${1:-}" in
        "") [[ -x "$PREFIX/bin/ixin-os" ]] || termux_installer; termux_fin ;;
        --preparer) termux_installer ;;
        --demarrer) exec ixin-os ;;
        --mettre-a-jour)
            termux_bureau; termux_lancer
            proot-distro login $CONTAINER -- bash -c 'DEBIAN_FRONTEND=noninteractive apt-get -y -q full-upgrade && apt-get clean'
            say "IXIN OS Mobile est à jour." ;;
        --supprimer)
            read -r -p "Supprimer IXIN OS Mobile et tous les fichiers créés dedans ? [o/N] " r
            [[ "$r" == [oOyY]* ]] || exit 0
            ixin-os stop 2>/dev/null || true
            proot-distro remove $CONTAINER || true
            rm -f "$PREFIX/bin/ixin-os" "$HOME/.shortcuts/IXIN OS"
            say "IXIN OS Mobile supprimé. Vous pouvez aussi désinstaller Termux et Termux:X11." ;;
        *) sed -n '2,19p' "$SELF" | sed 's/^#  \{0,1\}//' ;;
    esac
elif command -v apt-get >/dev/null; then
    case "${1:-}" in
        "") [[ -x /usr/local/bin/ixin-bureau ]] || linux_installer
            say "IXIN OS est prêt : il est aussi dans le lanceur d'applications (« IXIN OS »)."
            linux_demarrer ;;
        --preparer) linux_installer ;;
        --demarrer) linux_demarrer ;;
        --mettre-a-jour)
            linux_bureau
            sudo_ env DEBIAN_FRONTEND=noninteractive apt-get -y -q upgrade
            say "IXIN OS Mobile est à jour." ;;
        --supprimer)
            sudo_ rm -rf /usr/share/ixin-mobile /usr/local/bin/ixin-bureau /usr/local/bin/ixin-fond \
                /usr/local/bin/ixin-os-mobile /usr/share/applications/ixin-os-mobile.desktop
            rm -rf "$HOME/.config/ixin-mobile"
            say "IXIN OS Mobile supprimé (les applications installées, Firefox par exemple, sont gardées)." ;;
        *) sed -n '2,19p' "$SELF" | sed 's/^#  \{0,1\}//' ;;
    esac
else
    fail "Appareil non reconnu. Android : lancez ce script dans Termux. Chromebook : dans le Terminal Linux. PC Linux : utilisez plutôt ixin-os-vm.sh."
fi

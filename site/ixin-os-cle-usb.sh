#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════════════════
#  IXIN OS — créer la clé USB d'installation, depuis Linux ou macOS
#
#    bash ixin-os-cle-usb.sh                télécharge IXIN OS, le vérifie et le met sur une clé USB
#    bash ixin-os-cle-usb.sh --iso          télécharge et vérifie l'ISO seulement (un seul fichier)
#    bash ixin-os-cle-usb.sh fichier.iso    met sur une clé USB une ISO déjà téléchargée
#
#  Seules les clés USB et cartes mémoire de 6 à 300 Go sont proposées, jamais le disque de
#  l'ordinateur. Sous Windows : IXIN OS Setup (IXIN-OS-Setup.exe) fait la même chose.
# ═══════════════════════════════════════════════════════════════════════════
# Compatible avec bash 3.2, celui de macOS
set -euo pipefail

REPO=hashcat-max/IXIN-GROUP
API="https://api.github.com/repos/$REPO/releases/latest"
MIRROR="https://hashcat-max.github.io/IXIN-GROUP/site/release.json"
MAC=0; [[ "$(uname -s)" == Darwin ]] && MAC=1

say()  { printf '\033[38;2;25;243;164m==>\033[0m \033[1m%s\033[0m\n' "$*"; }
fail() { printf '\033[31mErreur :\033[0m %s\n' "$*" >&2; exit 1; }
sha()  { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d ' ' -f 1; }

telecharger() {
    local json tag urls sha_url url name want dir free
    dir="${IXIN_DOSSIER:-}"
    [[ -n "$dir" ]] || dir="$(xdg-user-dir DOWNLOAD 2>/dev/null || true)"
    [[ -n "$dir" && -d "$dir" ]] || dir="$HOME/Downloads"
    [[ -d "$dir" ]] || dir="$HOME"
    say "Recherche de la dernière version d'IXIN OS…" >&2
    json="$(curl -fsSL --retry 3 --max-time 60 "$API" 2>/dev/null || true)"
    grep -q browser_download_url <<<"$json" || json="$(curl -fsSL --retry 3 --max-time 60 "$MIRROR")" || fail "GitHub est injoignable : vérifiez la connexion Internet."
    tag="$(grep -o '"tag_name": *"[^"]*"' <<<"$json" | head -n 1 | cut -d '"' -f 4)"
    urls="$(grep -o '"browser_download_url": *"[^"]*\.iso\.part[0-9]*"' <<<"$json" | cut -d '"' -f 4 | sort)"
    sha_url="$(grep -o '"browser_download_url": *"[^"]*\.iso\.sha256"' <<<"$json" | head -n 1 | cut -d '"' -f 4)"
    [[ -n "$urls" && -n "$sha_url" ]] || fail "Fichiers d'IXIN OS introuvables dans la version $tag."
    want="$(curl -fsSL --retry 5 "$sha_url" | cut -d ' ' -f 1)"
    ISO="$dir/$(basename "$sha_url" .sha256)"
    if [[ -f "$ISO" ]]; then
        say "ISO déjà téléchargée, vérification…" >&2
        [[ "$(sha "$ISO")" == "$want" ]] && return 0
        rm -f "$ISO"
    fi
    free=$(( $(df -Pk "$dir" | tail -n 1 | tr -s ' ' | cut -d ' ' -f 4) / 1024 / 1024 ))
    (( free >= 8 )) || fail "Il faut 8 Go libres dans $dir (libres : $free Go)."
    # Morceaux ajoutés un à un ; un téléchargement interrompu reprend où il en était
    local work="$ISO.telechargement" try ok
    mkdir -p "$work"; touch "$work/faits"
    for url in $urls; do
        name="$(basename "$url")"
        grep -qx "$name" "$work/faits" && continue
        say "Téléchargement de $name" >&2
        ok=0
        for try in 1 2 3 4 5 6 7 8 9 10; do
            if curl -fL --retry 5 --connect-timeout 30 --speed-limit 1024 --speed-time 60 -C - --progress-bar -o "$work/$name" "$url"; then ok=1; break; fi
            echo "Connexion interrompue, nouvel essai ($try/10)…" >&2; sleep 5
        done
        (( ok )) || fail "Téléchargement interrompu. Relancez la même commande : il reprendra où il s'est arrêté."
        cat "$work/$name" >> "$work/iso"
        echo "$name" >> "$work/faits"
        rm -f "$work/$name"
    done
    say "Vérification…" >&2
    if [[ "$(sha "$work/iso")" != "$want" ]]; then rm -rf "$work"; fail "Le fichier téléchargé est abîmé. Relancez la commande."; fi
    mv "$work/iso" "$ISO"; rm -rf "$work"
    say "IXIN OS $tag : $ISO" >&2
}

# Clés USB : « périphérique|taille en octets|nom »
cles() {
    if (( MAC )); then
        local d info size
        for d in $(diskutil list external physical 2>/dev/null | sed -n 's|^/dev/\(disk[0-9]*\) .*|\1|p'); do
            info="$(diskutil info "$d")"
            size="$(sed -n 's/.*Disk Size:.*(\([0-9]*\) Bytes).*/\1/p' <<<"$info" | head -n 1)"
            echo "/dev/$d|${size:-0}|$(sed -n 's/.*Media Name: *//p' <<<"$info" | head -n 1)"
        done
    else
        local systeme
        # Disques qui portent le système en cours (même à travers LVM ou un chiffrement)
        systeme=" $(for m in / /boot /boot/efi /home; do findmnt -nvo SOURCE "$m" 2>/dev/null; done | sort -u |
                    while read -r s; do [[ -b "$s" ]] && lsblk -nsro NAME,TYPE "$s"; done | grep ' disk$' | cut -d ' ' -f 1 | sort -u | tr '\n' ' ' || true)"
        lsblk -bdnrpo NAME,SIZE,TRAN,RM,TYPE | while read -r name size tran rm type; do
            [[ -z "$type" ]] && { type="$rm"; rm="$tran"; tran=""; }      # TRAN vide
            [[ "$type" == disk && ( "$tran" == usb || "$rm" == 1 ) ]] || continue
            [[ "$systeme" == *" ${name##*/} "* ]] && continue
            echo "$name|$size|$(lsblk -dno VENDOR,MODEL "$name" | tr -s ' ')"
        done
    fi
}

ecrire() {
    local iso="$1" liste=() l d s n i rep taille
    while true; do
        liste=()
        while IFS='|' read -r d s n; do
            [[ -n "$d" ]] && (( s >= 6000000000 && s <= 322122547200 )) && liste+=("$d|$s|$n")
        done <<<"$(cles)"
        (( ${#liste[@]} )) && break
        read -r -p "Aucune clé USB de 8 Go ou plus n'est branchée. Branchez-la, puis appuyez sur Entrée (Ctrl + C pour quitter)… " rep
        sleep 3
    done
    echo; echo "Clés USB trouvées :"
    i=1; for l in "${liste[@]}"; do IFS='|' read -r d s n <<<"$l"; echo "  $i) $n — $(( s / 1000000000 )) Go ($d)"; i=$(( i + 1 )); done
    read -r -p "Numéro de la clé à utiliser : " rep
    [[ "$rep" =~ ^[0-9]+$ ]] && (( rep >= 1 && rep <= ${#liste[@]} )) || fail "Numéro inconnu."
    IFS='|' read -r d s n <<<"${liste[$(( rep - 1 ))]}"
    echo; echo "TOUT le contenu de « $n » ($(( s / 1000000000 )) Go, $d) va être effacé définitivement."
    read -r -p "Tapez OUI pour continuer : " rep
    [[ "$rep" == OUI || "$rep" == oui ]] || fail "Annulé : rien n'a été modifié."
    say "Copie sur la clé USB (5 à 20 minutes ; votre mot de passe peut être demandé)…"
    if (( MAC )); then
        diskutil unmountDisk "$d" >/dev/null
        sudo dd if="$iso" of="/dev/r${d#/dev/}" bs=4m
        sync; taille=$(stat -f %z "$iso")
        say "Vérification…"
        sudo cmp -n "$taille" "$iso" "$d" || fail "La clé USB est défectueuse : utilisez-en une autre."
        diskutil eject "$d" >/dev/null || true
    else
        for l in $(lsblk -nrpo MOUNTPOINT "$d" | grep . || true); do sudo umount "$(printf '%b' "$l")" || true; done
        sudo dd if="$iso" of="$d" bs=4M status=progress oflag=direct conv=fsync
        taille=$(stat -c %s "$iso")
        say "Vérification…"
        sudo sh -c 'echo 1 > /proc/sys/vm/drop_caches' 2>/dev/null || true
        sudo cmp -n "$taille" "$iso" "$d" || fail "La clé USB est défectueuse : utilisez-en une autre."
    fi
    say "La clé USB est prête."
    cat <<'TXT'

Pour installer IXIN OS : laissez la clé branchée sur le PC, redémarrez-le en appuyant plusieurs fois dès
l'allumage sur la touche de son menu de démarrage (F12 Acer / Dell / Lenovo, F9 HP, F8 ou Échap ASUS,
F11 MSI, touche Option sur un Mac Intel), puis choisissez la clé USB.
Guide pas à pas : https://hashcat-max.github.io/IXIN-GROUP/guides/cle-usb.html
TXT
}

command -v curl >/dev/null || fail "curl est nécessaire."
case "${1:-}" in
    "")    telecharger; ecrire "$ISO" ;;
    --iso) telecharger; echo "$ISO" ;;
    -*)    sed -n '2,13p' "$0" | sed 's/^#  \{0,1\}//' ;;
    *)     [[ -f "$1" ]] || fail "Fichier introuvable : $1"
           ecrire "$1" ;;
esac

#!/usr/bin/env python3
"""IXIN OS — essai d'installation automatique dans un PC virtuel (QEMU).

Fait ce que ferait une personne : démarre la clé USB ou le DVD, attend le bureau, clique sur
« Installer IXIN OS », répond aux questions de l'installeur, redémarre sur le disque, tape la
phrase secrète, ouvre la session. Le type de PC est au choix (firmware, disque, âge du processeur) :

    tests/installation.py --iso ixin-os.iso --firmware uefi --disque nvme --chiffrer
    tests/installation.py --iso ixin-os.iso --firmware bios --pc ancien --disque ide
    tests/installation.py --iso ixin-os.iso --firmware uefi32 --essai live

L'écran est lu par reconnaissance de texte (tesseract) ; l'agent QEMU du système (qemu-guest-agent,
présent dans IXIN OS) sert à vérifier l'état du système de l'intérieur. Captures d'écran et
compte rendu dans --sortie.
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import time
import unicodedata

USER = "ixin"
# Lettres placées au même endroit sur les claviers français et américain
PASSWORD = "ixinixin"


class Echec(Exception):
    pass


def simple(text):
    """Minuscules sans accents, pour comparer avec ce que lit tesseract."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if not unicodedata.combining(c))


class Machine:
    def __init__(self, args, out):
        self.a, self.out = args, out
        self.proc = self.qmp = self.qmpf = None
        self.shots = 0
        self.disk = os.path.join(args.travail, "disque.qcow2")
        self.vars = os.path.join(args.travail, "uefi-vars.fd")
        self.t0 = time.time()

    def log(self, msg):
        line = f"[{time.time() - self.t0:6.0f} s] {msg}"
        print(line, flush=True)
        with open(os.path.join(self.out, "journal.txt"), "a", encoding="utf-8") as f:
            f.write(line + "\n")

    # ── PC virtuel ──────────────────────────────────────────────────────────
    def firmware(self):
        if self.a.firmware == "bios":
            return []
        if self.a.firmware == "uefi32":
            pairs = [("/usr/share/OVMF/OVMF32_CODE_4M.fd", "/usr/share/OVMF/OVMF32_VARS_4M.fd"),
                     ("/usr/share/OVMF/OVMF32_CODE_4M.secboot.fd", "/usr/share/OVMF/OVMF32_VARS_4M.fd"),
                     ("/usr/share/edk2/ia32/OVMF_CODE.4m.fd", "/usr/share/edk2/ia32/OVMF_VARS.4m.fd")]
        else:
            pairs = [("/usr/share/OVMF/OVMF_CODE_4M.fd", "/usr/share/OVMF/OVMF_VARS_4M.fd"),
                     ("/usr/share/edk2/x64/OVMF_CODE.4m.fd", "/usr/share/edk2/x64/OVMF_VARS.4m.fd")]
        for code, variables in pairs:
            if os.path.exists(code) and os.path.exists(variables):
                if not os.path.exists(self.vars):
                    shutil.copy(variables, self.vars)
                    os.chmod(self.vars, 0o644)
                extra = ["-global", "driver=cfi.pflash01,property=secure,value=on"] if "secboot" in code else []
                return extra + ["-drive", f"if=pflash,format=raw,readonly=on,file={code}",
                                "-drive", f"if=pflash,format=raw,file={self.vars}"]
        raise Echec("firmware UEFI introuvable (paquets ovmf / ovmf-ia32)")

    def start(self, media=True, order=True):
        """order=False : ordre de démarrage du firmware virtuel respecté (entrées ajoutées par le système)."""
        a = self.a
        if not os.path.exists(self.disk):
            subprocess.run(["qemu-img", "create", "-q", "-f", "qcow2", self.disk, "64G"], check=True)
        kvm = os.access("/dev/kvm", os.W_OK)
        old = a.pc == "ancien"
        machine = "pc" if old else "q35"
        if a.firmware == "uefi32":
            machine += ",smm=on"
        # « ancien » : processeur 64 bits de 2007 (Core 2), carte mère i440FX, carte réseau e1000
        cpu = ("Conroe" if old else "host") if kvm else ("Conroe" if old else "max")
        cmd = ["qemu-system-x86_64", "-machine", machine, "-accel", "kvm" if kvm else "tcg", "-cpu", cpu,
               "-smp", str(a.processeurs), "-m", str(a.memoire), "-display", "none",
               "-vga", "std", "-rtc", "base=utc",
               "-qmp", f"unix:{a.travail}/qmp.sock,server,nowait",
               "-serial", f"file:{self.out}/serie.txt",
               "-device", "virtio-serial-pci",
               "-chardev", f"socket,path={a.travail}/agent.sock,server=on,wait=off,id=agent",
               "-device", "virtserialport,chardev=agent,name=org.qemu.guest_agent.0",
               "-nic", "user,model=" + ("e1000" if old else "virtio-net-pci")]
        cmd += self.firmware()
        cmd += ["-device", "piix3-usb-uhci,id=usb" if old else "qemu-xhci,id=usb"]
        if old:
            cmd += ["-device", "usb-ehci,id=ehci"]
        cmd += ["-device", "usb-tablet,bus=usb.0"]
        drive = f"file={self.disk},if=none,id=hd,format=qcow2,cache=unsafe,discard=unmap"
        dev = {"nvme": "nvme,serial=ixin,drive=hd", "sata": "ide-hd,bus=ide.0,drive=hd", "ide": "ide-hd,bus=ide.0,drive=hd",
               "virtio": "virtio-blk-pci,drive=hd", "scsi": "scsi-hd,drive=hd",
               "emmc": "sd-card,drive=hd"}[a.disque]
        if a.disque == "scsi":
            cmd += ["-device", "virtio-scsi-pci"]
        if a.disque == "emmc":
            cmd += ["-device", "sdhci-pci"]
        boot = "" if a.disque == "emmc" or not order else ",bootindex=2"
        cmd += ["-drive", drive, "-device", dev + boot]
        if media:
            cmd += ["-drive", f"file={a.iso},if=none,id=cle,format=raw,media={'cdrom' if a.support == 'dvd' else 'disk'},readonly=on"]
            if a.support == "dvd":
                cmd += ["-device", "ide-cd,bus=ide.1,drive=cle" + (",bootindex=1" if order else "")]
            else:
                cmd += ["-device", f"usb-storage,drive=cle,bootindex=1,removable=on,bus={'ehci' if old else 'usb'}.0"]
        self.log("PC virtuel : " + " ".join(cmd))
        err = open(os.path.join(self.out, "qemu.txt"), "a")
        self.proc = subprocess.Popen(cmd, stdout=err, stderr=err)
        for _ in range(100):
            try:
                s = socket.socket(socket.AF_UNIX)
                s.connect(f"{a.travail}/qmp.sock")
                break
            except OSError:
                if self.proc.poll() is not None:
                    raise Echec("QEMU s'est arrêté : " + open(err.name).read()[-800:])
                time.sleep(0.2)
        else:
            raise Echec("QEMU ne répond pas")
        self.qmp, self.qmpf = s, s.makefile()
        self.qmpf.readline()
        self.cmd("qmp_capabilities")

    def cmd(self, name, **args):
        self.qmp.sendall((json.dumps({"execute": name, "arguments": args}) + "\n").encode())
        while True:
            line = self.qmpf.readline()
            if not line:
                raise Echec("QEMU s'est arrêté")
            r = json.loads(line)
            if "return" in r:
                return r["return"]
            if "error" in r:
                raise Echec(f"QMP {name} : {r['error']}")

    def stop(self):
        if self.proc and self.proc.poll() is None:
            try:
                self.cmd("quit")
            except (Echec, OSError):
                pass
            try:
                self.proc.wait(20)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        for f in ("qmp.sock", "agent.sock"):
            if os.path.exists(f"{self.a.travail}/{f}"):
                os.unlink(f"{self.a.travail}/{f}")

    # ── écran, clavier, souris ─────────────────────────────────────────────────
    def screen(self, name=None):
        path = os.path.join(self.a.travail, "ecran.png")
        self.cmd("screendump", filename=path, format="png")
        if name:
            self.shots += 1
            shutil.copy(path, os.path.join(self.out, f"{self.shots:02d}-{name}.png"))
        return path

    def words(self):
        """Lignes de texte à l'écran : (texte, [(mot, x, y, l, h)]). Lu à l'endroit puis en négatif agrandi."""
        path = self.screen()
        big = os.path.join(self.a.travail, "lecture.png")
        lines = []
        for opts in (["-colorspace", "Gray", "-resize", "200%"],
                     ["-colorspace", "Gray", "-resize", "200%", "-negate"]):
            subprocess.run(["convert", path, *opts, big], check=True)
            tsv = subprocess.run(["tesseract", big, "-", "-l", "fra", "--psm", "11", "tsv"],
                                 capture_output=True, text=True).stdout
            found = {}
            for row in tsv.splitlines()[1:]:
                c = row.split("\t")
                if len(c) < 12 or not c[11].strip():
                    continue
                found.setdefault(tuple(c[1:5]), []).append(
                    (c[11].strip(), int(c[6]) // 2, int(c[7]) // 2, int(c[8]) // 2, int(c[9]) // 2))
            lines += [(" ".join(w[0] for w in ws), ws) for ws in found.values()]
        return lines

    def find(self, pattern, lines=None, low=False):
        """Centre du texte qui correspond à l'expression (sans accents, minuscules), ou None.
        low : le plus bas de l'écran (boutons), et non le premier trouvé (menu de gauche)."""
        best = None
        for text, ws in (lines if lines is not None else self.words()):
            s = simple(text)
            m = re.search(pattern, s)
            if not m:
                continue
            pos, hit = 0, []
            for w in ws:
                end = pos + len(simple(w[0]))
                if end > m.start() and pos < m.end():
                    hit.append(w)
                pos = end + 1
            x0, y0 = min(w[1] for w in hit), min(w[2] for w in hit)
            x1, y1 = max(w[1] + w[3] for w in hit), max(w[2] + w[4] for w in hit)
            hit = (x0 + x1) // 2, (y0 + y1) // 2, x0, y0
            if not low:
                return hit
            if best is None or hit[1] > best[1]:
                best = hit
        return best

    def wait_text(self, pattern, seconds, what, low=False):
        end = time.time() + seconds
        while time.time() < end:
            hit = self.find(pattern, low=low)
            if hit:
                return hit
            time.sleep(2)
        self.screen("echec")
        with open(os.path.join(self.out, "texte-ecran.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(t for t, _ in self.words()))
        raise Echec(f"{what} : texte « {pattern} » absent de l'écran après {seconds} s")

    def size(self):
        o = subprocess.run(["identify", "-format", "%w %h", self.screen()], capture_output=True, text=True).stdout
        return [int(v) for v in o.split()]

    def click(self, x, y, double=False):
        w, h = self.size()
        ev = [{"type": "abs", "data": {"axis": "x", "value": int(x * 32767 / w)}},
              {"type": "abs", "data": {"axis": "y", "value": int(y * 32767 / h)}}]
        self.cmd("input-send-event", events=ev)
        time.sleep(0.4)
        for _ in range(2 if double else 1):
            for down in (True, False):
                self.cmd("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": "left"}}])
                time.sleep(0.08)
        # Pointeur rangé sur le bord droit : il cacherait le texte à lire ensuite
        time.sleep(0.3)
        self.cmd("input-send-event", events=[{"type": "abs", "data": {"axis": "x", "value": 32700}},
                                             {"type": "abs", "data": {"axis": "y", "value": 16000}}])
        time.sleep(0.4)

    def click_text(self, pattern, seconds, what, low=False):
        x, y, *_ = self.wait_text(pattern, seconds, what, low)
        self.log(f"clic : {what}")
        self.click(x, y)

    def keys(self, *keys):
        self.cmd("send-key", keys=[{"type": "qcode", "data": k} for k in keys])
        time.sleep(0.15)

    def type(self, text):
        for c in text:
            self.keys(c)

    # ── de l'intérieur (agent QEMU) ────────────────────────────────────────────
    def agent(self, name, timeout=5, **args):
        s = socket.socket(socket.AF_UNIX)
        s.settimeout(timeout)
        try:
            s.connect(f"{self.a.travail}/agent.sock")
            token = int(time.time() * 1000) % 1000000000
            s.sendall(b"\xff" + (json.dumps({"execute": "guest-sync-delimited", "arguments": {"id": token}}) + "\n").encode())
            buf = b""
            while str(token).encode() not in buf or not buf.endswith(b"\n"):
                d = s.recv(65536)
                if not d:
                    return None
                buf += d
            s.sendall((json.dumps({"execute": name, "arguments": args}) + "\n").encode())
            buf = b""
            while not buf.endswith(b"\n"):
                d = s.recv(65536)
                if not d:
                    return None
                buf += d
            return json.loads(buf)
        except (OSError, ValueError):
            return None
        finally:
            s.close()

    def sh(self, script, seconds=60):
        """Commande lancée en root dans le système : (code, sortie)."""
        r = self.agent("guest-exec", timeout=15, path="/bin/bash",
                       **{"arg": ["-c", script], "capture-output": True})
        if not r or "return" not in r:
            return None, f"agent : {r}"
        pid, end = r["return"]["pid"], time.time() + seconds
        while time.time() < end:
            st = self.agent("guest-exec-status", timeout=15, pid=pid)
            if st and st.get("return", {}).get("exited"):
                v = st["return"]
                text = b"".join(base64.b64decode(v.get(k, "")) for k in ("out-data", "err-data"))
                return v.get("exitcode", -1), text.decode("utf-8", "replace").strip()
            time.sleep(1)
        return None, "délai dépassé"

    def wait_agent(self, seconds, what, each=None):
        end, last = time.time() + seconds, time.time()
        while time.time() < end:
            if self.agent("guest-ping"):
                return
            if self.proc.poll() is not None:
                raise Echec("QEMU s'est arrêté")
            if each and time.time() - last > 20:
                each()
                last = time.time()
            time.sleep(2)
        self.screen("echec")
        raise Echec(f"{what} : pas de réponse du système après {seconds} s")

    def wait_sh(self, script, seconds, what):
        end = time.time() + seconds
        out = ""
        while time.time() < end:
            code, out = self.sh(script)
            if code == 0:
                return out
            time.sleep(3)
        self.screen("echec")
        raise Echec(f"{what} (après {seconds} s) : {out}")

    def report(self, name):
        """État du système : services en échec, erreurs du noyau, espace, versions."""
        _, text = self.sh("""
            cat /etc/os-release | head -3; uname -r; cat /proc/cmdline
            echo "--- firmware"; if [ -d /sys/firmware/efi ]; then echo "UEFI $(cat /sys/firmware/efi/fw_platform_size) bits"; else echo BIOS; fi
            echo "--- services en échec"; systemctl --failed --no-legend --plain
            echo "--- disques"; lsblk -o NAME,SIZE,FSTYPE,LABEL,MOUNTPOINTS; df -h / /boot 2>/dev/null
            echo "--- mémoire"; free -m
            echo "--- erreurs"; journalctl -b -p 3 --no-pager -q | tail -40
            echo "--- démarrage"; systemd-analyze 2>&1 | head -3""", 90)
        with open(os.path.join(self.out, f"etat-{name}.txt"), "w", encoding="utf-8") as f:
            f.write(text + "\n")
        return text

    # ── étapes ────────────────────────────────────────────────────────────────
    def live(self):
        self.log("démarrage du support d'installation")
        if self.a.essai == "ram":
            # Deuxième entrée du menu : « Live chargé en RAM »
            self.wait_text(r"memtest|test de la memoire|live charge", 90, "menu de démarrage")
            self.screen("menu")
            self.keys("down")
            self.keys("ret")
        else:
            time.sleep(6)
            self.screen("menu")
        self.wait_agent(900, "démarrage du système live")
        self.log("système live démarré, attente du bureau")
        self.wait_sh("pgrep -x plasmashell", 420, "bureau du système live absent")
        self.wait_text(r"installer ixin os|bienvenue", 240, "Centre IXIN (accueil)")
        time.sleep(5)
        self.screen("bureau-live")
        self.report("live")
        if self.a.essai == "ram":
            code, _ = self.sh("findmnt /run/archiso/bootmnt")
            self.log("support d'installation " + ("encore monté" if code == 0 else "libéré (clé retirable)"))

    def next(self):
        self.click_text(r"^\W*su.{2,3}ant\W*$", 60, "Suivant")
        time.sleep(2)

    def install(self, choice=None):
        """choice : texte attendu à l'étape Partitions quand le choix est déjà fait (installation depuis Windows)."""
        if choice is None:
            self.click_text(r"installer ixin os sur ce pc", 120, "« Installer IXIN OS sur ce PC »")
        self.wait_sh("pgrep -x calamares", 60, "l'installeur ne se lance pas")
        self.wait_text(r"bienvenue dans|bienvenue", 90, "page d'accueil de l'installeur")
        self.wait_text(r"^\W*suivant\W*$", 120, "installeur prêt")
        self.screen("installeur-accueil")
        self.next()
        self.wait_text(r"region|fuseau|zone", 60, "page Emplacement")
        self.screen("installeur-emplacement")
        self.next()
        self.wait_text(r"clavier", 60, "page Clavier")
        self.screen("installeur-clavier")
        self.next()
        if choice is None:
            self.click_text(r"effacer le disque", 120, "« Effacer le disque »")
        else:
            self.wait_text(choice, 120, "espace préparé présélectionné")
        time.sleep(3)
        if self.a.chiffrer:
            x, y, x0, _ = self.wait_text(r"chiffrer le systeme", 30, "case « Chiffrer le système »")
            self.click(x, y)
            time.sleep(1)
            self.screen("installeur-chiffrement")
            # La phrase secrète et sa confirmation : champs qui suivent la case
            self.keys("tab")
            self.type(PASSWORD)
            self.keys("tab")
            self.type(PASSWORD)
            time.sleep(1)
        self.screen("installeur-partitions")
        self.next()
        self.wait_text(r"votre nom|quel est votre", 60, "page Utilisateurs")
        x, y, x0, y0 = self.wait_text(r"quel est votre nom", 30, "champ « nom »")
        self.click(x0 + 60, y + 34)
        self.type(USER)
        for _ in range(3):       # identifiant, nom du PC, mot de passe
            self.keys("tab")
        self.type(PASSWORD)
        self.keys("tab")
        self.type(PASSWORD)
        time.sleep(1)
        self.screen("installeur-utilisateur")
        self.next()
        self.wait_text(r"apercu de ce qui va", 60, "page Résumé")
        self.screen("installeur-resume")
        self.click_text(r"^\W*\w?\W*installer\W*$", 60, "Installer", low=True)
        self.click_text(r"installer maintenant", 30, "« Installer maintenant »", low=True)
        self.log("installation en cours")
        end = time.time() + 3600
        shot = time.time() + 120
        while time.time() < end:
            lines = self.words()
            if self.find(r"echec de l.installation|installation a echoue|installation arretee", lines):
                self.screen("echec-installation")
                self.save_log()
                raise Echec("l'installeur signale une erreur : " + " / ".join(t for t, _ in lines)[:600])
            if self.find(r"tout est termine|installation terminee|redemarrer maintenant", lines):
                break
            if shot and time.time() > shot:
                self.screen("installation-en-cours")
                shot = None
            time.sleep(5)
        else:
            self.screen("echec")
            self.save_log()
            raise Echec("installation toujours pas terminée après une heure")
        self.screen("installation-terminee")
        self.save_log()
        self.log("installation terminée")
        self.sh("sync")

    def save_log(self):
        _, text = self.sh("cat $(ls -t /root/.cache/calamares/session.log /home/liveuser/.cache/calamares/session.log 2>/dev/null | head -1) | tail -c 400000 | grep -v '^$' | tail -3000", 60)
        with open(os.path.join(self.out, "installeur.log"), "w", encoding="utf-8") as f:
            f.write(text)

    def installed(self, name="installe"):
        self.log("démarrage du système installé (support retiré)")
        time.sleep(5)
        self.screen("demarrage-" + name)
        state = {"n": 0}

        def unlock():
            if self.a.chiffrer:
                state["n"] += 1
                self.screen(f"phrase-secrete-{state['n']}")
                self.type(PASSWORD)
                self.keys("ret")
        self.wait_agent(600, "démarrage du système installé", unlock)
        self.wait_sh("pgrep -f sddm-greeter || pgrep -x plasmashell", 240, "écran de connexion absent")
        time.sleep(12)
        self.screen("connexion-" + name)
        for _ in range(3):
            self.type(PASSWORD)
            self.keys("ret")
            try:
                self.wait_sh(f"pgrep -u {USER} -x plasmashell", 60, "ouverture de session")
                break
            except Echec:
                continue
        self.wait_sh(f"pgrep -u {USER} -x plasmashell", 60, "la session ne s'ouvre pas")
        time.sleep(25)
        self.screen("bureau-" + name)
        text = self.report(name)
        self.log("session ouverte sur le système installé")
        return text

    def checks(self):
        """Ce qui doit être vrai sur un IXIN OS installé."""
        bad = []
        tests = {
            "pas de reste du live": "! test -e /usr/local/bin/ixin-install && ! id liveuser 2>/dev/null",
            "réseau": "for i in $(seq 20); do getent hosts archlinux.org && exit 0; sleep 2; done; exit 1",
            "pare-feu actif": "ufw status | grep -qi 'status: active\\|actif'",
            "trousseau pacman": "pacman-key --list-keys >/dev/null",
            "mises à jour IXIN programmées": "systemctl is-enabled ixin-update.timer",
            "aucun service en échec": "test -z \"$(systemctl --failed --no-legend --plain)\"",
            "programme de démarrage": "test -s /boot/grub/grub.cfg && ls /boot/vmlinuz-* /boot/initramfs-*.img",
        }
        if self.a.chiffrer:
            tests["système chiffré (LUKS2)"] = "lsblk -no FSTYPE | grep -q crypto_LUKS"
        for what, script in tests.items():
            code, out = self.sh(script, 90)
            self.log(f"{'OK   ' if code == 0 else 'ÉCHEC'} {what}" + ("" if code == 0 else f" : {out[-300:]}"))
            if code != 0:
                bad.append(what)
        return bad

    def update(self):
        self.log("mise à jour complète du système installé (IXIN Update)")
        code, out = self.sh("ixin-update check; ixin-update apply 2>&1 | tail -60", 2400)
        with open(os.path.join(self.out, "mise-a-jour.txt"), "w", encoding="utf-8") as f:
            f.write(out)
        code2, rest = self.sh("pacman -Qu | grep -v ignored | head -20; pacman -Dk 2>&1 | tail -5", 120)
        self.log(f"mise à jour : code {code} ; restant : {rest[:300]}")
        if code != 0:
            raise Echec("IXIN Update a échoué : " + out[-500:])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--iso", required=True)
    p.add_argument("--firmware", choices=["uefi", "uefi32", "bios"], default="uefi")
    p.add_argument("--pc", choices=["recent", "ancien"], default="recent")
    p.add_argument("--disque", choices=["nvme", "sata", "ide", "virtio", "scsi", "emmc"], default="sata")
    p.add_argument("--support", choices=["usb", "dvd"], default="usb")
    p.add_argument("--essai", choices=["installation", "live", "ram"], default="installation",
                   help="installation complète ; live : jusqu'au bureau ; ram : installation depuis « Live chargé en RAM »")
    p.add_argument("--chiffrer", action="store_true")
    p.add_argument("--mise-a-jour", action="store_true", help="met à jour le système installé puis redémarre")
    p.add_argument("--memoire", type=int, default=6144)
    p.add_argument("--processeurs", type=int, default=4)
    p.add_argument("--sortie", default="resultat")
    p.add_argument("--travail", default=None)
    a = p.parse_args()
    a.sortie = os.path.abspath(a.sortie)
    a.travail = os.path.abspath(a.travail or a.sortie + "-travail")
    a.iso = os.path.abspath(a.iso)
    for d in (a.sortie, a.travail):
        os.makedirs(d, exist_ok=True)
    for f in glob.glob(a.travail + "/*"):
        os.unlink(f)
    m = Machine(a, a.sortie)
    try:
        m.start()
        m.live()
        if a.essai != "live":
            m.install()
            m.stop()
            m.start(media=False)
            m.installed()
            bad = m.checks()
            if a.mise_a_jour:
                m.update()
                m.stop()
                m.start(media=False)
                m.installed("mis-a-jour")
                bad += [b + " (après mise à jour)" for b in m.checks()]
            if bad:
                raise Echec("vérifications en échec : " + ", ".join(bad))
        m.log("RÉUSSI")
        return 0
    except Echec as e:
        m.log(f"ÉCHEC : {e}")
        try:
            m.screen("dernier-ecran")
            m.report("echec")
        except (Echec, OSError, ValueError):
            pass
        return 1
    finally:
        m.stop()


if __name__ == "__main__":
    sys.exit(main())

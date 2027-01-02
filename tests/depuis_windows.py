#!/usr/bin/env python3
"""IXIN OS — essai de l'installation « sans clé USB » (IXIN OS Setup) sur un PC Windows simulé.

Le disque virtuel reçoit la disposition laissée par IXIN OS Setup : partition EFI de Windows, « Windows »
(NTFS, avec des fichiers témoins), IXIN-SETUP (exFAT, avec l'ISO et le vrai chargeur), espace libre. Puis :

  menu      « Annuler l'installation et revenir à Windows » dans le menu de démarrage
  bureau    le même choix depuis le bureau, après une installation interrompue
  complet   installation à côté de Windows, ménage au premier démarrage, retour sur Windows

À chaque fois, Windows et ses fichiers doivent être intacts.

    tests/depuis_windows.py --iso ixin-os.iso --chargeur grubx64.efi --windows faux-windows.efi --essai menu
"""
import argparse
import functools
import http.server
import os
import shutil
import sys
import threading
import time

from installation import PASSWORD, Echec, Machine

ESP_SETUP = "/esp/EFI/IXIN-SETUP"

PREPARER = r"""
set -ex
D=/dev/nvme0n1
sgdisk -Z $D
sgdisk -n1:0:+100M -t1:ef00 -c1:"EFI system partition" -n2:0:+16M -t2:0c01 -n3:0:+12G -t3:0700 -c3:"Basic data partition" \
       -n4:0:+6G -t4:0700 -c4:IXIN-SETUP $D
partprobe $D; udevadm settle; sleep 1
mkfs.fat -F32 -n SYSTEM ${D}p1; mkfs.ntfs -f -Q -L Windows ${D}p3; mkfs.exfat -L IXIN-SETUP ${D}p4
mkdir -p /esp /win /setup
mount ${D}p1 /esp; mount ${D}p3 /win; mount ${D}p4 /setup
mkdir -p /esp/EFI/Microsoft/Boot /esp/EFI/Boot %(setup)s /win/Windows /win/Users/Moi
H=http://10.0.2.2:%(port)d
curl -fsS -o /esp/EFI/Microsoft/Boot/bootmgfw.efi $H/windows.efi
cp /esp/EFI/Microsoft/Boot/bootmgfw.efi /esp/EFI/Boot/bootx64.efi
curl -fsS -o %(setup)s/grubx64.efi $H/chargeur.efi
python3 - <<'P'
open("%(setup)s/grubenv", "w").write("# GRUB Environment Block\n".ljust(1024, "#"))
open("%(setup)s/options.cfg", "w").write('set ixin_options="ixin.esp=%%s"\n' %%
    __import__("subprocess").check_output(["blkid", "-s", "PARTUUID", "-o", "value", "/dev/nvme0n1p1"], text=True).strip())
P
head -c 50000000 /dev/urandom > /win/Users/Moi/photo.jpg
sha256sum /win/Users/Moi/photo.jpg | cut -d' ' -f1 > /win/Users/Moi/photo.sha
curl -fsS -o /setup/ixin-os.iso $H/ixin-os.iso
sync; umount /esp /win /setup
efibootmgr -q -c -d $D -p 1 -L "Windows Boot Manager" -l '\EFI\Microsoft\Boot\bootmgfw.efi'
efibootmgr -q -c -d $D -p 1 -L "IXIN OS Setup" -l '\EFI\IXIN-SETUP\grubx64.efi'
n() { efibootmgr | sed -nE "s/^Boot([0-9A-F]{4})\*? $1.*/\1/p" | head -n1; }
efibootmgr -q -o "$(n 'Windows Boot Manager'),$(n 'IXIN OS Setup')"
efibootmgr -q -n "$(n 'IXIN OS Setup')"
sgdisk -p $D | sed -n '/^Number/,$p'; efibootmgr
"""

# Windows intact : partition à sa place, fichier témoin inchangé, chargeur de Windows présent
VERIFIER_WINDOWS = r"""
set -e
P=$(blkid -L Windows); mkdir -p /v; mount -o ro "$P" /v
trap 'umount /v' EXIT
test "$(sha256sum /v/Users/Moi/photo.jpg | cut -d' ' -f1)" = "$(cat /v/Users/Moi/photo.sha)"
"""


class Pc(Machine):
    def serve(self):
        """Fichiers donnés au PC virtuel par le réseau."""
        d = os.path.join(self.a.travail, "http")
        os.makedirs(d, exist_ok=True)
        for src, name in ((self.a.iso, "ixin-os.iso"), (self.a.chargeur, "chargeur.efi"), (self.a.windows, "windows.efi")):
            os.symlink(os.path.abspath(src), os.path.join(d, name))
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=d)
        handler.log_message = lambda *a: None
        srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        return srv.server_address[1]

    def prepare(self):
        port = self.serve()
        self.start(order=False)     # disque vide : le firmware passe au DVD
        self.wait_agent(600, "démarrage du système live")
        self.log("création du PC Windows simulé")
        code, out = self.sh(PREPARER % {"setup": ESP_SETUP, "port": port}, 600)
        self.write("preparation.txt", out)
        if code != 0:
            raise Echec("préparation du PC simulé : " + out[-600:])
        self.sh("sync")
        self.stop()

    def write(self, name, text):
        with open(os.path.join(self.out, name), "w", encoding="utf-8") as f:
            f.write(text)

    def menu(self, entry):
        """Menu d'IXIN OS Setup, puis l'entrée numéro « entry » (0 : installer)."""
        self.start(media=False, order=False)
        self.wait_text(r"installer ixin os", 90, "menu IXIN OS Setup")
        self.screen("menu-ixin-os-setup")
        for _ in range(entry):
            self.keys("down")
        self.keys("ret")

    def windows(self, seconds=90):
        self.wait_text(r"faux windows", seconds, "retour sur Windows")
        self.screen("retour-windows")
        self.log("le PC est revenu sur Windows")

    def inspect(self, what, script):
        """Regarde le disque depuis un système live à part (support d'installation rebranché)."""
        self.stop()
        self.start()
        self.wait_agent(600, "démarrage du système live")
        code, out = self.sh("set -x\n" + script, 120)
        self.write(f"verification-{what}.txt", out)
        code2, out2 = self.sh(VERIFIER_WINDOWS, 120)
        if code2 != 0:
            raise Echec("les fichiers de Windows ont changé : " + out2[-300:])
        self.log("fichiers de Windows intacts")
        if code != 0:
            raise Echec(f"{what} : " + out[-600:])

    def live_from_menu(self):
        self.menu(0)
        self.wait_agent(600, "démarrage du système live depuis IXIN-SETUP")
        self.wait_text(r"installer ixin os a cote de windows|lancer l.installation", 420, "fenêtre d'accueil")
        time.sleep(4)
        self.screen("accueil-depuis-windows")

    # ── essais ───────────────────────────────────────────────────────────────
    DEMANDE = ("mkdir -p /e; mount -o ro /dev/nvme0n1p1 /e; grep -qx 'annuler=1' /e/EFI/IXIN-SETUP/grubenv; r=$?; "
               "stat -c %s /e/EFI/IXIN-SETUP/grubenv; umount /e; ")
    # IXIN OS Setup fait ensuite le reste sous Windows : rien d'autre ne doit avoir bougé
    PARTITIONS = "test \"$(lsblk -nro TYPE /dev/nvme0n1 | grep -c part)\" = 4 || r=1; "

    def essai_menu(self):
        self.menu(3)
        self.windows()
        self.inspect("annulation-menu", self.DEMANDE + self.PARTITIONS + "exit $r")

    def essai_bureau(self):
        self.live_from_menu()
        # Installation interrompue : partitions et entrée de démarrage déjà créées, système monté
        code, out = self.sh(r"""set -ex
            test -s /run/ixin-avant-installation
            sgdisk -n5:0:+1G -c5:IXIN-BOOT -n6:0:0 -c6:IXIN /dev/nvme0n1; partprobe /dev/nvme0n1 || partx -u /dev/nvme0n1; udevadm settle; sleep 1
            mkfs.ext4 -q -F /dev/nvme0n1p6; mkdir -p /tmp/calamares-root-essai; mount /dev/nvme0n1p6 /tmp/calamares-root-essai
            efibootmgr -q -c -d /dev/nvme0n1 -p 1 -L IXIN -l '\EFI\IXIN\grubx64.efi'""", 90)
        if code != 0:
            raise Echec("installation interrompue simulée : " + out[-500:])
        self.click_text(r"annuler et revenir a windows", 30, "« Annuler et revenir à Windows »", low=True)
        time.sleep(2)
        self.screen("annuler-confirmation")
        self.wait_text(r"tout redevient comme avant|annuler l.installation d.ixin os", 20, "confirmation")
        self.keys("ret")      # bouton par défaut ; sinon clic ci-dessous
        try:
            self.windows(60)
        except Echec:
            self.click_text(r"annuler et revenir a windows", 20, "confirmation", low=True)
            self.windows(120)
        self.inspect("annulation-bureau", self.DEMANDE + self.PARTITIONS +
                     "efibootmgr; efibootmgr | grep -E 'IXIN' && r=1; exit $r")

    def essai_complet(self):
        self.live_from_menu()
        self.click_text(r"lancer l.installation", 30, "« Lancer l'installation »", low=True)
        self.a.chiffrer = True
        self.install(choice=r"espace libre|remplacer une partition")
        self.stop()
        self.start(media=False, order=False)
        self.wait_text(r"windows", 90, "menu IXIN OS / Windows")
        self.screen("menu-ixin-windows")
        self.installed()
        bad = self.checks()
        self.wait_sh("! test -e /var/lib/ixin/setup-from-windows", 120, "ménage du premier démarrage")
        code, out = self.sh("lsblk -o NAME,LABEL,SIZE /dev/nvme0n1; efibootmgr; "
                            "! lsblk -nro LABEL /dev/nvme0n1 | grep -qx IXIN-SETUP && ! efibootmgr | grep -q 'IXIN OS Setup' && "
                            "test ! -e /boot/efi/EFI/IXIN-SETUP && test -s /boot/efi/EFI/Microsoft/Boot/bootmgfw.efi", 60)
        self.log(f"{'OK   ' if code == 0 else 'ÉCHEC'} partition IXIN-SETUP et son menu supprimés")
        if code != 0:
            bad.append("ménage : " + out[-500:])
        code, out = self.sh("ixin-windows --check", 30)
        self.log(f"{'OK   ' if code == 0 else 'ÉCHEC'} « Jouer sous Windows » trouve Windows")
        if code != 0:
            bad.append("ixin-windows : " + out)
        if bad:
            raise Echec("vérifications en échec : " + ", ".join(bad))
        self.agent("guest-exec", path="/bin/sh", arg=["-c", "/usr/lib/ixin/ixin-boot-windows && systemctl reboot"])
        self.windows(180)
        self.inspect("installation", "true")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--iso", required=True)
    p.add_argument("--chargeur", required=True, help="grubx64.efi de tools/build-windows-boot.sh")
    p.add_argument("--windows", required=True, help="programme EFI qui affiche « FAUX WINDOWS »")
    p.add_argument("--essai", choices=["menu", "bureau", "complet"], required=True)
    p.add_argument("--sortie", default="resultat")
    p.add_argument("--travail", default=None)
    a = p.parse_args()
    a.sortie = os.path.abspath(a.sortie)
    a.travail = os.path.abspath(a.travail or a.sortie + "-travail")
    a.iso = os.path.abspath(a.iso)
    a.firmware, a.pc, a.disque, a.support = "uefi", "recent", "nvme", "dvd"
    a.memoire, a.processeurs, a.chiffrer = 6144, 4, False
    os.makedirs(a.sortie, exist_ok=True)
    shutil.rmtree(a.travail, ignore_errors=True)
    os.makedirs(a.travail)
    m = Pc(a, a.sortie)
    try:
        m.prepare()
        getattr(m, "essai_" + a.essai)()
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

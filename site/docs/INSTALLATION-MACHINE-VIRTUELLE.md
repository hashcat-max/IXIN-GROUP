# IXIN OS dans une fenêtre (machine virtuelle) — guide pas à pas

Une **machine virtuelle** est un faux PC qui tourne dans une fenêtre de votre ordinateur. C'est idéal pour
**essayer IXIN OS sans risque** : rien n'est modifié sur votre disque ni au démarrage. C'est plus lent qu'une vraie
installation, et les jeux exigeants n'y fonctionnent pas.

Il faut **8 Go de mémoire** conseillés (4 au minimum) et **45 Go libres**.

---

## 1. Sous Windows 10 ou 11 : tout automatique

1. Téléchargez **[IXIN-OS-Setup.exe](https://github.com/hashcat-max/IXIN-GROUP/releases/latest/download/IXIN-OS-Setup.exe)** et
   ouvrez-le. « Windows a protégé votre ordinateur » ? **Informations complémentaires** → **Exécuter quand même**.
2. Choisissez **« Dans une fenêtre de Windows (machine virtuelle) »**.
3. Si c'est proposé, cliquez sur **« Activer l'accélération et redémarrer »** : le PC redémarre une fois et IXIN OS
   Setup se rouvre tout seul.
4. **« Préparer IXIN OS »**, attendez le téléchargement (5 Go), puis **« Lancer IXIN OS »**.
5. Dans la fenêtre : **« Installer IXIN OS sur ce PC »** → à l'étape Partitions, **« Effacer le disque »**. C'est le
   disque **virtuel** : vos fichiers Windows ne risquent rien.

Ensuite, IXIN OS s'ouvre depuis son icône sur le bureau. Pour tout retirer : IXIN OS Setup → **« Supprimer la machine
virtuelle »**. Détails : [guide Windows, partie 11](INSTALLATION-WINDOWS.md#11-dans-une-fenêtre-machine-virtuelle).

## 2. Sous Linux : une commande

Ubuntu, Debian, Mint, Fedora, Arch, openSUSE… Ouvrez un **terminal** et collez :

```
curl -fsSLO https://hashcat-max.github.io/IXIN-GROUP/site/ixin-os-vm.sh && bash ixin-os-vm.sh
```

Votre mot de passe est demandé une fois. Tout se fait seul, puis **IXIN OS** apparaît dans le menu des applications.
Installez-le dans la fenêtre comme à l'étape 5 ci-dessus. **Ctrl + Alt + G** libère la souris.
Supprimer : `bash ~/.local/share/ixin-os-vm/ixin-os-vm.sh --supprimer`

## 3. Avec VirtualBox (Windows, Linux, Mac Intel)

1. Installez **[VirtualBox](https://www.virtualbox.org/wiki/Downloads)** (gratuit).
2. Téléchargez l'ISO d'IXIN OS **en un seul fichier** : [voir comment](INSTALLATION-CLE-USB.md#2-télécharger-ixin-os).
3. **Nouvelle** → Nom : `IXIN OS` ; **Image ISO** : le fichier téléchargé ; Type : **Linux** ; Version :
   **Arch Linux (64-bit)**. Cochez **« Ignorer l'installation sans surveillance »**.
4. **Matériel** : **4096 Mo** ou plus, **2 processeurs** ou plus, cochez **« Activer EFI »**.
5. **Disque dur** : **60 Go**. **Terminer**.
6. **Configuration** → **Affichage** : mémoire vidéo **128 Mo**, contrôleur **VMSVGA**.
7. **Démarrer**, puis installez IXIN OS : **« Effacer le disque »** (le disque virtuel).
8. À la fin, VirtualBox redémarre sur IXIN OS. S'il revient au menu d'installation : **Périphériques** → **Lecteurs
   optiques** → **Retirer le disque**.

## 4. Avec VMware ou Hyper-V

- **VMware** : nouvelle machine → l'ISO → système **Linux, autre noyau 6.x 64 bits** → 60 Go, 4 Go de mémoire, 2
  processeurs. Options → Avancé → **UEFI**, sans Secure Boot.
- **Hyper-V** (Windows Pro) : **génération 2**, 4 Go, 60 Go, l'ISO. Avant le premier démarrage : Paramètres →
  Sécurité → **décochez « Activer le démarrage sécurisé »**.

## 5. Problèmes fréquents

| Ce qui se passe | Que faire |
|---|---|
| Très lent, ou « VT-x is disabled » / « AMD-V » | La virtualisation est désactivée : dans les paramètres du PC (BIOS / UEFI), activez **Intel Virtualization Technology**, **VT-x** ou **SVM Mode**. |
| VirtualBox affiche une tortue 🐢 en bas | Windows utilise déjà la virtualisation : préférez IXIN OS Setup (partie 1). |
| Écran noir après le menu | Redémarrez la machine et choisissez **« Mode compatibilité graphique »**. |
| « No bootable medium » | L'ISO n'est pas attachée, ou l'option EFI n'est pas cochée. |
| Mac M1 / M2 / M3 / M4 | Impossible : ces Mac ont un processeur ARM. |

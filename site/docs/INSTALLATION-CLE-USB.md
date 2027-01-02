# Installer IXIN OS avec une clé USB — guide pas à pas

Ce guide est écrit pour quelqu'un qui n'a **jamais installé de système**. Il faut compter environ
**une heure**, dont la moitié d'attente. Lisez une étape en entier avant de la faire.

> **Vous êtes sous Windows 10 ou 11 et vous voulez garder Windows ?** Il y a plus simple, sans clé USB :
> **IXIN OS Setup** (`IXIN-OS-Setup.exe`) fait tout depuis Windows — voir le
> [guide « Installer depuis Windows »](INSTALLATION-WINDOWS.md). Ce guide-ci est pour les autres cas :
> PC sans Windows, IXIN OS sur tout le disque, vieux PC (BIOS), ou PC refusé par IXIN OS Setup.
> Autre appareil (Chromebook, tablette, Mac…) : [quel guide pour moi ?](GUIDES.md)

---

## 1. Ce qu'il vous faut

| | |
|---|---|
| **Un PC** | Processeur **64 bits Intel ou AMD** (presque tous les PC depuis 2008). Pas de Mac M1/M2/M3/M4 ni de PC à processeur ARM (Snapdragon). |
| **Mémoire (RAM)** | **4 Go** minimum, 8 Go ou plus conseillés. |
| **Disque** | **40 Go** libres minimum, 80 Go conseillés pour les jeux. |
| **Une clé USB** | **8 Go** ou plus. **Tout son contenu sera effacé** : copiez ailleurs ce qu'elle contient. |
| **Une connexion Internet** | Pour télécharger IXIN OS (environ 5 Go). |
| **Un autre ordinateur ?** | Pas obligatoire : la clé peut être préparée sur le PC où IXIN OS sera installé. |

> ⚠️ **Sauvegardez vos fichiers importants** (photos, documents) sur un disque externe ou un cloud avant
> d'installer un système. L'installation ne touche que ce que vous lui indiquez, mais une erreur de clic
> est vite arrivée.

---

## 2. Télécharger IXIN OS

> **Le plus simple : sautez cette étape.** Les outils de l'étape 3 téléchargent IXIN OS, le vérifient et préparent la clé
> tout seuls. Cette partie sert si vous voulez seulement le fichier **ISO** (VirtualBox, Ventoy, Rufus…).

Une **ISO** est une « image » : un fichier unique qui contient tout le système. On ne l'ouvre pas, on la copie sur une
clé USB. Elle pèse environ 5 Go, et GitHub, qui l'héberge gratuitement, la coupe en morceaux. Pour l'obtenir en **un seul
fichier vérifié** :

- **macOS ou Linux** : dans un Terminal, `curl -fsSLO https://hashcat-max.github.io/IXIN-GROUP/site/ixin-os-cle-usb.sh && bash ixin-os-cle-usb.sh --iso`
- **Windows** : téléchargez les fichiers `.part00`, `.part01`, `.part02`… sur la
  [page de la dernière version](https://github.com/hashcat-max/IXIN-GROUP/releases/latest), dans le même dossier. Dans ce
  dossier, clic droit → **Ouvrir dans le terminal**, puis collez :

  ```
  cmd /c "copy /b ixin-os-*.iso.part* ixin-os.iso"
  ```

  Vérification (facultative) : `Get-FileHash ixin-os.iso` doit donner la même suite de chiffres et de lettres que le
  fichier `.sha256` de la même page.

---

## 3. Préparer la clé USB

Branchez la clé USB, puis suivez **une seule** des méthodes ci-dessous. Elles sont toutes gratuites.

### Sous Windows 10 ou 11 : IXIN OS Setup (le plus simple)

1. Téléchargez **[IXIN-OS-Setup.exe](https://github.com/hashcat-max/IXIN-GROUP/releases/latest/download/IXIN-OS-Setup.exe)** et
   ouvrez-le. « Windows a protégé votre ordinateur » ? **Informations complémentaires** → **Exécuter quand même**.
2. Cliquez sur **« Créer une clé USB »**.
3. Choisissez votre clé (vérifiez son nom et sa taille), puis **« Effacer la clé et y mettre IXIN OS »**.
4. Attendez 15 à 40 minutes : IXIN OS est téléchargé, copié, puis la clé est relue pour vérifier qu'elle est bonne.

<img src="screenshots/ixin-os-setup-cle-usb.png" alt="IXIN OS Setup : choix de la clé USB" width="520">

Si Windows propose de « **formater** » la clé, pendant ou après : **Annuler**. C'est normal, Windows ne sait pas lire
une clé IXIN OS.

### Sous macOS ou Linux : une commande

Ouvrez le **Terminal** et collez :

```
curl -fsSLO https://hashcat-max.github.io/IXIN-GROUP/site/ixin-os-cle-usb.sh && bash ixin-os-cle-usb.sh
```

Le programme télécharge IXIN OS, montre les clés USB branchées, demande laquelle utiliser et la vérifie ensuite. Votre
mot de passe est demandé pour écrire sur la clé (il ne s'affiche pas pendant que vous le tapez).

### Avec un autre logiciel (il faut l'ISO de l'étape 2)

- **[balenaEtcher](https://etcher.balena.io)** (Windows, macOS, Linux) : **Flash from file** → l'ISO ; **Select target** → la
  clé ; **Flash!**
- **[Rufus](https://rufus.ie)** (Windows) : **Périphérique** → la clé ; **SÉLECTION** → l'ISO ; **DÉMARRER** ; puis choisissez
  **« Écrire en mode Image DD »** (l'autre mode ne fonctionne pas : un fichier dépasse 4 Go).
- **[Ventoy](https://www.ventoy.net)** : copiez simplement l'ISO sur une clé Ventoy ; au démarrage, « Boot in normal mode ».

> Pour que la clé redevienne une clé ordinaire, une fois IXIN OS installé : voir la fin de l'étape 7.

---

## 4. Démarrer le PC sur la clé USB

La clé étant branchée sur le PC où installer IXIN OS :

### Méthode 1 — depuis Windows, sans touche à trouver (Windows 10 / 11)

1. **Paramètres** → **Système** → **Récupération** (Windows 10 : **Mise à jour et sécurité** → **Récupération**).
2. À côté de **Démarrage avancé**, cliquez sur **Redémarrer maintenant**.
3. Sur l'écran bleu : **Utiliser un périphérique** → choisissez votre clé USB (souvent « UEFI: USB… » ou le
   nom de la marque de la clé).

> Si « Utiliser un périphérique » n'apparaît pas, ou si le PC revient sur Windows, passez à la méthode 2.

### Méthode 2 — la touche du menu de démarrage

Éteignez complètement le PC. Rallumez-le et **appuyez plusieurs fois de suite** (une fois par seconde)
sur la touche du menu de démarrage, **dès l'allumage**, jusqu'à voir une liste de périphériques :

| Marque du PC | Touche du menu de démarrage |
|---|---|
| Acer, Dell, Lenovo, Toshiba / Dynabook, Gigabyte, Fujitsu, Huawei, Xiaomi | **F12** (Lenovo : parfois **Fn + F12**, ou le petit bouton « Novo ») |
| HP | **Échap**, puis **F9** |
| ASUS | **F8** (PC de bureau) ou **Échap** (portable) |
| MSI, ASRock | **F11** |
| Samsung | **Échap** ou **F2** |
| Medion | **F10** |
| Microsoft Surface | Maintenez **Volume −** en appuyant sur le bouton d'allumage |
| Mac (processeur Intel) | Maintenez **Option (⌥)** à l'allumage → **EFI Boot** |

Dans la liste, choisissez la clé USB avec les flèches du clavier, puis **Entrée**. Si la clé apparaît deux
fois, prenez celle qui commence par **UEFI**.

### Écran bleu « Verification failed » ou « Shim UEFI key management » au premier démarrage

Les versions d'IXIN OS **compatibles Secure Boot** (c'est écrit dans les notes de la version) démarrent
sans rien désactiver. La première fois seulement, le PC doit apprendre à reconnaître la signature
d'IXIN OS (comme quand on ajoute un contact de confiance) :

1. Message « **Verification failed: (0x1A) Security Violation** » : appuyez sur **Entrée** (**OK**).
2. Écran bleu **Shim UEFI key management** : appuyez sur une touche **avant 10 secondes**.
3. Choisissez **Enroll key from disk** → la clé USB (souvent **ARCHISO_EFI**) →
   le fichier **ixin-secureboot.cer**.
4. **Continue** → **Yes** → **Reboot**.

<img src="screenshots/secure-boot-cle-usb-1-verification.png" alt="Verification failed : appuyez sur Entrée" width="260"> <img src="screenshots/secure-boot-cle-usb-2-fichier.png" alt="Choisir ixin-secureboot.cer" width="260"> <img src="screenshots/secure-boot-cle-usb-3-continuer.png" alt="Continue" width="260">

C'est fait pour de bon : ce PC démarre maintenant IXIN OS avec Secure Boot activé, la clé USB comme le
système installé. Si vous avez installé IXIN OS depuis Windows avec IXIN OS Setup, l'écran est un peu
différent : **Enroll MOK** → **Continue** → **Yes** → mot de passe **`ixinos`** → **Reboot**
(IXIN OS Setup vous l'indique aussi).

### Le PC refuse de démarrer sur la clé ? (« Secure Boot violation », retour sur Windows…)

Avec une version d'IXIN OS **qui n'est pas encore compatible Secure Boot**, ou si l'écran bleu
ci-dessus n'apparaît pas, désactivez **Secure Boot** une fois :

1. Entrez dans les **paramètres du PC** (« BIOS » / « UEFI ») : depuis Windows, **Démarrage avancé** →
   **Dépannage** → **Options avancées** → **Paramètres du microprogramme UEFI** → **Redémarrer** ; ou, à
   l'allumage, la touche **F2** ou **Suppr** (HP : **F10** ; Lenovo : **F1** ou **F2**).
2. Trouvez **Secure Boot** (onglet **Boot**, **Security** ou **Authentication**) et réglez-le sur **Disabled**.
   - Option grisée ? Définissez d'abord un mot de passe administrateur (« **Set Supervisor Password** »),
     désactivez Secure Boot, puis vous pourrez retirer ce mot de passe.
   - Sur certains PC, il faut choisir « **Other OS** » au lieu de « Windows UEFI mode ».
3. **Enregistrez et quittez** (souvent **F10**, puis **Yes**).

> ⚠️ Windows chiffré par **BitLocker** : désactiver Secure Boot peut faire demander la **clé de récupération
> BitLocker** au prochain démarrage de Windows. Notez-la avant (compte Microsoft →
> [aka.ms/myrecoverykey](https://aka.ms/myrecoverykey)), ou suspendez BitLocker dans Windows (Panneau de
> configuration → Chiffrement de lecteur BitLocker → **Interrompre la protection**).

---

## 5. Essayer IXIN OS (sans rien installer)

Un menu IXIN s'affiche pendant 10 secondes :

| Choix | Quand l'utiliser |
|---|---|
| **IXIN OS - Live / Installation** | Le choix normal (sélectionné tout seul). |
| **IXIN OS - Live chargé en RAM** | Plus rapide, et la clé peut être retirée ensuite (**12 Go** de RAM ou plus). |
| **IXIN OS - Mode compatibilité graphique** | Si l'écran reste **noir** ou se brouille avec le choix normal. |
| **Test de la mémoire** | Si le PC plante sans raison : vérifie la RAM. |

Après une minute environ, le **bureau IXIN** apparaît : c'est IXIN OS qui fonctionne depuis la clé.
**Rien n'est encore modifié sur le PC.** Profitez-en pour vérifier que tout marche : Wi-Fi (icône en bas à
droite), son, écran, clavier, pavé tactile. Tout ce que vous faites ici disparaît à l'extinction.

---

## 6. Installer IXIN OS

Double-cliquez sur **« Installer IXIN OS »** (sur le bureau). Branchez le chargeur si c'est un portable.

1. **Bienvenue** : la langue (Français). **Suivant**.
2. **Emplacement** : votre ville / fuseau horaire (Europe/Paris par défaut). **Suivant**.
3. **Clavier** : **AZERTY français** par défaut — tapez quelques lettres dans la zone de test. **Suivant**.
4. **Partitions** — l'étape importante. Choisissez **le disque** en haut (vérifiez sa taille), puis :
   - **Effacer le disque** : IXIN OS prend **tout le disque**. **Tout ce qu'il contient est supprimé**
     (Windows compris). Le plus simple sur un PC dédié à IXIN OS.
   - **Installer à côté** : garde Windows et réduit sa place. *Préférez IXIN OS Setup depuis Windows, qui
     prépare cela plus sûrement (BitLocker, démarrage rapide…).*
   - **Remplacer une partition** / **Partitionnement manuel** : pour les utilisateurs expérimentés.
   - Cochez **« Chiffrer le système »** et choisissez une **phrase de passe** : sans elle, personne ne peut lire
     vos fichiers si le PC est volé. **Notez-la** : sans elle, vos données sont perdues. Elle sera demandée à
     chaque démarrage.

   *Tablette sans clavier : branchez un clavier USB, ou ne cochez pas « Chiffrer le système » (la phrase de passe se
   tape avant que le clavier à l'écran soit disponible).*

   Avec « Remplacer une partition », les partitions de Windows (NTFS, BitLocker) ne peuvent pas être choisies
   par erreur. « Effacer le disque », lui, efface **tout**, Windows compris.
5. **Utilisateurs** : votre nom, le nom d'utilisateur, le nom du PC et un **mot de passe**. **Suivant**.
6. **Résumé** : relisez — surtout le disque. **Installer**, puis confirmez.
7. L'installation dure **10 à 30 minutes**. À la fin : cochez **Redémarrer maintenant**, **Terminé**, puis
   **retirez la clé USB** quand l'écran devient noir.

---

## 7. Premier démarrage

1. Si vous avez chiffré le disque : l'écran IXIN demande la **phrase de passe** du chiffrement.
2. Le menu de démarrage propose **IXIN OS** (et **Windows**, si vous l'avez gardé).
3. Connectez-vous avec votre mot de passe : **IXIN Center** s'ouvre et présente le système.
4. Connectez-vous au Wi-Fi (icône en bas à droite). IXIN OS se **met à jour tout seul** (comme Windows Update) :
   correctifs de sécurité dès leur publication, point de restauration avant chaque mise à jour.

Votre clé USB peut redevenir une clé ordinaire : dans IXIN OS, ouvrez **KDE Partition Manager** (ou sous
Windows **Gestion des disques**), supprimez ses partitions et créez-en une nouvelle en **exFAT**.

---

## 8. Dans une machine virtuelle

Voir le guide [« IXIN OS dans une fenêtre »](INSTALLATION-MACHINE-VIRTUELLE.md) : Windows, Linux, VirtualBox, VMware, Hyper-V.

---

## 9. Problèmes fréquents

| Ce qui se passe | Que faire |
|---|---|
| Le PC démarre sur Windows au lieu de la clé | Méthode 1 de l'étape 4, ou la touche du menu de démarrage (appuyez **dès l'allumage**, plusieurs fois). Essayez un autre port USB (de préférence directement sur le PC, pas sur un hub). Sur certains PC, désactivez « **Fast Boot** » dans les paramètres. |
| « Verification failed », écran bleu « Shim UEFI key management » | Normal au premier démarrage d'une version compatible Secure Boot : suivez l'étape 4 (« Enroll key from disk »). |
| « Secure Boot violation », « Invalid signature » | Version pas encore compatible Secure Boot : désactivez Secure Boot (étape 4). |
| La clé n'apparaît pas dans le menu de démarrage | Refaites la clé avec Rufus en **mode Image DD**, ou avec balenaEtcher. Vieux PC : schéma **MBR** dans Rufus, et activez « **CSM** » / « **Legacy** » dans les paramètres. |
| Écran noir après le menu IXIN | Redémarrez et choisissez **Mode compatibilité graphique**. Les cartes NVIDIA anciennes (GeForce GTX 10xx et plus vieilles) reçoivent automatiquement le pilote libre adapté. |
| Pas de Wi-Fi | Branchez un câble Ethernet ou partagez la connexion du téléphone en USB, puis installez les mises à jour. Certaines puces Broadcom anciennes ne sont pas reconnues. |
| L'installation ne trouve **aucun disque** | Le disque est en mode **RAID / Intel RST / VMD** (fréquent sur les portables récents). Dans les paramètres du PC, le réglage « SATA Mode » / « VMD Controller » permet de passer en **AHCI** — **mais Windows ne démarre plus** après ce changement s'il n'a pas été préparé : si vous gardez Windows, cherchez « passer en AHCI sans réinstaller Windows » (mode sans échec) avant, ou demandez de l'aide. |
| Windows demande la clé de récupération BitLocker | Saisissez-la (compte Microsoft → [aka.ms/myrecoverykey](https://aka.ms/myrecoverykey)). Elle n'est demandée qu'une fois. |
| L'heure de Windows est décalée d'une heure ou deux | Dans Windows, ouvrez un **Terminal (administrateur)** et tapez : `reg add "HKLM\System\CurrentControlSet\Control\TimeZoneInformation" /v RealTimeIsUniversal /d 1 /t REG_DWORD /f` |
| Le PC est très lent depuis la clé | Normal avec une clé USB 2.0 : l'installation sera rapide une fois sur le disque. Ou choisissez « Live chargé en RAM ». |

Toujours bloqué ? Ouvrez une demande sur
[github.com/hashcat-max/IXIN-GROUP/issues](https://github.com/hashcat-max/IXIN-GROUP/issues) en indiquant la marque
et le modèle du PC, et l'étape où cela bloque (une photo de l'écran aide beaucoup).

---

## 10. Compatibilité

| | |
|---|---|
| ✅ PC de bureau et portables **Intel / AMD 64 bits**, démarrage **UEFI** ou **BIOS** | Cartes graphiques Intel, AMD et NVIDIA (pilote NVIDIA pour les GeForce GTX 16xx / RTX et plus récentes, pilote libre pour les plus anciennes) |
| ✅ Machines virtuelles | VirtualBox, VMware, QEMU / KVM, Hyper-V (outils invités inclus) |
| ✅ Imprimantes et scanners | La plupart sont reconnus automatiquement (USB ou réseau), pilotes HP et Gutenprint inclus |
| ⚠️ Mac à processeur Intel, Chromebooks Intel / AMD (firmware MrChromebox) | Possibles, non testés |
| ✅ / ⚠️ Secure Boot | Pris en charge par les versions marquées « compatible Secure Boot » (une confirmation au premier démarrage) ; sinon, à désactiver |
| ❌ Mac Apple Silicon (M1 à M4), PC à processeur ARM (Snapdragon), tablettes et téléphones | Non pris en charge |

IXIN OS est en **version bêta** : il a été testé sur machines virtuelles et machines de test, pas encore sur un
grand nombre de PC réels. Vos retours sont précieux.

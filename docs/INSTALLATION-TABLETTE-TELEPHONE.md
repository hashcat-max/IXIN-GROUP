# IXIN OS sur une tablette ou un téléphone — guide pas à pas

**IXIN OS Mobile** met le bureau IXIN et ses applications (Firefox, VLC, KeePassXC, gestionnaire de
fichiers…) sur votre appareil **Android**. Android reste en place, vos applications et vos photos aussi. Pas de
déverrouillage, pas de « root », aucun risque pour l'appareil : pour tout enlever, on désinstalle les applications.

<img src="screenshots/ixin-mobile-bureau.png" alt="Le bureau d'IXIN OS Mobile" width="640">

**Bon à savoir** : ces appareils ont un processeur ARM, différent de celui des PC. IXIN OS Mobile a le même bureau et
le même esprit qu'IXIN OS pour PC, sur une base Debian, mais **pas les jeux Windows ni Steam**.

| Appareil | Possible ? |
|---|---|
| Tablette ou téléphone **Android 7 ou plus récent** | ✅ ce guide |
| Tablette **PC** (Microsoft Surface Pro / Go, 2-en-1 Intel ou AMD) | ✅ le vrai IXIN OS : [clé USB](INSTALLATION-CLE-USB.md) ou [depuis Windows](INSTALLATION-WINDOWS.md) |
| **iPhone, iPad** | ❌ Apple ne le permet pas |
| Surface Pro X / 11 et PC **Snapdragon** | ❌ processeur ARM |

---

## 1. Ce qu'il faut

- **Android 7** ou plus récent, processeur 64 bits (presque tous depuis 2017), **4 Go de mémoire** conseillés.
- **6 Go libres**, le Wi-Fi, et le chargeur branché.
- C'est bien plus agréable sur une **tablette**, ou un téléphone relié à un écran, avec un **clavier et une souris**
  Bluetooth. Sur un téléphone seul, tout est petit.

## 2. Installer les deux applications nécessaires

Elles sont libres et gratuites. Elles **ne viennent pas du Play Store** : la version de Termux qui s'y trouve est
limitée et ne convient pas.

1. Avec le navigateur de l'appareil, ouvrez **[la page de Termux](https://github.com/termux/termux-app/releases/latest)**,
   descendez jusqu'à « Assets » et téléchargez le fichier dont le nom finit par **`universal.apk`**.
2. Ouvrez-le. Android demande d'**autoriser cette source** : **Paramètres** → activez **Autoriser** → retour →
   **Installer**. Si Play Protect s'inquiète : **Plus de détails** → **Installer quand même**.
3. Faites de même avec **Termux:X11**, qui affiche le bureau :
   **[page de Termux:X11](https://github.com/termux/termux-x11/releases/tag/nightly)** → fichier
   **`termux-x11-default-release.apk`**.

## 3. Installer IXIN OS Mobile

1. Ouvrez **Termux** (fond noir, texte blanc).
2. Collez cette ligne (appui long → **Paste / Coller**), puis **Entrée** :

   ```
   curl -fsSLO https://hashcat-max.github.io/IXIN-GROUP/site/ixin-os-mobile.sh && bash ixin-os-mobile.sh
   ```

3. Attendez **15 à 40 minutes**. Gardez Termux à l'écran et l'appareil branché : Android arrête parfois ce qui
   travaille en arrière-plan.
4. À la fin, le bureau IXIN s'ouvre dans **Termux:X11**.

## 4. Utiliser IXIN OS Mobile

| Je veux… | Je fais |
|---|---|
| Ouvrir le bureau | Termux → tapez `ixin-os` |
| Fermer le bureau | Termux → tapez `ixin-os stop` |
| Faire un clic | Touchez l'écran ; le doigt déplace la souris, comme sur un pavé tactile |
| Faire un clic droit | Touchez avec **deux doigts** |
| Ouvrir le clavier | Bouton **Retour** d'Android |
| Agrandir les textes | Notification de Termux:X11 → **Preferences** → **Display resolution mode** → **scaled** |
| Mettre à jour | Termux → `bash ixin-os-mobile.sh --mettre-a-jour` |
| Tout supprimer | Désinstallez les applications Termux et Termux:X11 : tout disparaît avec elles |

Rien de ce que vous faites dans IXIN OS Mobile ne touche à vos photos et applications Android.

## 5. Problèmes fréquents

| Ce qui se passe | Que faire |
|---|---|
| « `[Process completed (signal 9)]` », ou le bureau se ferme tout seul | Android 12 et plus récent arrête les applications gourmandes. Paramètres → À propos → touchez 7 fois **Numéro de build** ; puis Options pour les développeurs → activez **Désactiver les restrictions des processus enfants** (« Disable child process restrictions »). Paramètres → Applications → Termux → Batterie → **Sans restriction**. |
| « Application non installée » / « signatures do not match » | Un Termux du Play Store ou de F-Droid est déjà là : désinstallez-le, puis reprenez l'étape 2. |
| Écran noir dans Termux:X11 | Fermez-la, puis dans Termux : `ixin-os stop`, et de nouveau `ixin-os`. |
| L'installation s'arrête | Relancez la même ligne : elle reprend. |
| « processeur 32 bits » | L'appareil est trop ancien. |
| C'est lent | Fermez les autres applications. 3 Go de mémoire ou moins : trop juste. |

## 6. Et remplacer complètement Android ?

Ce n'est pas possible avec IXIN OS, et personne ne peut le promettre pour tous les téléphones : chaque modèle a
ses propres pilotes secrets, et la plupart des fabricants verrouillent le démarrage. Une tentative ratée rend
l'appareil inutilisable. IXIN OS Mobile est la méthode sans risque.

# IXIN OS sur un Chromebook — guide pas à pas

Deux façons, selon ce que vous voulez :

| | **IXIN OS Mobile** (conseillé) | **Remplacer ChromeOS** (avancé) |
|---|---|---|
| ChromeOS et vos fichiers | gardés | **effacés** |
| Chromebooks concernés | presque tous, Intel, AMD et ARM | Intel et AMD seulement |
| Difficulté | facile, 30 minutes d'attente | difficile, risque de rendre le Chromebook inutilisable |
| Ce que vous obtenez | le bureau IXIN avec Firefox, VLC, KeePassXC… dans une fenêtre ou en plein écran | IXIN OS complet, comme sur un PC |
| Jeux Windows / Steam | non | oui, limités par la puissance du Chromebook |

<img src="screenshots/ixin-mobile-bureau.png" alt="Le bureau d'IXIN OS Mobile" width="640">

---

## 1. Ce qu'il faut pour IXIN OS Mobile

- Un Chromebook qui propose **Linux** (la plupart depuis 2019). Un Chromebook géré par une **école ou une
  entreprise** peut l'interdire : seul son administrateur peut alors l'autoriser.
- **10 Go libres** et une connexion Internet.

## 2. Activer Linux (une seule fois)

1. Cliquez sur **l'heure** en bas à droite, puis sur **Paramètres** (la roue dentée).
2. **À propos de ChromeOS** → **Développeurs** (sur certains : **Paramètres avancés** → **Développeurs**).
3. À côté de **Environnement de développement Linux**, cliquez sur **Configurer**.
4. Choisissez un nom, et pour la taille du disque : **Personnalisé**, **10 Go** ou plus. **Installer**.
5. Après une dizaine de minutes, une fenêtre noire s'ouvre : c'est le **Terminal**.

## 3. Installer IXIN OS Mobile

1. Dans le **Terminal**, collez cette ligne (**Ctrl + Maj + V**), puis **Entrée** :

   ```
   curl -fsSLO https://hashcat-max.github.io/IXIN-GROUP/site/ixin-os-mobile.sh && bash ixin-os-mobile.sh
   ```

2. Attendez 10 à 30 minutes : des lignes défilent, c'est normal. Ne fermez pas le Terminal.
3. Le bureau IXIN s'ouvre dans une fenêtre. Agrandissez-la, ou mettez-la en plein écran avec la touche
   **plein écran** du clavier : le bureau s'adapte.

**Les fois suivantes** : ouvrez **IXIN OS** dans le lanceur d'applications (dossier « Applications Linux »).
Clic droit → **Épingler à l'étagère** pour l'avoir toujours sous la main.

**Mettre à jour** : dans le Terminal, `ixin-os-mobile --mettre-a-jour`
**Supprimer** : `ixin-os-mobile --supprimer`. Pour tout enlever, Linux compris : Paramètres → À propos de
ChromeOS → Développeurs → Environnement de développement Linux → **Supprimer**.

Vos fichiers ChromeOS : clic droit sur un dossier dans l'application **Fichiers** → **Partager avec Linux** ; il
apparaît dans `/mnt/chromeos`.

### Problèmes fréquents

| Ce qui se passe | Que faire |
|---|---|
| « Environnement de développement Linux » n'existe pas | Chromebook trop ancien, ou géré par une école / entreprise. |
| « Il faut 3 Go libres » | Paramètres → À propos de ChromeOS → Développeurs → Environnement Linux → **Taille du disque** → agrandissez. |
| L'installation s'arrête | Collez de nouveau la même ligne : elle reprend. |
| La fenêtre est trop petite ou trop grande | Tirez ses bords : le bureau change de taille avec elle. |
| La caméra ou les jeux 3D ne marchent pas | Limite de Linux sur ChromeOS, pas d'IXIN OS. |

---

## 4. Remplacer ChromeOS par IXIN OS (avancé)

> ⚠️ **À lire avant de commencer.** Cette méthode **efface tout** le Chromebook, annule souvent la garantie et
> remplace son programme de démarrage. Une erreur ou une coupure de courant peut le rendre **inutilisable**. Nous
> ne l'avons **pas testée** sur un vrai Chromebook. Ne le faites que sur un appareil que vous pouvez perdre.

1. **Vérifiez le modèle** sur
   [docs.mrchromebox.tech/docs/supported-devices.html](https://docs.mrchromebox.tech/docs/supported-devices.html) : il doit y
   figurer, avec « UEFI Full ROM » disponible. Les Chromebooks **ARM** (MediaTek, Snapdragon) ne sont pas possibles.
2. **Sauvegardez** vos fichiers sur Google Drive ou une clé USB. Batterie à plus de 50 %, chargeur branché.
3. Suivez le guide officiel de **MrChromebox** :
   [docs.mrchromebox.tech/docs/getting-started.html](https://docs.mrchromebox.tech/docs/getting-started.html). Il explique comment
   passer en mode développeur, lever la protection en écriture (cela dépend du modèle) et installer le
   firmware **UEFI Full ROM**. **Sauvegardez le firmware d'origine** quand il le propose.
4. Le Chromebook se comporte ensuite comme un PC : installez IXIN OS avec une
   **[clé USB](INSTALLATION-CLE-USB.md)**, en choisissant **« Effacer le disque »**.

Le son peut demander un réglage en plus selon le modèle.

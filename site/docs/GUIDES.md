# Installer IXIN OS : quel guide pour moi ?

Tout est **gratuit**. Trouvez votre appareil, suivez le guide : chacun est écrit pour quelqu'un qui n'a
jamais fait ça.

| J'ai… | Je veux… | La bonne méthode | Guide |
|---|---|---|---|
| Un PC **Windows 10 / 11** | Garder Windows et **ne pas utiliser de clé USB** | IXIN OS Setup, « À côté de Windows » | [Depuis Windows](INSTALLATION-WINDOWS.md) |
| Un PC **Windows 10 / 11** | **Essayer** sans rien changer au PC | IXIN OS Setup, « Dans une fenêtre » | [Machine virtuelle](INSTALLATION-MACHINE-VIRTUELLE.md) |
| Un PC, même **vieux** ou **sans Windows** | Installer IXIN OS sur le PC | Clé USB | [Clé USB](INSTALLATION-CLE-USB.md) |
| Un PC **Linux** | Essayer dans une fenêtre | Une commande | [Machine virtuelle](INSTALLATION-MACHINE-VIRTUELLE.md) |
| Un **Mac Intel** (avant 2021) | Essayer ou installer | VirtualBox, ou clé USB | [Machine virtuelle](INSTALLATION-MACHINE-VIRTUELLE.md), [Clé USB](INSTALLATION-CLE-USB.md) |
| Un **Chromebook** | Le bureau IXIN, en gardant ChromeOS | IXIN OS Mobile | [Chromebook](INSTALLATION-CHROMEBOOK.md) |
| Un **Chromebook** Intel / AMD | Remplacer ChromeOS par IXIN OS | Clé USB, après changement du firmware (avancé) | [Chromebook](INSTALLATION-CHROMEBOOK.md#4-remplacer-chromeos-par-ixin-os-avancé) |
| Une **tablette ou un téléphone Android** | Le bureau IXIN, en gardant Android | IXIN OS Mobile | [Tablette et téléphone](INSTALLATION-TABLETTE-TELEPHONE.md) |
| Une **tablette PC** (Surface, 2-en-1 Intel / AMD) | Installer IXIN OS | Comme un PC | [Clé USB](INSTALLATION-CLE-USB.md) ou [Depuis Windows](INSTALLATION-WINDOWS.md) |

## Ce qui n'est pas possible (et pourquoi)

| Appareil | Pourquoi | Que faire |
|---|---|---|
| **iPhone, iPad** | Apple interdit d'y installer un autre système, et les applications n'ont pas le droit d'en faire tourner un à une vitesse utilisable | Rien pour l'instant |
| **Remplacer Android** par IXIN OS | Chaque modèle de téléphone demande son propre système, et la plupart sont verrouillés par le fabricant | [IXIN OS Mobile](INSTALLATION-TABLETTE-TELEPHONE.md), par-dessus Android |
| **Mac M1, M2, M3, M4…** et PC à puce **Snapdragon (ARM)** | IXIN OS pour PC est fait pour les processeurs Intel et AMD | Rien pour l'instant |
| PC dont le **processeur est 32 bits** (Pentium 4, premiers Atom ; avant 2007 environ) | Les logiciels d'aujourd'hui (Steam, pilotes graphiques, Firefox…) n'existent plus en 32 bits | Un PC 64 bits. Attention : beaucoup de PC ont un **Windows 32 bits** sur un **processeur 64 bits** : là, IXIN OS s'installe avec une clé USB |

**Mon processeur est-il 64 bits ?** Windows : Paramètres → Système → Informations système → « Type du système ».
« **processeur x64** » : oui, même si la ligne commence par « Système d'exploitation 32 bits ».

## De quoi a besoin IXIN OS sur un PC ?

Processeur Intel ou AMD 64 bits, **4 Go de mémoire** (8 conseillés), **40 Go de disque** (80 pour les jeux).
Tous les types de démarrage conviennent : **UEFI** 64 bits, **UEFI 32 bits** (petites tablettes PC) et **BIOS** (vieux PC).

## Je suis bloqué

Chaque guide a une partie « Problèmes fréquents ». Si elle ne suffit pas, ouvrez une demande sur
[github.com/hashcat-max/IXIN-GROUP/issues](https://github.com/hashcat-max/IXIN-GROUP/issues) avec la marque et le modèle de
l'appareil, l'étape où ça bloque, et une photo de l'écran.

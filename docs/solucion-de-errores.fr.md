# Dépannage

[🇪🇸 Español](solucion-de-errores.md) · [🇬🇧 English](solucion-de-errores.en.md) · **🇫🇷 Français** · [🇮🇹 Italiano](solucion-de-errores.it.md) · [🇩🇪 Deutsch](solucion-de-errores.de.md) · [🇵🇹 Português](solucion-de-errores.pt.md)

Problèmes fréquents de **Streaming dashboard panel** et comment les résoudre. Pour le détail de chaque option, voir **[Configuration avancée](configuracion-avanzada.fr.md)**.

## Où voir l'erreur

**Paramètres → Modules → Streaming dashboard panel → onglet « Journal »**. Les lignes d'avertissement/erreur y apparaissent. Copie les dernières si tu demandes de l'aide.

---

## « Chercher les panneaux de HA » ne liste rien

Dans le journal, tu verras l'une de ces lignes :

- **`no hay token del Supervisor`** → le module ne voit pas `SUPERVISOR_TOKEN`. Presque toujours parce que `run.sh` ne commence **pas** par `#!/usr/bin/with-contenv sh`. Avec un simple `#!/bin/sh`, s6 ne charge pas les variables du Superviseur. Solution : utilise le `run.sh` fourni (déjà corrigé) et **Reconstruis** (⋮ → Reconstruire).
- **`Server disconnected`** → il s'est connecté au websocket de HA mais l'authentification a échoué (jeton vide/invalide). Dans HAOS, cela ne devrait pas arriver avec le bon `run.sh` et `homeassistant_api: true`.
- **`Cannot connect to host ...`** → `base_url` pointe vers un endroit injoignable. Dans HAOS, laisse `base_url`/`ha_token` tels quels (inutilisés) ; le module passe par le proxy du Superviseur.
- **`got an unexpected keyword argument ...`** → mélange de fichiers de versions différentes (édition manuelle désynchronisée). Rétablis le module tel que fourni et reconstruis.

---

## Avertissement : « build.yaml which is deprecated »

Depuis Superviseur 2026.04, `BUILD_FROM` n'est plus fourni par défaut et `build.yaml` ne marche qu'en rustine avec un avertissement. **Déjà résolu** : l'image de base est dans le `Dockerfile` (`ARG BUILD_FROM=ghcr.io/home-assistant/base:latest`) et il n'y a pas de `build.yaml`. Si tu le vois encore, tu as une vieille copie : mets à jour et reconstruis.

---

## L'installation/reconstruction est très longue ou échoue

La première construction télécharge **Chromium, Xvfb et ffmpeg** (pour la voie DLNA), volumineux. Il est **normal** que la première fois prenne plusieurs minutes. Si elle échoue par manque d'espace, libère de l'espace sur l'hôte et réessaie.

---

## La TV ne s'allume pas

- Vérifie que la `mac` de la TV est correcte.
- Active l'**allumage réseau** sur la TV : sur LG, **« LG Connect Apps » / « Mobile TV On »**.
- La TV et Home Assistant doivent être sur le **même réseau**. Le paquet magique ne traverse pas les routeurs/VLAN sans configuration.

---

## Le navigateur ne s'ouvre pas sur la TV (voie webOS)

- La **première fois**, tu dois **accepter la demande à l'écran de la TV** (avec la télécommande). Sinon aucune clé n'est enregistrée.
- Vérifie que **« LG Connect Apps »** est activé.
- Si tu as changé de TV ou réinitialisé sa clé, supprime `/data/claves.json` du module et rediffuse pour ré-appairer.

---

## « Chercher des TV sur le réseau » ne trouve pas la TV

- SSDP ne voit que les appareils du **même segment réseau**. Si ta TV est sur un autre VLAN/sous-réseau, elle n'apparaîtra pas.
- Certaines TV mettent du temps à s'annoncer ; réessaie après l'avoir allumée.
- Même sans découverte, tu peux l'ajouter à la main dans `tvs` avec son `host` (IP) et sa `mac`.

---

## DLNA ne lit pas (écran noir ou erreur sur la TV)

- Beaucoup de TV LG **ne lisent pas le HLS** en DLNA. Sur LG, utilise la voie **`webos`** (`ruta_preferida: "webos"`), meilleure de toute façon.
- La voie DLNA est pensée pour les TV sans navigateur contrôlable.

---

## Le module ne démarre pas après modification de `run.sh`

Si tu as modifié `run.sh` sous Windows, il a pu être enregistré avec des fins de ligne **CRLF**, ce qui casse le shebang `#!/usr/bin/with-contenv sh` (« not found »). Il doit être en **LF**. Le dépôt inclut un `.gitattributes` qui force LF sur `run.sh` ; si tu l'édites à la main, enregistre-le en LF.

---

## L'intégration journalise « Detected blocking call » (SSL)

Corrigé en version 2.1.1 : le client webOS ne charge plus les certificats par défaut dans le event loop. Mets à jour l'intégration (HACS → mettre à jour, ou recopie le dossier) et redémarre Home Assistant.

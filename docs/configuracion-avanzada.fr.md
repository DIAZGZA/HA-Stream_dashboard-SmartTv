# Configuration avancée

[🇪🇸 Español](configuracion-avanzada.md) · [🇬🇧 English](configuracion-avanzada.en.md) · **🇫🇷 Français** · [🇮🇹 Italiano](configuracion-avanzada.it.md) · [🇩🇪 Deutsch](configuracion-avanzada.de.md) · [🇵🇹 Português](configuracion-avanzada.pt.md)

Guide complet de **Streaming dashboard panel** : toutes les options, comment obtenir le chemin d'un panneau, les deux voies de diffusion, l'API du module et des exemples d'automatisation.

> Quelque chose ne marche pas ? Voir **[Dépannage](solucion-de-errores.fr.md)**.

---

## 1. Options

```yaml
base_url: "http://homeassistant.local:8123"
ha_token: ""            # vide dans HAOS (voir plus bas)
paneles:
  - nombre: "Principal"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Salon"
    host: "192.168.1.50"
    mac: "AA:BB:CC:DD:EE:FF"
    ruta_preferida: "auto"
```

| Option | Description |
|---|---|
| `base_url` | Adresse de ton Home Assistant. Utilisée seulement pour les tests hors HAOS ; dans HAOS, le module parle au cœur via le proxy du Superviseur. |
| `ha_token` | **Laisse-le vide.** Inutile dans HAOS : on utilise le jeton automatique du Superviseur. Ne le remplis que pour tester le module hors HAOS (voir §6). |
| `paneles` | Liste des panneaux. Chacun avec `nombre` (nom affiché) et `ruta` (la partie de l'URL, voir §2). |
| `tvs` | Liste des TV. Chacune avec `nombre`, `host` (IP), `mac` (optionnel, pour l'allumage) et `ruta_preferida`. |
| `ruta_preferida` | `auto` (essaie webOS puis DLNA), `webos` (navigateur de la TV) ou `dlna` (vidéo seule). |

---

## 2. Comment obtenir le « ruta » d'un panneau

Le `ruta` est ce qui vient **après** l'adresse de ton Home Assistant.

- Ouvre le tableau de bord dans le navigateur et regarde la barre d'adresse :
  `http://homeassistant.local:8123/lovelace-tv/0`
  → le chemin est **`/lovelace-tv/0`**.
- `lovelace-tv` est l'*url_path* du tableau de bord ; `0` est la **vue** (premier onglet). La deuxième serait `/lovelace-tv/1`, etc. Les vues nommées marchent aussi : `/lovelace-tv/energie`.
- Le panneau par défaut (« Vue d'ensemble ») est **`/lovelace`**.

Le bouton **Chercher les panneaux de HA** de la page du module les liste déjà résolus, pour ne pas écrire le chemin à la main.

---

## 3. Voie webOS (TV LG) — recommandée

Ouvre le panneau dans le **navigateur de la TV** via le protocole **SSAP** (celui de l'app télécommande LG). Net, interactif et léger pour le processeur.

- **Première fois :** la TV affiche une demande d'autorisation à l'écran. Accepte-la avec la télécommande. La clé est enregistrée dans `/data/claves.json` et la TV **ne redemande plus**.
- **Prérequis TV :** active **« LG Connect Apps »** / **« Mobile TV On »** (selon le modèle) pour l'allumage et le contrôle réseau.
- Ports SSAP : `3000` (ws) et `3001` (wss). Le module essaie les deux.

---

## 4. Voie DLNA — toute TV

Dessine le panneau sur un **écran caché** (Xvfb + Chromium) et l'envoie en **vidéo** (ffmpeg → HLS) servie par le module. Non interactif et plus lourd.

> ⚠️ **Remarque :** beaucoup de lecteurs DLNA de LG **ne lisent pas le HLS** par cette voie. Si ta TV est une LG, utilise la voie **webOS**. DLNA est le plan B pour les TV sans navigateur contrôlable.

---

## 5. Allumage avec Wake-on-LAN

Si tu indiques la `mac` de la TV, le module envoie un « paquet magique » pour l'allumer avant la diffusion. L'allumage réseau doit être activé (sur LG, la même option « LG Connect Apps » / « Mobile TV On »).

---

## 6. Faut-il un jeton ? Non

Dans Home Assistant OS, le Superviseur injecte automatiquement la variable `SUPERVISOR_TOKEN` et le module parle au cœur via `ws://supervisor/core/websocket`. Pour que ça marche :

- `config.yaml` déclare `homeassistant_api: true` (déjà inclus).
- `run.sh` commence par `#!/usr/bin/with-contenv sh`, ce qui **charge cette variable** dans l'environnement. (Si tu modifies `run.sh`, ne retire pas `with-contenv` ou la découverte ne verra plus le jeton.)

Seulement pour tester le module **hors** HAOS il faudra remplir `base_url` et `ha_token` (un jeton d'accès longue durée de ton utilisateur).

---

## 7. API du module

Le serveur écoute sur le port `8099`. Points d'accès :

| Méthode | Chemin | Pour |
|---|---|---|
| `GET` | `/paneles` | Liste les tableaux de bord de HA. |
| `GET` | `/tvs` | Cherche des TV sur le réseau (SSDP). |
| `POST` | `/proyectar` | Diffuse. Corps JSON : `{"tv","panel","ruta"}` (`ruta` optionnel : `auto`/`webos`/`dlna`). |
| `POST` | `/parar` | Éteint/arrête. Corps JSON : `{"tv"}`. |

Exemple avec `curl` (depuis le réseau local) :

```bash
curl -X POST http://192.168.1.50:8099/proyectar \
  -H "content-type: application/json" \
  -d '{"tv":"Salon","panel":"Principal"}'
```

---

## 8. Automatisations

Définis `rest_command` dans ton `configuration.yaml` :

```yaml
rest_command:
  diffuser_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Salon","panel":"Principal"}'
  eteindre_salon:
    url: "http://localhost:8099/parar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Salon"}'
```

Puis utilise-les, par ex. diffuser en arrivant et éteindre la nuit :

```yaml
automation:
  - alias: Panneau sur la TV en arrivant
    trigger:
      - platform: state
        entity_id: person.ana
        to: "home"
    action:
      - service: rest_command.diffuser_salon

  - alias: Éteindre le panneau la nuit
    trigger:
      - platform: time
        at: "01:30:00"
    action:
      - service: rest_command.eteindre_salon
```

> Les noms (`Salon`, `person.ana`) et l'IP sont des exemples : mets les tiens.

---

## 9. Réseau

Le module utilise le **réseau de l'hôte** (`host_network: true`) pour :
- chercher la TV via **SSDP**,
- lui envoyer la vidéo en **DLNA**,
- l'allumer avec **Wake-on-LAN**.

Assure-toi que Home Assistant et la TV sont sur le **même réseau** (même segment), sinon la découverte SSDP ne la verra pas.

<div align="center">

<img src="logo.png" alt="Streaming dashboard panel" width="540">

# 📺 Streaming dashboard panel · for Home Assistant

Diffusez un tableau de bord Home Assistant sur votre Smart TV : dans le **navigateur de la TV LG (webOS)**, net et interactif, ou en **DLNA** sur n'importe quelle TV.

[🇪🇸 Español](README.md) · [🇬🇧 English](README.en.md) · **🇫🇷 Français** · [🇮🇹 Italiano](README.it.md) · [🇩🇪 Deutsch](README.de.md) · [🇵🇹 Português](README.pt.md)


[![Ouvrir votre instance Home Assistant et ajouter ce dépôt de modules.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2FHA-Stream_dashboard-SmartTv)
[![Abrir en HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DIAZGZA&repository=HA-Stream_dashboard-SmartTv&category=integration)

</div>

## Ce qu'il fait

Au lancement, il allume la TV (Wake-on-LAN) et affiche le tableau de bord choisi :

- **Voie webOS (TV LG) :** ouvre le tableau de bord dans le navigateur de la TV via son protocole SSAP. Net, interactif et léger pour le processeur. La première fois, la TV demande l'autorisation à l'écran ; la clé est ensuite enregistrée et ne redemande plus.
- **Voie DLNA (toute TV) :** dessine le tableau de bord sur un écran caché et l'envoie en vidéo. Non interactif.
- **`auto` :** essaie d'abord webOS, puis bascule en DLNA.

## Installation

1. Dans Home Assistant : **Paramètres → Modules → Boutique de modules → ⋮ → Dépôts**.
2. Collez cette adresse :
   ```
   https://github.com/DIAZGZA/HA-Stream_dashboard-SmartTv
   ```
3. Installez **Streaming dashboard panel**, configurez-le (voir ci-dessous) et démarrez-le.


> Tu peux aussi utiliser le bouton **« Ajouter à mon Home Assistant »** ci-dessus.

## Deux façons de l'utiliser

- **Module complémentaire :** diffuse sur la TV LG (webOS) **ou en DLNA** sur n'importe quelle TV, avec sa propre page pour trouver panneaux et TV. C'est ce que tu installes ci-dessus.
- **Intégration (HACS) :** configure-la depuis *Paramètres → Appareils et services* avec **`config_flow`** : elle découvre ta TV LG, tu choisis le **panneau dans une liste**, et elle crée des boutons « Diffuser le panneau » / « Éteindre » et un service pour les automatisations. Elle fait la voie webOS nativement, sans jetons. Installe-la en ajoutant ce dépôt à **HACS** (bouton HACS ci-dessus) ou en copiant `custom_components/streaming_dashboard_panel` dans ton `config/custom_components`.

## Configuration

```yaml
base_url: "http://homeassistant.local:8123"  # votre Home Assistant
paneles:
  - nombre: "Principal"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Salon"
    host: "192.168.1.50"       # IP de votre TV
    mac: "AA:BB:CC:DD:EE:FF"    # pour l'allumer en Wake-on-LAN
    ruta_preferida: "auto"      # auto | webos | dlna
```

> Les valeurs sont des exemples : mettez l'IP et la MAC de votre TV.

## Utilisation

Ouvrez le panneau du module (icône **Proyector** dans la barre latérale) et touchez le tableau de bord voulu sur chaque TV, ou appelez-le depuis une automatisation :

```yaml
rest_command:
  proyectar_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Salon","panel":"Principal"}'
```

Documentation complète : [DOCS.fr.md](proyector_paneles/DOCS.fr.md).

## Crédits

Fait par **DIAZGZA**. Pour Home Assistant.

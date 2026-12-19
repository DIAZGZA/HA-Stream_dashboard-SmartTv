# Streaming dashboard panel

[🇪🇸 Español](DOCS.md) · [🇬🇧 English](DOCS.en.md) · **🇫🇷 Français** · [🇮🇹 Italiano](DOCS.it.md) · [🇩🇪 Deutsch](DOCS.de.md) · [🇵🇹 Português](DOCS.pt.md)

Diffusez un tableau de bord Home Assistant sur votre Smart TV. Deux voies : le navigateur de la TV LG (webOS) ou DLNA.

## Options

| Option | Description |
|---|---|
| `base_url` | Adresse de votre Home Assistant, p. ex. `http://homeassistant.local:8123`. |
| `paneles` | Liste des tableaux de bord : chacun avec `nombre` (nom) et `ruta` (la partie de l'URL, p. ex. `/lovelace-tv/0`). |
| `tvs` | Liste des TV : `nombre`, `host` (IP), `mac` (optionnel, pour Wake-on-LAN) et `ruta_preferida` (`auto`, `webos` ou `dlna`). |

## Les deux voies

### webOS (TV LG) — recommandée
Ouvre le tableau de bord dans le navigateur de la TV via le protocole SSAP (celui de l'app télécommande LG). Net, interactif et léger pour le processeur.

- La **première fois**, la TV affiche une demande d'autorisation : acceptez-la avec la télécommande. La clé est enregistrée dans `/data` et elle ne redemande plus.
- La TV doit avoir **« LG Connect Apps » / « Mobile TV On »** activé pour l'allumage et le contrôle réseau.

### DLNA — toute TV
Dessine le tableau de bord sur un écran caché (Xvfb + Chromium) et l'envoie en vidéo (ffmpeg → HLS) servie par le module. Non interactif et plus lourd.

> Remarque : certains lecteurs DLNA de LG ne lisent pas le HLS par cette voie. Si votre TV est une LG, utilisez la voie webOS.

## Allumage (Wake-on-LAN)
Si vous indiquez la `mac` de la TV, le module envoie un « paquet magique » pour l'allumer avant la diffusion. L'allumage réseau doit être activé.

## L'appeler depuis une automatisation

```yaml
rest_command:
  proyectar_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Salón","panel":"Principal"}'
  apagar_salon:
    url: "http://localhost:8099/parar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Salón"}'
```

## Si quelque chose ne marche pas
- **La TV ne s'allume pas :** vérifiez la `mac` et que l'allumage réseau est activé.
- **Le navigateur ne s'ouvre pas :** acceptez la demande d'autorisation sur la TV la première fois ; vérifiez que « LG Connect Apps » est activé.
- **DLNA ne lit pas :** si c'est une LG, utilisez la voie `webos`.

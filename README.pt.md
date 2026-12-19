<div align="center">

<img src="logo.png" alt="Streaming dashboard panel" width="540">

# 📺 Streaming dashboard panel · for Home Assistant

Projeta um painel do Home Assistant na tua Smart TV: no **navegador da TV LG (webOS)**, nítido e interativo, ou por **DLNA** em qualquer TV.

[🇪🇸 Español](README.md) · [🇬🇧 English](README.en.md) · [🇫🇷 Français](README.fr.md) · [🇮🇹 Italiano](README.it.md) · [🇩🇪 Deutsch](README.de.md) · **🇵🇹 Português**


[![Abre a tua instância do Home Assistant e adiciona este repositório de suplementos.](https://my.home-assistant.io/badges/supervisor_add_addon_repository.svg)](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2FDIAZGZA%2FHA-Stream_dashboard-SmartTv)
[![Abrir en HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DIAZGZA&repository=HA-Stream_dashboard-SmartTv&category=integration)

</div>

## O que faz

Ao lançá-lo, liga a TV (Wake-on-LAN) e mostra o painel escolhido:

- **Via webOS (TV LG):** abre o painel no navegador da própria TV pelo protocolo SSAP. Nítido, interativo e leve para o processador. Na primeira vez a TV pede permissão no ecrã; a chave fica guardada e não volta a perguntar.
- **Via DLNA (qualquer TV):** desenha o painel num ecrã oculto e envia-o como vídeo. Não é interativo.
- **`auto`:** tenta primeiro webOS e, se falhar, passa a DLNA.

## Instalação

1. No Home Assistant: **Definições → Suplementos → Loja de suplementos → ⋮ → Repositórios**.
2. Cola este endereço:
   ```
   https://github.com/DIAZGZA/HA-Stream_dashboard-SmartTv
   ```
3. Instala o **Streaming dashboard panel**, configura-o (ver abaixo) e inicia-o.


> Também podes usar o botão **«Adicionar ao meu Home Assistant»** acima.

## Duas formas de usá-lo

- **Suplemento (add-on):** projeta na TV LG (webOS) **ou por DLNA** em qualquer TV, com a sua própria página para encontrar painéis e TVs. É o que instalas acima.
- **Integração (HACS):** configura-la em *Definições → Dispositivos e serviços* com **`config_flow`**: descobre a tua TV LG, escolhes o **painel de uma lista** e cria botões «Projetar painel» / «Desligar» e um serviço para automações. Faz a via webOS de forma nativa, sem tokens. Instala-a adicionando este repositório ao **HACS** (botão HACS acima) ou copiando `custom_components/streaming_dashboard_panel` para o teu `config/custom_components`.

## Configuração

```yaml
base_url: "http://homeassistant.local:8123"  # o teu Home Assistant
paneles:
  - nombre: "Principal"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Sala"
    host: "192.168.1.50"       # IP da tua TV
    mac: "AA:BB:CC:DD:EE:FF"    # para a ligar com Wake-on-LAN
    ruta_preferida: "auto"      # auto | webos | dlna
```

> Os valores são exemplos: põe o IP e o MAC da tua TV.

## Uso

Abre o painel do suplemento (ícone **Proyector** na barra lateral) e toca no painel que queres em cada TV, ou chama-o a partir de uma automação:

```yaml
rest_command:
  proyectar_salon:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Sala","panel":"Principal"}'
```

Documentação completa: [DOCS.pt.md](proyector_paneles/DOCS.pt.md).

## Créditos

Feito por **DIAZGZA**. Para Home Assistant.

# Streaming dashboard panel

[🇪🇸 Español](DOCS.md) · [🇬🇧 English](DOCS.en.md) · [🇫🇷 Français](DOCS.fr.md) · [🇮🇹 Italiano](DOCS.it.md) · [🇩🇪 Deutsch](DOCS.de.md) · **🇵🇹 Português**

Projeta um painel do Home Assistant na tua Smart TV. Duas vias: o navegador da TV LG (webOS) ou DLNA.

## Opções

| Opção | O que é |
|---|---|
| `base_url` | Endereço do teu Home Assistant, p. ex. `http://homeassistant.local:8123`. |
| `paneles` | Lista de painéis: cada um com `nombre` (nome) e `ruta` (a parte do URL, p. ex. `/lovelace-tv/0`). |
| `tvs` | Lista de TVs: `nombre`, `host` (IP), `mac` (opcional, para Wake-on-LAN) e `ruta_preferida` (`auto`, `webos` ou `dlna`). |

## As duas vias

### webOS (TV LG) — recomendada
Abre o painel no navegador da própria TV pelo protocolo SSAP (o mesmo da app de comando da LG). Nítido, interativo e leve para o processador.

- Na **primeira vez** a TV mostra um aviso a pedir permissão: aceita-o com o comando. A chave fica guardada em `/data` e não volta a perguntar.
- A TV tem de ter **«LG Connect Apps» / «Mobile TV On»** ativado para a ligar e controlar pela rede.

### DLNA — qualquer TV
Desenha o painel num ecrã oculto (Xvfb + Chromium) e envia-o como vídeo (ffmpeg → HLS) servido pelo próprio suplemento. Não é interativo e pesa mais na CPU.

> Aviso: alguns leitores DLNA da LG não reproduzem HLS por esta via. Se a tua TV é LG, usa a via webOS.

## Ligar (Wake-on-LAN)
Se puseres o `mac` da TV, o suplemento envia um «pacote mágico» para a ligar antes de projetar. A ligação pela rede tem de estar ativa.

## Chamá-lo a partir de uma automação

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

## Se algo não funciona
- **A TV não liga:** verifica o `mac` e que a ligação pela rede está ativa.
- **Não abre o navegador:** aceita o aviso de permissão na TV na primeira vez; confirma que «LG Connect Apps» está ativo.
- **DLNA não reproduz:** se é uma LG, usa a via `webos`.

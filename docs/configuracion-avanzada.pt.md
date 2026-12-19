# Configuração avançada

[🇪🇸 Español](configuracion-avanzada.md) · [🇬🇧 English](configuracion-avanzada.en.md) · [🇫🇷 Français](configuracion-avanzada.fr.md) · [🇮🇹 Italiano](configuracion-avanzada.it.md) · [🇩🇪 Deutsch](configuracion-avanzada.de.md) · **🇵🇹 Português**

Guia completo do **Streaming dashboard panel**: todas as opções, como obter o caminho de um painel, as duas vias de projeção, a API do suplemento e exemplos de automação.

> Algo não funciona? Vê **[Resolução de problemas](solucion-de-errores.pt.md)**.

---

## 1. Opções

```yaml
base_url: "http://homeassistant.local:8123"
ha_token: ""            # vazio dentro do HAOS (ver abaixo)
paneles:
  - nombre: "Principal"
    ruta: "/lovelace-tv/0"
tvs:
  - nombre: "Sala"
    host: "192.168.1.50"
    mac: "AA:BB:CC:DD:EE:FF"
    ruta_preferida: "auto"
```

| Opção | O que é |
|---|---|
| `base_url` | Endereço do teu Home Assistant. Só se usa para testes fora do HAOS; dentro do HAOS o suplemento fala com o núcleo pelo proxy do Supervisor. |
| `ha_token` | **Deixa vazio.** Não é preciso dentro do HAOS: usa-se o token automático do Supervisor. Preenche-o só se testares o suplemento fora do HAOS (ver §6). |
| `paneles` | Lista de painéis. Cada um com `nombre` (nome mostrado) e `ruta` (a parte do URL, ver §2). |
| `tvs` | Lista de TVs. Cada uma com `nombre`, `host` (IP), `mac` (opcional, para ligar) e `ruta_preferida`. |
| `ruta_preferida` | `auto` (tenta webOS e depois DLNA), `webos` (só navegador da TV) ou `dlna` (só vídeo). |

---

## 2. Como obter o « ruta » de um painel

O `ruta` é o que vem **depois** do endereço do teu Home Assistant.

- Abre o painel no navegador e olha a barra de endereços:
  `http://homeassistant.local:8123/lovelace-tv/0`
  → o caminho é **`/lovelace-tv/0`**.
- `lovelace-tv` é o *url_path* do painel; `0` é a **vista** (primeiro separador). A segunda seria `/lovelace-tv/1`, etc. Vistas com nome também valem: `/lovelace-tv/energia`.
- O painel por omissão (« Vista geral ») é **`/lovelace`**.

O botão **Procurar painéis de HA** na página do suplemento lista-os já resolvidos, para não escreveres o caminho à mão.

---

## 3. Via webOS (TV LG) — recomendada

Abre o painel no **navegador da própria TV** pelo protocolo **SSAP** (o mesmo da app de comando da LG). Nítido, interativo e leve para o processador.

- **Primeira vez:** a TV mostra um aviso a pedir permissão no ecrã. Aceita-o com o comando. A chave fica guardada em `/data/claves.json` e a TV **não volta a perguntar**.
- **Requisito na TV:** ativa **«LG Connect Apps»** / **«Mobile TV On»** (conforme o modelo) para ligar e controlar pela rede.
- Portas SSAP: `3000` (ws) e `3001` (wss). O suplemento tenta as duas.

---

## 4. Via DLNA — qualquer TV

Desenha o painel num **ecrã oculto** (Xvfb + Chromium) e envia-o como **vídeo** (ffmpeg → HLS) servido pelo próprio suplemento. Não é interativo e pesa mais na CPU.

> ⚠️ **Aviso:** muitos leitores DLNA da LG **não reproduzem HLS** por esta via. Se a tua TV é LG, usa a via **webOS**. DLNA é o plano B para TVs sem navegador controlável.

---

## 5. Ligar com Wake-on-LAN

Se puseres o `mac` da TV, o suplemento envia um «pacote mágico» para a ligar antes de projetar. A ligação pela rede tem de estar ativa (na LG, a mesma opção «LG Connect Apps» / «Mobile TV On»).

---

## 6. É preciso um token? Não

Dentro do Home Assistant OS, o Supervisor injeta automaticamente a variável `SUPERVISOR_TOKEN` e o suplemento fala com o núcleo em `ws://supervisor/core/websocket`. Para isto funcionar:

- `config.yaml` declara `homeassistant_api: true` (já incluído).
- `run.sh` começa por `#!/usr/bin/with-contenv sh`, que é o que **carrega essa variável** no ambiente. (Se editares `run.sh` à mão, não lhe tires o `with-contenv` ou a deteção deixa de ver o token.)

Só para testar o suplemento **fora** do HAOS terás de preencher `base_url` e `ha_token` (um token de acesso de longa duração do teu utilizador).

---

## 7. API do suplemento

O servidor escuta na porta `8099`. Endpoints:

| Método | Caminho | Para quê |
|---|---|---|
| `GET` | `/paneles` | Lista os painéis de HA. |
| `GET` | `/tvs` | Procura TVs na rede (SSDP). |
| `POST` | `/proyectar` | Projeta. Corpo JSON: `{"tv","panel","ruta"}` (`ruta` opcional: `auto`/`webos`/`dlna`). |
| `POST` | `/parar` | Desliga/para. Corpo JSON: `{"tv"}`. |

Exemplo com `curl` (da rede local):

```bash
curl -X POST http://192.168.1.50:8099/proyectar \
  -H "content-type: application/json" \
  -d '{"tv":"Sala","panel":"Principal"}'
```

---

## 8. Automações

Define `rest_command` no teu `configuration.yaml`:

```yaml
rest_command:
  projetar_sala:
    url: "http://localhost:8099/proyectar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Sala","panel":"Principal"}'
  desligar_sala:
    url: "http://localhost:8099/parar"
    method: POST
    content_type: "application/json"
    payload: '{"tv":"Sala"}'
```

E usa-os, p. ex. projetar ao chegar a casa e desligar de madrugada:

```yaml
automation:
  - alias: Painel na TV ao chegar a casa
    trigger:
      - platform: state
        entity_id: person.ana
        to: "home"
    action:
      - service: rest_command.projetar_sala

  - alias: Desligar o painel de madrugada
    trigger:
      - platform: time
        at: "01:30:00"
    action:
      - service: rest_command.desligar_sala
```

> Os nomes (`Sala`, `person.ana`) e o IP são exemplos: põe os teus.

---

## 9. Rede

O suplemento usa a **rede do anfitrião** (`host_network: true`) para:
- procurar a TV via **SSDP**,
- enviar-lhe vídeo por **DLNA**,
- ligá-la com **Wake-on-LAN**.

Garante que o Home Assistant e a TV estão na **mesma rede** (mesmo segmento), ou a deteção SSDP não a verá.

# Resolução de problemas

[🇪🇸 Español](solucion-de-errores.md) · [🇬🇧 English](solucion-de-errores.en.md) · [🇫🇷 Français](solucion-de-errores.fr.md) · [🇮🇹 Italiano](solucion-de-errores.it.md) · [🇩🇪 Deutsch](solucion-de-errores.de.md) · **🇵🇹 Português**

Problemas frequentes do **Streaming dashboard panel** e como resolvê-los. Para o detalhe de cada opção, vê **[Configuração avançada](configuracion-avanzada.pt.md)**.

## Onde ver o erro

**Definições → Suplementos → Streaming dashboard panel → separador « Registo »**. Aí aparecem as linhas de aviso/erro. Copia as últimas se pedires ajuda.

---

## « Procurar painéis de HA » não lista nada

No registo verás uma destas:

- **`no hay token del Supervisor`** → o suplemento não vê `SUPERVISOR_TOKEN`. Quase sempre porque o `run.sh` **não** começa por `#!/usr/bin/with-contenv sh`. Com um simples `#!/bin/sh`, o s6 não carrega as variáveis do Supervisor. Solução: usa o `run.sh` fornecido (já corrigido) e **Reconstrói** (⋮ → Reconstruir).
- **`Server disconnected`** → ligou-se ao websocket de HA mas a autenticação falhou (token vazio/inválido). Dentro do HAOS não deve acontecer com o `run.sh` certo e `homeassistant_api: true`.
- **`Cannot connect to host ...`** → `base_url` aponta para um sítio inacessível. Dentro do HAOS deixa `base_url`/`ha_token` como estão (não usados); o suplemento vai pelo proxy do Supervisor.
- **`got an unexpected keyword argument ...`** → mistura de ficheiros de versões diferentes (edição manual dessincronizada). Repõe o suplemento tal como vem e reconstrói.

---

## Aviso: « build.yaml which is deprecated »

Desde o Supervisor 2026.04, `BUILD_FROM` já não é fornecido por omissão e `build.yaml` só funciona como remendo com aviso. **Já resolvido**: a imagem base está no `Dockerfile` (`ARG BUILD_FROM=ghcr.io/home-assistant/base:latest`) e não há `build.yaml`. Se ainda o vês, tens uma cópia antiga: atualiza e reconstrói.

---

## A instalação/reconstrução demora imenso ou falha

A primeira construção descarrega **Chromium, Xvfb e ffmpeg** (para a via DLNA), que são pesados. É **normal** que a primeira vez demore vários minutos. Se falhar por espaço, liberta espaço no anfitrião e tenta de novo.

---

## A TV não liga

- Verifica se o `mac` da TV está correto.
- Ativa o **ligar pela rede** na TV: na LG, **«LG Connect Apps» / «Mobile TV On»**.
- A TV e o Home Assistant têm de estar na **mesma rede**. O pacote mágico não atravessa routers/VLANs sem configuração extra.

---

## O navegador não abre na TV (via webOS)

- Na **primeira vez** tens de **aceitar o aviso no ecrã da TV** (com o comando). Caso contrário não fica guardada nenhuma chave.
- Confirma que **«LG Connect Apps»** está ativo.
- Se mudaste de TV ou repuseste a chave, apaga `/data/claves.json` do suplemento e projeta de novo para reemparelhar.

---

## « Procurar TVs na rede » não encontra a TV

- O SSDP só vê dispositivos no **mesmo segmento de rede**. Se a tua TV está noutra VLAN/sub-rede, não aparecerá.
- Algumas TVs demoram a anunciar-se; tenta de novo depois de a ligar.
- Mesmo sem deteção, podes adicioná-la à mão em `tvs` com o seu `host` (IP) e `mac`.

---

## DLNA não reproduz (ecrã preto ou erro na TV)

- Muitas TVs LG **não reproduzem HLS** por DLNA. Na LG usa a via **`webos`** (`ruta_preferida: "webos"`), melhor de qualquer forma.
- A via DLNA destina-se a TVs sem navegador controlável.

---

## O suplemento não arranca depois de editar `run.sh`

Se editaste `run.sh` no Windows, pode ter ficado com fins de linha **CRLF**, o que parte o shebang `#!/usr/bin/with-contenv sh` (« not found »). Tem de estar em **LF**. O repositório inclui um `.gitattributes` que força LF no `run.sh`; se o editares à mão, guarda-o em LF.

---

## A integração regista « Detected blocking call » (SSL)

Corrigido na versão 2.1.1: o cliente webOS já não carrega certificados por omissão no event loop. Atualiza a integração (HACS → atualizar, ou copia a pasta de novo) e reinicia o Home Assistant.

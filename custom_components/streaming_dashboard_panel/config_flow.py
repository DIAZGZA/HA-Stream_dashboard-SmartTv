"""Configuración por interfaz (config_flow) de Streaming dashboard panel."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
)

from .const import (
    CONF_CLIENT_KEY,
    CONF_HOST,
    CONF_MAC,
    CONF_NAME,
    CONF_PANEL,
    DEFAULT_NAME,
    DOMAIN,
)
from .discovery import descubrir_tvs, listar_paneles
from .webos import ClienteWebos, EmparejamientoRechazado, WebosError

MANUAL = "__manual__"


def _paneles_selector(hass) -> SelectSelector:
    return SelectSelector(
        SelectSelectorConfig(
            options=[
                {"value": p["value"], "label": f'{p["label"]} ({p["value"]})'}
                for p in listar_paneles(hass)
            ],
            mode=SelectSelectorMode.DROPDOWN,
            custom_value=True,
        )
    )


class SdpConfigFlow(ConfigFlow, domain=DOMAIN):
    """Alta de una TV."""

    VERSION = 1

    def __init__(self) -> None:
        self._tvs: list[dict] = []

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errores: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            await self.async_set_unique_id(host)
            self._abort_if_unique_id_configured()
            # Emparejar: la TV pide permiso en pantalla la primera vez.
            cliente = ClienteWebos(host)
            try:
                client_key = await cliente.conectar()
            except EmparejamientoRechazado:
                errores["base"] = "pairing"
            except WebosError:
                errores["base"] = "cannot_connect"
            else:
                await cliente.cerrar()
                return self.async_create_entry(
                    title=user_input[CONF_NAME],
                    data={
                        CONF_HOST: host,
                        CONF_MAC: user_input.get(CONF_MAC, "").strip(),
                        CONF_NAME: user_input[CONF_NAME],
                        CONF_PANEL: user_input[CONF_PANEL],
                        CONF_CLIENT_KEY: client_key,
                    },
                )
            finally:
                await cliente.cerrar()

        if not self._tvs:
            self._tvs = await descubrir_tvs(self.hass)

        tv_opciones = [
            {"value": t["host"], "label": f'{t["nombre"]} — {t["host"]}'} for t in self._tvs
        ]

        datos = user_input or {}
        esquema = vol.Schema(
            {
                vol.Required(CONF_HOST, default=datos.get(CONF_HOST, "")): SelectSelector(
                    SelectSelectorConfig(
                        options=tv_opciones,
                        mode=SelectSelectorMode.DROPDOWN,
                        custom_value=True,
                    )
                ),
                vol.Required(CONF_NAME, default=datos.get(CONF_NAME, DEFAULT_NAME)): str,
                vol.Optional(CONF_MAC, default=datos.get(CONF_MAC, "")): TextSelector(),
                vol.Required(
                    CONF_PANEL, default=datos.get(CONF_PANEL, "/lovelace")
                ): _paneles_selector(self.hass),
            }
        )
        return self.async_show_form(
            step_id="user", data_schema=esquema, errors=errores
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return SdpOptionsFlow()


class SdpOptionsFlow(OptionsFlow):
    """Cambiar el panel por defecto o la MAC sin volver a emparejar."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)

        datos = {**self.config_entry.data, **self.config_entry.options}
        esquema = vol.Schema(
            {
                vol.Required(
                    CONF_PANEL, default=datos.get(CONF_PANEL, "/lovelace")
                ): _paneles_selector(self.hass),
                vol.Optional(CONF_MAC, default=datos.get(CONF_MAC, "")): TextSelector(),
            }
        )
        return self.async_show_form(step_id="init", data_schema=esquema)

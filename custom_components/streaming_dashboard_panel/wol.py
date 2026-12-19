"""Encender la TV con Wake-on-LAN (paquete mágico)."""

from __future__ import annotations

import socket


def normalizar_mac(mac: str) -> bytes:
    """"AA:BB:CC:DD:EE:FF" o "aabbccddeeff" -> 6 bytes."""
    limpia = mac.replace(":", "").replace("-", "").replace(".", "").strip()
    if len(limpia) != 12:
        raise ValueError(f"MAC no válida: {mac!r}")
    return bytes.fromhex(limpia)


def paquete_magico(mac: str) -> bytes:
    """6 bytes 0xFF seguidos de la MAC repetida 16 veces."""
    return b"\xff" * 6 + normalizar_mac(mac) * 16


def despertar(mac: str, broadcast: str = "255.255.255.255", puerto: int = 9) -> None:
    datos = paquete_magico(mac)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        for p in (puerto, 7):  # 9 es el habitual; 7 por si acaso
            s.sendto(datos, (broadcast, p))

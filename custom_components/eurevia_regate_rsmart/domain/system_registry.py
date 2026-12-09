"""Writable HVAC system device keys (reGATE device 0)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..lib.conversion import as_int

SYSTEM_NUMBER_KEYS = frozenset({"Heating_Mode", "PAC", "Mode"})

COOLING_PAC_VALUE = 1
HEATING_PAC_VALUE = 0


@dataclass(frozen=True, slots=True)
class SystemNumberSpec:
    mqtt_key: str
    suffix: str
    translation_key: str
    min_value: float
    max_value: float
    step: float


SYSTEM_NUMBER_SPECS: tuple[SystemNumberSpec, ...] = (
    SystemNumberSpec("Heating_Mode", "heating_mode", "system_heating_mode", 0, 3, 1),
    SystemNumberSpec("PAC", "pac", "system_pac", 0, 1, 1),
    SystemNumberSpec("Mode", "mode", "system_mode", 0, 3, 1),
)


def system_number_specs_for_keys(keys: frozenset[str] | set[str]) -> list[SystemNumberSpec]:
    return [spec for spec in SYSTEM_NUMBER_SPECS if spec.mqtt_key in keys]


SYSTEM_MODE_HEAT = 2
SYSTEM_MODE_COOL = 3


def resolve_cooling_active(system_payload: dict[str, Any]) -> bool:
    """Heat/cool axis from the system device payload.

    `Mode_FB` (the applied mode) wins; while the system is off it reads 0, so
    the selected `Mode` is used next; `PAC` is the last resort for hubs that
    publish neither.
    """
    for key in ("Mode_FB", "Mode"):
        mode = as_int(system_payload.get(key))
        if mode in (SYSTEM_MODE_HEAT, SYSTEM_MODE_COOL):
            return mode == SYSTEM_MODE_COOL
    if "Mode_FB" in system_payload:
        # A hub that reports its applied mode, currently off/auto: nothing is
        # cooling, and `PAC` is not the heat/cool axis on such hubs.
        return False
    return as_int(system_payload.get("PAC")) == COOLING_PAC_VALUE

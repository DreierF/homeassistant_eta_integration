"""Unit tests for utility functions."""

from typing import Any

from homeassistant.helpers.device_registry import DeviceInfo

from custom_components.eta_webservices.const import (
    DOMAIN,
    ENTRY_ID,
    TERMINAL_DEVICE_ID,
)
from custom_components.eta_webservices.utils import (
    create_device_info,
    endpoint_key,
    endpoint_key_from_unique_id,
    entity_unique_id,
    terminal_device_fields,
)


def _set_fields(info: DeviceInfo) -> dict[str, Any]:
    """Return the fields set in a DeviceInfo.

    Home Assistant 2026.12 made DeviceInfo a dataclass and deprecated reading it
    like a dict; up to 2026.11 it is a TypedDict without as_dict().
    """
    as_dict = getattr(info, "as_dict", None)
    return as_dict() if as_dict is not None else dict(info)


def test_create_device_info_with_device_name():
    """A functional block becomes its own device below the terminal."""
    info = _set_fields(
        create_device_info(
            {ENTRY_ID: "entry1", TERMINAL_DEVICE_ID: "terminal1"}, "Kessel"
        )
    )
    assert info["name"] == "Kessel"
    assert (DOMAIN, "entry1_Kessel") in info["identifiers"]
    assert info["via_device_id"] == "terminal1"
    assert "via_device" not in info
    assert info["manufacturer"] == "ETA"


def test_create_device_info_without_device_name():
    """Omitting device_name yields the terminal device itself."""
    info = _set_fields(create_device_info({ENTRY_ID: "entry1"}, None))
    assert info["name"] == "ETA"
    assert (DOMAIN, "entry1") in info["identifiers"]
    assert "via_device_id" not in info
    assert info["configuration_url"] == "https://www.meineta.at"


def test_terminal_device_fields_match_its_device_info():
    """The terminal is registered with the same fields its entities refer to."""
    assert terminal_device_fields("entry1") == _set_fields(
        create_device_info({ENTRY_ID: "entry1"}, None)
    )


def test_endpoint_key_is_derived_from_uri():
    """Keys depend only on the CAN address, not on host or menu names."""
    assert endpoint_key("/40/10021/0/0/12080") == "40_10021_0_0_12080"


def test_unique_id_round_trip():
    """The endpoint key can be recovered from an entity unique_id."""
    unique_id = entity_unique_id("entry1", "40_10021_0_0_12080_writable")
    assert unique_id == "entry1_40_10021_0_0_12080_writable"
    assert endpoint_key_from_unique_id("entry1", unique_id) == (
        "40_10021_0_0_12080_writable"
    )
    assert endpoint_key_from_unique_id("entry2", unique_id) is None

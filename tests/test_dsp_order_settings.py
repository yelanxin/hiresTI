import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from core.settings import CURRENT_SETTINGS_VERSION, DEFAULT_SETTINGS, load_settings, normalize_settings


def test_normalize_settings_accepts_custom_dsp_order():
    out = normalize_settings(
        {
            "settings_version": CURRENT_SETTINGS_VERSION,
            "dsp_order": ["tube", "peq", "widener", "convolver", "tape"],
        }
    )
    assert out["dsp_order"] == ["tube", "peq", "widener", "convolver", "tape"]


def test_normalize_settings_sanitizes_invalid_dsp_order_entries():
    out = normalize_settings(
        {
            "settings_version": CURRENT_SETTINGS_VERSION,
            "dsp_order": ["tube", "tube", "bogus", "peq"],
        }
    )
    assert out["dsp_order"] == ["tube", "peq", "convolver", "tape", "widener"]


def test_normalize_settings_rejects_booleans_for_int_fields():
    out = normalize_settings(
        {
            "settings_version": CURRENT_SETTINGS_VERSION,
            "volume": True,
            "remote_api_port": False,
            "viz_profile": True,
            "viz_effect": True,
            "viz_sync_device_offsets": {"usb-dac": True, "hdmi": -12},
        }
    )
    assert out["volume"] == DEFAULT_SETTINGS["volume"]
    assert out["remote_api_port"] == DEFAULT_SETTINGS["remote_api_port"]
    assert out["viz_profile"] == DEFAULT_SETTINGS["viz_profile"]
    assert out["viz_effect"] == DEFAULT_SETTINGS["viz_effect"]
    assert out["viz_sync_device_offsets"] == {"hdmi": -12}


def test_load_settings_does_not_share_mutable_defaults(tmp_path):
    missing = str(tmp_path / "missing.json")
    first = load_settings(missing)
    first["dsp_peq_bands"][0] = 6.0
    first["dsp_order"].append("extra")
    first["viz_sync_device_offsets"]["dac"] = 25

    second = load_settings(missing)
    assert second["dsp_peq_bands"][0] == 0.0
    assert second["dsp_order"] == ["peq", "convolver", "tape", "tube", "widener"]
    assert second["viz_sync_device_offsets"] == {}

# -*- coding: utf-8 -*-
"""OpenVpnManager - names and codes of the countries, and where a VPN comes out.

countries.json: names from Unicode CLDR. Flags in images/flags: flag-icons by Panayiotis Lipiridis, MIT licence.
No Enigma2 imports here.
"""
import json
import os
import re

from . import PLUGIN_PATH, current_language, engine

FILE = "country"  # in the folder of the VPN: the code of its country
_data = {}


def data():
    if not _data:
        try:
            with open(os.path.join(PLUGIN_PATH, "countries.json"), encoding="utf-8") as f:
                _data.update(json.load(f))
        except (OSError, ValueError):
            _data.update(codes={}, names={"en": {}})
    return _data


def valid(code):
    """The code in capital letters if there is a flag for it, or an empty string."""
    code = (code or "").strip().upper()
    code = {"UK": "GB"}.get(code, code)
    return code if code in data()["names"]["en"] else ""


def code_of(name):
    """From the English name written in the lists of the servers."""
    return data()["codes"].get((name or "").lower(), "")


def name_of(code, default=""):
    names = data()["names"]
    return names.get(current_language(), {}).get(code) or names["en"].get(code) or default


# the country written in the names of the providers
HINTS = (r"^\d+-\d+-([a-z]{2})\.cg-dialup\.net$", r"^([a-z]{2})\d+\.nordvpn\.com$",
         r"^([a-z]{2})(?:-[a-z]+)+\.(?:prod\.surfshark\.com|relays\.mullvad\.net)$",
         r"^([a-z]{2})\d*(?:-[a-z]+)*\d*\.(?:wg|gw)\.ivpn\.net$", r"^([a-z]{2})(?:-free)?-\d+\.protonvpn\.(?:net|com)$")


def of_profile(profile):
    for rx in HINTS:
        m = re.search(rx, profile.server.lower())
        if m and valid(m.group(1)):
            return valid(m.group(1))
    m = re.search(r"(?:^|[^A-Za-z])([A-Z]{2})(?:-FREE)?[-#]\d+", profile.name)  # Proton: NL-FREE-230
    # what the provider declares comes first, then what was seen from the internet
    return m and valid(m.group(1)) or valid(engine.read_text(os.path.join(profile.dir, FILE), 8))


def remember(profile, code):
    """Written once the VPN is on: the real country, seen from the internet."""
    code = valid(code)
    if code and code != engine.read_text(os.path.join(profile.dir, FILE), 8).strip():
        engine.write_private(os.path.join(profile.dir, FILE), code)
        return True
    return False

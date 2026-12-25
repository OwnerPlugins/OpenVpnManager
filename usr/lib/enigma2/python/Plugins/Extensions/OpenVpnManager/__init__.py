# -*- coding: utf-8 -*-
# OpenVpnManager - localization (gettext). Source language: English.
# Translations live in locale/<lang>/LC_MESSAGES/OpenVpnManager.mo
import gettext
import os

__author__ = "Lululla"
__license__ = "GPL-3.0"
__version__ = "2.1"
__build__ = ""  # shown next to the version; empty for the release

PluginLanguageDomain = "OpenVpnManager"
PLUGIN_PATH = os.path.dirname(os.path.abspath(__file__))
PluginLanguagePath = os.path.join(PLUGIN_PATH, "locale")
_catalog = [gettext.NullTranslations()]
_language = ["en"]


def localeInit():
    """Loads the catalog of the GUI language, without touching the language of other plugins."""
    try:
        from Components.Language import language
        lang = language.getLanguage() or "en"
    except Exception:
        lang = os.environ.get("LANGUAGE", "en")
    _language[0] = lang[:2]
    _catalog[0] = gettext.translation(PluginLanguageDomain, PluginLanguagePath,
                                      languages=[lang, lang[:2]], fallback=True)


def current_language():
    return _language[0]


def _(txt):
    if not txt:
        return txt
    t = _catalog[0].gettext(txt)
    return t if t != txt else gettext.gettext(txt)


localeInit()
try:
    from Components.Language import language
    language.addCallback(localeInit)
except Exception:
    pass

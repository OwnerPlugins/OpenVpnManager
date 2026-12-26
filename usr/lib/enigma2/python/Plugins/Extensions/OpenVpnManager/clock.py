# -*- coding: utf-8 -*-
"""OpenVpnManager - hours and days of the VPN. No Enigma2 imports here."""
import re

DAYS = ("all", "work", "weekend")


def minutes(text):
    """Minutes of the day of "HH:MM"; midnight if it is not valid."""
    m = re.match(r"^(\d{1,2}):(\d\d)$", text or "")
    return (int(m.group(1)) * 60 + int(m.group(2))) % 1440 if m else 0


def text_of(value):
    return "%02d:%02d" % divmod(value % 1440, 60)


def is_open(now, start, end, days):
    """now: struct_time. When the hours pass midnight, the day is the one they begin in."""
    def good(day):
        return days == "work" and day < 5 or days == "weekend" and day > 4 or days not in ("work", "weekend")
    m, a, b = now.tm_hour * 60 + now.tm_min, minutes(start), minutes(end)
    if a < b:
        return a <= m < b and good(now.tm_wday)
    return m >= a and good(now.tm_wday) or m < b and good((now.tm_wday - 1) % 7)

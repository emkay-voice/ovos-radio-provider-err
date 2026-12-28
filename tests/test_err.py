"""ERR's days and its archive, from made-up answers."""
import datetime
from zoneinfo import ZoneInfo

import pytest
from ovos_radio_provider_err import ERRProvider
from ovos_media_provider_radio.provider import fits

LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def at(*when):
    return int(datetime.datetime(*when, tzinfo=ZoneInfo("Europe/Tallinn")).timestamp())


def slot(start, end, name):
    return {"startTime": start, "endTime": end, "programName": name, "lead": ""}


def test_the_days():
    asked = []

    def get(address):
        asked.append(int(address.rsplit("/", 1)[1]))
        day = asked[-1]
        return {"data": {"channels": [{"nameId": "raadio2", "items": [slot(day + 7 * 3600, day + 8 * 3600, "R2 Eelhommik"), slot(day + 8 * 3600, day + 36 * 3600, "Marie Vaigla*")]}]}}
    p = ERRProvider()
    p.get = get
    start = at(2026, 12, 30) + 3600              # midnight in Denmark
    told = p.programmes(start, start + 86400, ["raadio2", "vikerraadio", "r2chill"])
    assert asked == [at(2026, 12, 30), at(2026, 12, 31)] and list(told) == ["raadio2", "vikerraadio"] and told["vikerraadio"] == []
    assert [(r.title, r.start, r.end) for r in told["raadio2"]][1:3] == [("Marie Vaigla", at(2026, 12, 30, 8), at(2026, 12, 31, 7)), ("R2 Eelhommik", at(2026, 12, 31, 7), at(2026, 12, 31, 8))]
    p.get = lambda address: {"data": {"channels": []}}
    with pytest.raises(ValueError):
        p.programmes(start + 10 * 86400, start + 11 * 86400, ["raadio2"])


def test_recordings():
    def episode(id_, when, sound=True):
        return {"id": id_, "heading": f"Rahva teenrid. {id_}", "combinedTime": when, "mediaIds": ["1"] if sound else None}

    asked = []

    def get(address):
        asked.append(address)
        if "/search/" in address:
            return {"data": {"results": [{"heading": "Neljas lugemine", "id": 2}, {"heading": "Rahva teenrid", "id": 1}]}}
        if "/archive/" in address:
            return {"activeYear": [{"data": [episode(9, at(2099, 1, 1)), episode(8, at(2026, 12, 26, 11), sound=False), episode(7, at(2026, 12, 25, 11)), episode(6, at(2026, 12, 18, 11)), episode(5, at(2026, 12, 11, 11))]}]}
        id_ = address.rsplit("/", 1)[1]
        return {"data": {"media": [{"src": {"hls": f"//vod.example/{id_}.m3u8"}, "restrictions": {"drm": id_ == "7", "geoBlock": False}}]}}
    p = ERRProvider()
    p.get = get
    found, = p.recordings("rahva teenrid", "da-DK")
    assert (found.title, found.url, str(found.day)) == ("Rahva teenrid. 6", "https://vod.example/6.m3u8", "2026-12-18")        # 7 is locked
    assert asked[1].endswith("/archive/1")
    found, = p.recordings("rahva teenrid", "da-DK", datetime.date(2026, 12, 10))
    assert str(found.day) == "2026-12-11" and any(a.endswith("/archive/1?year=2026&month=12") for a in asked)
    assert p.recordings("genstart", "da-DK") == []


def test_it_is_off_until_its_terms_are_read():
    assert sorted(ERRProvider.terms) == LANGS and all("eestiraadio.err.ee" in t and "KEXP" not in t for t in ERRProvider.terms.values())


def test_stations():
    stations = ERRProvider().stations("en-US", "EE")
    assert len({s.id for s in stations}) == len(stations) == 16 and not any(fits(s) for s in stations) and sum(s.main for s in stations) == 5

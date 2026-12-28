# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""ERR, Estonia's public broadcaster, for ovos-media-provider-radio: Vikerraadio, Raadio 2, Klassikaraadio, Raadio 4 and Raadio
Tallinn with their programmes, their music streams, and recordings.

All of it comes from the open API behind ERR's own radio site (eestiraadio.err.ee). ERR's terms allow copying for personal,
non-commercial use, so this provider is off until the user has read them (`terms`). A recording that ERR has locked, or that is
only for Estonia, is left alone.
"""
import datetime
import json
import time
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

from ovos_broadcast_guide import sure
from ovos_media_provider_radio.provider import Programme, RadioProvider, Station, fetch

SITE = "https://eestiraadio.err.ee"
#: every station's programmes for the day that begins at that second
PLAN = SITE + "/api/v1/getAllSchedule/{midnight}"
SERIES = SITE + "/api/v1/search/radio?page=1&limit=24&types[]=series&query={words}"
ARCHIVE = SITE + "/api/v1/radio/archive/{series}"
EPISODE = SITE + "/api/v1/getContent/{episode}"
STREAM = "https://live.err.ee/live/{name}"        # as on ERR's own site
ZONE = ZoneInfo("Europe/Tallinn")
#: says who is asking
AGENT = {"User-Agent": "ovos-radio-provider-err (+https://github.com/emkay-voice/ovos-radio-provider-err)"}
#: ERR's own name for it: (name, what else it is called)
STATIONS = {"vikerraadio": ("Vikerraadio", ["viker raadio", "err vikerraadio"]), "raadio2": ("Raadio 2", ["raadio kaks", "err raadio 2"]),
            "klassikaraadio": ("Klassikaraadio", ["klassika raadio", "err klassikaraadio"]), "raadio4": ("Raadio 4", ["raadio neli", "err raadio 4"]),
            "raadiotallinn": ("Raadio Tallinn", ["err raadio tallinn"])}
#: the streams with music only: they have no programmes
MUSIC = {"r2chill": "R2 Chill", "r2eesti": "R2 Eesti", "r2pop": "R2 Pop", "r2p": "R2 Rap", "r2rock": "R2 Rock", "r2alt": "R2 Alt", "klaraklassika": "Klara Klassika",
         "klarajazz": "Klara Jazz", "klaranostalgia": "Klara Nostalgia", "klarameditatsioon": "Klara Meditatsioon", "r4retro": "R4 Retro"}


def days(start, end):
    """The stations' own days that touch the time from `start` to `end`."""
    day, last = (datetime.datetime.fromtimestamp(t, ZONE).date() for t in (start, end - 1))
    return [day + datetime.timedelta(days=i) for i in range((last - day).days + 1)]


def read_day(answer):
    """{station: [Programme]} of one day. ERR puts a star after what is sent again."""
    return {c["nameId"]: [Programme(i["startTime"], i["programName"].rstrip("* "), i["endTime"], (i.get("lead") or "").strip())
                          for i in c.get("items") or [] if i.get("programName", "").rstrip("* ") and i.get("startTime") and i.get("endTime")]
            for c in answer["data"]["channels"]}


def in_order(programmes):
    """A programme lasts until the next one at the most: a day's last one can be said to last too long."""
    rows = [p for _, p in sorted({p.start: p for p in programmes}.items())]
    for p, following in zip(rows, rows[1:]):
        p.end = min(p.end, following.start)
    return rows


def read_sound(answer):
    """The address of an episode's recording; "" when ERR has locked it or keeps it in Estonia."""
    for m in answer["data"].get("media") or []:
        limits, address = m.get("restrictions") or {}, (m.get("src") or {}).get("hls") or ""
        if address.startswith("//") and not limits.get("drm") and not limits.get("geoBlock"):
            return "https:" + address
    return ""


class ERRProvider(RadioProvider):
    name, title = "err", "ERR (Estonia)"
    why = "The open API behind ERR's own radio site; its terms allow copying for personal, non-commercial use."
    terms = json.loads((Path(__file__).parent / "terms.json").read_text(encoding="utf-8"))
    days = 1
    browser = False
    get = staticmethod(lambda address: json.loads(fetch(address, **AGENT)))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._seen = {}

    def _day(self, day):
        """One day of every station, read once an hour at most: a day here is part of two days there."""
        made, said = self._seen.get(day, (0, None))
        if time.time() - made > 3600:
            midnight = int(datetime.datetime.combine(day, datetime.time(), ZONE).timestamp())
            said = read_day(self.get(PLAN.format(midnight=midnight)))
            self._seen[day] = (time.time(), said)
        return said

    def stations(self, lang, country):
        sender = "Eesti Rahvusringhääling (ERR)"
        return [Station(id_, name, sender, STREAM.format(name=f"{id_}.m3u8"), list(says), f"{SITE}/{id_}") for id_, (name, says) in STATIONS.items()] + \
            [Station(id_, name, sender, STREAM.format(name=f"{id_}.m3u8?short=true"), [], SITE, main=False) for id_, name in MUSIC.items()]

    def programmes(self, start, end, stations):
        told = [self._day(day) for day in days(start, end)]
        if not any(told):
            raise ValueError("ERR told of no programmes")
        return {s: in_order([p for day in told for p in day.get(s, [])]) for s in stations if s in STATIONS}

    def recordings(self, words, lang, day=None):
        """The days are Estonia's. The archive is by the month, and only the episode asked for is looked up."""
        series = [(sure(words, s["heading"]), s["id"]) for s in self.get(SERIES.format(words=quote(words)))["data"]["results"]]
        best = max((alike for alike, _ in series), default=0)
        if best < 0.7:
            return []
        now = time.time()
        near = [day + datetime.timedelta(days=d) for d in (-7, 7)] if day else []
        months = [f"?year={y}&month={m}" for y, m in dict.fromkeys((d.year, d.month) for d in near) if (y, m) <= datetime.datetime.now(ZONE).timetuple()[:2]] or [""]
        episodes = {}
        for id_ in [id_ for alike, id_ in series if alike == best][:2]:        # two stations can have a programme of the same name
            for month in months:
                for told in self.get(ARCHIVE.format(series=id_) + month).get("activeYear") or []:
                    episodes.update({e["id"]: (e["combinedTime"], e["heading"], e["id"]) for e in told.get("data") or []
                                     if e.get("mediaIds") and e["combinedTime"] <= now})
        rows = [(datetime.datetime.fromtimestamp(at, ZONE), title, id_) for at, title, id_ in sorted(episodes.values(), reverse=True)]
        if day:
            rows.sort(key=lambda r: abs(r[0].date() - day))
        for at, title, id_ in rows[:3]:                    # one can be locked
            url = read_sound(self.get(EPISODE.format(episode=id_)))
            if url:
                return [Programme(int(at.timestamp()), title, url=url, day=at.date())]
        return []

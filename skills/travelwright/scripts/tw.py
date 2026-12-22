#!/usr/bin/env python3
"""travelwright tw.py: booking emails to trip.json, trip.json to a dated checklist.

Standard library only (Python 3.9+). Prints JSON unless told to write a file.

  tw.py extract <email.json>... [-o trip.json]   flights, hotels, cars, rides from saved emails
  tw.py events  <trip.json> --people <dir>       birthdays and US holidays inside the trip dates
  tw.py render  <trip.json> [--people <dir>] [-o checklist.md] [--today YYYY-MM-DD]
                                                 the trip as a dated checklist
  tw.py stops   <plan.json> [--md] [-o file]     compare overnight stops on a multi-day drive

An email JSON file is either one message or a list of them. Each message may be the Gmail
connector's get_message output or a plain {"subject", "from", "date", "body"} object; HTML
bodies are stripped to text. Nothing leaves the machine.
"""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.parse

MONTHS = {m: i for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
AIRLINES = {"AA": "American", "UA": "United", "DL": "Delta", "WN": "Southwest", "B6": "JetBlue",
            "AS": "Alaska", "NK": "Spirit", "F9": "Frontier", "HA": "Hawaiian", "SY": "Sun Country",
            "AC": "Air Canada", "BA": "British Airways", "LH": "Lufthansa", "AF": "Air France"}
AIRLINE_NAMES = {v.lower(): k for k, v in AIRLINES.items()}
HOTEL_WORDS = re.compile(r"\b(hotel|inn|suites|resort|lodge|airbnb|vrbo|check-?in|check-?out)\b", re.I)
CAR_WORDS = re.compile(r"\b(rental car|car rental|pick-?up location|hertz|avis|enterprise|national|budget|alamo|sixt|thrifty|dollar rent)\b", re.I)
RIDE_WORDS = re.compile(r"\b(uber|lyft|car service|shuttle|limo|chauffeur|blacklane|carmel)\b", re.I)
FLIGHT_WORDS = re.compile(r"\b(flight|depart|boarding|itinerary|seat|terminal|gate)\b", re.I)
CONF = re.compile(r"(?i:confirmation|record locator|booking|reservation|conf\.?)\s*(?i:code|number|no\.?|id|#)?\s*[:#]?\s*([A-Z0-9]{5,12})\b")
FLIGHT_NO = re.compile(r"\b(" + "|".join(AIRLINES) + r")\s?(\d{1,4})\b")
IATA = re.compile(r"\b([A-Z]{3})\b")
NOT_IATA = {"THE", "AND", "FOR", "YOU", "ARE", "NOT", "ALL", "PDT", "PST", "EST", "EDT", "CST", "CDT",
            "MST", "MDT", "USD", "PM", "AM", "SAT", "SUN", "MON", "TUE", "WED", "THU", "FRI", "JAN",
            "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC", "TSA", "FAQ",
            "WIFI", "APP", "NEW", "VIA", "PRE", "CHK", "ONE", "TWO", "QTY", "TAX", "FEE", "PNR"}
TIME = re.compile(r"\b(\d{1,2}:\d{2}\s?(?:[AaPp]\.?[Mm]\.?)?)")
PHONE = re.compile(r"\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")
PHONE11 = re.compile(r"\b1\d{10}\b")  # '19995550100' as some hotel mails print it
IATA_LINE = re.compile(r"^\s*([A-Z]{3})\s*$", re.M)
TIME_LINE = re.compile(r"^\s*(\d{1,2}:\d{2}\s?[AaPp]\.?[Mm]\.?)\s*$", re.M)
ADDRESS = re.compile(r"\b\d{1,6}\s+[A-Z0-9][\w.' -]{2,40}?\s(?:St|Street|Rd|Road|Ave|Avenue|Blvd|Boulevard|Dr|Drive|Ln|Lane|Way|Pl|Place|Pkwy|Parkway|Hwy|Highway|Ct|Court)\b\.?[^\n]{0,60}?\b[A-Z]{2}\s\d{5}\b")


def strip_html(s):
    s = re.sub(r"(?is)<(script|style).*?</\1>", " ", s)
    s = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|td|li|h\d)>", "\n", s)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t ]+", " ", s)
    return re.sub(r"\n\s*\n+", "\n", s).strip()


def message_parts(m):
    """Return subject, sender, date, body text for the shapes the Gmail connector and users give."""
    if "payload" in m:  # raw Gmail API shape
        hdr = {h["name"].lower(): h["value"] for h in m["payload"].get("headers", [])}
        body = m.get("snippet", "")
        def walk(p):
            out = []
            data = p.get("body", {}).get("data")
            if data:
                import base64
                out.append(base64.urlsafe_b64decode(data + "==").decode("utf-8", "replace"))
            for c in p.get("parts", []) or []:
                out += walk(c)
            return out
        body = "\n".join(walk(m["payload"])) or body
        return hdr.get("subject", ""), hdr.get("from", ""), hdr.get("date", ""), body
    get = lambda *ks: next((m[k] for k in ks if isinstance(m.get(k), str) and m.get(k)), "")
    body = get("body", "text", "plainText", "plain_text", "content", "htmlBody", "html", "snippet")
    return get("subject", "Subject"), get("from", "sender", "From"), get("date", "Date", "internalDate"), body


def load_messages(path):
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        for k in ("messages", "results", "items"):
            if isinstance(data.get(k), list):
                data = data[k]
                break
        else:
            data = [data]
    return data


def parse_date(s, year_hint=None):
    """Parse '2026-11-21', 'Nov 21, 2026', 'Saturday, November 21', '11/21/2026'. Return ISO or None."""
    s = s.strip()
    m = re.search(r"\b(20\d\d)-(\d\d)-(\d\d)\b", s)
    if m:
        return "%s-%s-%s" % m.groups()
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(20\d\d|\d\d)\b", s)
    if m:
        mo, d, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        y = y + 2000 if y < 100 else y
        return _iso(y, mo, d)
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})(?!\d)(?:st|nd|rd|th)?(?:,?\s+(20\d\d))?", s, re.I)
    if m:
        y = int(m.group(3)) if m.group(3) else year_hint
        return _iso(y, MONTHS[m.group(1).lower()[:3]], int(m.group(2))) if y else None
    m = re.search(r"\b(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?(?:\s+(20\d\d))?", s, re.I)
    if m:
        y = int(m.group(3)) if m.group(3) else year_hint
        return _iso(y, MONTHS[m.group(2).lower()[:3]], int(m.group(1))) if y else None
    return None


def _iso(y, mo, d):
    try:
        return dt.date(y, mo, d).isoformat()
    except ValueError:
        return None


def year_of(datestr):
    m = re.search(r"\b(20\d\d)\b", datestr or "")
    if m:
        return int(m.group(1))
    if (datestr or "").isdigit():  # internalDate in ms
        return dt.datetime.utcfromtimestamp(int(datestr) / 1000).year
    return dt.date.today().year


def dates_in(text, year):
    seen, out = set(), []
    for m in re.finditer(r"(?:\b20\d\d-\d\d-\d\d\b|\b\d{1,2}/\d{1,2}/(?:20)?\d\d\b|\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2}(?!\d)(?:st|nd|rd|th)?(?:,?\s+20\d\d)?|\b\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?(?:\s+20\d\d)?)", text, re.I):
        d = parse_date(m.group(0), year)
        if d and d not in seen:
            seen.add(d)
            out.append((m.start(), d))
    return out


def date_near(text, pos, year, window=300):
    before, after = None, None
    for p, d in dates_in(text, year):
        if p <= pos and pos - p <= window:
            before = d
        elif p > pos and after is None:
            after = d
    return before or after


def first(rx, text, group=1):
    m = rx.search(text)
    return m.group(group).strip() if m else None


def labelled(text, *labels, rx=None):
    for lab in labels:
        m = re.search(lab + r"\s*[:\-]?\s*([^\n]{3,80})", text, re.I)
        if m:
            val = m.group(1).strip()
            if rx:
                mm = rx.search(val)
                if mm:
                    return mm.group(0)
                continue
            return val
    return None


def _vertical_leg(text, m, end):
    """Stacked layout (American's plain text): origin code, city, time on their own lines, then
    the flight number alone on a line, then destination code, city, time. (from, to, dep, arr) or None."""
    ls = text.rfind("\n", 0, m.start()) + 1
    le = text.find("\n", m.end())
    le = len(text) if le < 0 else le
    if text[ls:le].strip() != m.group(0).strip():
        return None
    before, after = text[max(0, ls - 160): ls], text[le: min(end, le + 200)]
    o, d = IATA_LINE.findall(before), IATA_LINE.findall(after)  # alone on a line: SAT is San Antonio
    if not o or not d:
        return None
    tb, ta = TIME_LINE.findall(before), TIME_LINE.findall(after)
    return o[-1], d[0], (tb[-1].strip() if tb else None), (ta[0].strip() if ta else None)


def extract_flights(text, year, conf, source):
    legs, seen = [], set()
    matches = list(FLIGHT_NO.finditer(text))
    for k, m in enumerate(matches):
        key = (m.group(1), m.group(2))
        if key in seen:
            continue
        seen.add(key)
        end = matches[k + 1].start() if k + 1 < len(matches) else len(text)
        v = _vertical_leg(text, m, end)
        if v:
            frm, to, dep, arr = v
        else:
            seg = text[m.start(): m.start() + 260]
            codes = [c for c in IATA.findall(seg) if c not in NOT_IATA and c not in AIRLINES]
            times = TIME.findall(seg)
            frm, to = (codes[0] if codes else None), (codes[1] if len(codes) > 1 else None)
            dep = times[0].strip() if times else None
            arr = times[1].strip() if len(times) > 1 else None
        legs.append({
            "kind": "flight", "airline": AIRLINES[m.group(1)], "flight": "%s %s" % key,
            "date": date_near(text, m.start(), year),
            "from": frm, "to": to, "depart": dep, "arrive": arr,
            "confirmation": conf, "source": source, "verified": False})
    return legs


def extract_stay(text, year, conf, source, subject):
    cin = labelled(text, r"check-?in(?: date)?", r"arrival(?: date)?", r"arriving")
    cout = labelled(text, r"check-?out(?: date)?", r"departure(?: date)?", r"departing")
    name = None
    for line in [subject] + text.split("\n")[:40]:
        mm = re.search(r"([A-Z][\w&'.-]*(?:\s+[A-Z&][\w&'.-]*){0,7}\s(?:Hotel|Inn|Suites|Resort|Lodge)(?:[\w &'.-]{0,40})?)", line)
        if mm:
            name = re.sub(r"\s+", " ", mm.group(1)).strip(" -")
            name = re.sub(r"\s+(?:is|has been)\s+(?:conf|book|reserv)\w*.*$", "", name, flags=re.I)
            break
    if not (cin and parse_date(cin, year)) or not (cout and parse_date(cout, year)):
        # 'Dates  21 Nov 2026 *- * 27 Nov 2026' (IHG) when the labels carry only times
        d1 = r"(\d{1,2}\s+[A-Za-z]{3,9}\.?\s+20\d\d|[A-Za-z]{3,9}\.?\s+\d{1,2},?\s+20\d\d)"
        rng = re.search(d1 + r"[\s*]*[-–][\s*]*" + d1, text)
        if rng and parse_date(rng.group(1), year) and parse_date(rng.group(2), year):
            cin, cout = rng.group(1), rng.group(2)
    tin = re.search(r"check[- ]?in[^\n]{0,40}?(\d{1,2}(?::\d{2})?\s?[AaPp][Mm])", text, re.I)
    tout = re.search(r"check[- ]?out[^\n]{0,40}?(\d{1,2}(?::\d{2})?\s?[AaPp][Mm])", text, re.I)
    return {"kind": "stay", "name": name or (subject[:80] if subject else None),
            "check_in": parse_date(cin, year) if cin else None, "check_out": parse_date(cout, year) if cout else None,
            "check_in_time": tin.group(1) if tin else None, "check_out_time": tout.group(1) if tout else None,
            "address": first(ADDRESS, text, 0) or address_block(text),
            "phone": first(PHONE, text, 0) or first(PHONE11, text, 0),
            "confirmation": conf, "source": source, "verified": False}


def address_block(text):
    """'Address:' followed by street, city, state and zip on separate lines, link lines between."""
    m = re.search(r"\baddress\s*:\s*\n", text, re.I)
    if not m:
        return None
    parts = []
    for line in text[m.end(): m.end() + 2000].split("\n"):
        line = line.strip().rstrip(",").strip()
        if not line or line.startswith("<") or line.startswith("[image"):
            continue
        parts.append(line)
        if re.search(r"\b\d{5}\b", line) or len(parts) >= 5:
            break
    val = re.sub(r"\s+", " ", " ".join(parts))
    return val if re.search(r"\b[A-Z]{2}\s+\d{5}\b", val) else None


def extract_car(text, year, conf, source):
    pu = labelled(text, r"pick-?up(?: date| time)?")
    do = labelled(text, r"(?:drop-?off|return)(?: date| time)?")
    company = first(re.compile(r"\b(Hertz|Avis|Enterprise|National|Budget|Alamo|Sixt|Thrifty|Dollar)\b"), text)
    return {"kind": "car", "company": company, "pickup": parse_date(pu, year) if pu else None,
            "dropoff": parse_date(do, year) if do else None, "confirmation": conf, "source": source, "verified": False}


def extract_ride(text, year, conf, source):
    when = date_near(text, 0, year, window=10**6)
    company = first(re.compile(r"\b(Uber|Lyft|Blacklane|Carmel|shuttle|car service)\b", re.I), text)
    paid = bool(re.search(r"\b(paid|charged|receipt|total charged|prepaid)\b", text, re.I))
    return {"kind": "ride", "company": company, "date": when, "paid": paid,
            "confirmation": conf, "source": source, "verified": False}


def extract(paths):
    items, skipped = [], []
    for path in paths:
        for i, m in enumerate(load_messages(path)):
            subject, sender, date, body = message_parts(m)
            text = strip_html(body) if "<" in body and ">" in body else body
            whole = subject + "\n" + text
            year = year_of(date)
            conf = first(CONF, whole)
            source = "%s#%d %s" % (os.path.basename(path), i, subject[:60])
            got = []
            if FLIGHT_NO.search(whole) and FLIGHT_WORDS.search(whole):
                got += extract_flights(whole, year, conf, source)
            # hotel mails advertise 'Car rental': a stay wins over car and ride words
            is_stay = re.search(r"check[- ]?in|check[- ]?out", whole, re.I)
            if not got and CAR_WORDS.search(whole) and not is_stay:
                got.append(extract_car(whole, year, conf, source))
            if not got and RIDE_WORDS.search(whole) and not is_stay:
                got.append(extract_ride(whole, year, conf, source))
            if not got and HOTEL_WORDS.search(whole):
                got.append(extract_stay(whole, year, conf, source, subject))
            if got:
                items += got
            else:
                skipped.append(source)
    dates = [d for it in items for d in (it.get("date"), it.get("check_in"), it.get("check_out"),
                                         it.get("pickup"), it.get("dropoff")) if d]
    return {"trip": {"start": min(dates) if dates else None, "end": max(dates) if dates else None},
            "items": items, "skipped": skipped,
            "note": "Every item is unverified until checked against the email; read the source before relying on it."}


# ---- events: birthdays and holidays inside the trip ----

def nth_weekday(y, mo, weekday, n):
    d = dt.date(y, mo, 1)
    d += dt.timedelta(days=(weekday - d.weekday()) % 7)
    if n > 0:
        return d + dt.timedelta(weeks=n - 1)
    last = dt.date(y, mo + 1, 1) - dt.timedelta(days=1) if mo < 12 else dt.date(y, 12, 31)
    return last - dt.timedelta(days=(last.weekday() - weekday) % 7)


def easter(y):
    """Easter Sunday, Gregorian (anonymous algorithm, Meeus 1991): most shops and many restaurants close."""
    a, b, c = y % 19, y // 100, y % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    n = h + k - 7 * m + 114
    return dt.date(y, n // 31, n % 31 + 1)


def us_holidays(y):
    return {
        dt.date(y, 1, 1): "New Year's Day", nth_weekday(y, 1, 0, 3): "Martin Luther King Jr. Day",
        nth_weekday(y, 2, 0, 3): "Presidents' Day", nth_weekday(y, 5, 0, -1): "Memorial Day",
        dt.date(y, 6, 19): "Juneteenth", dt.date(y, 7, 4): "Independence Day",
        nth_weekday(y, 9, 0, 1): "Labor Day", nth_weekday(y, 10, 0, 2): "Columbus Day / Indigenous Peoples' Day",
        easter(y): "Easter Sunday", dt.date(y, 10, 31): "Halloween", dt.date(y, 11, 11): "Veterans Day",
        nth_weekday(y, 11, 3, 4): "Thanksgiving", nth_weekday(y, 11, 3, 4) + dt.timedelta(days=1): "Black Friday",
        dt.date(y, 12, 24): "Christmas Eve", dt.date(y, 12, 25): "Christmas Day", dt.date(y, 12, 31): "New Year's Eve",
    }


def read_birthdays(people_dir):
    out = []
    if not people_dir or not os.path.isdir(people_dir):
        return out
    for fn in sorted(os.listdir(people_dir)):
        if not fn.endswith(".md"):
            continue
        with open(os.path.join(people_dir, fn), "r", encoding="utf-8") as f:
            text = f.read()
        name = (re.search(r"^#\s+(.+)$", text, re.M) or [None, fn[:-3]])[1].strip()
        m = re.search(r"^\s*[-*]?\s*(?:birthdate|birthday|born|dob)\s*:\s*(.+)$", text, re.I | re.M)
        if not m or m.group(1).strip().startswith("?"):
            continue
        raw = m.group(1)
        full = re.search(r"\b(19\d\d|20\d\d)-(\d\d)-(\d\d)\b", raw)
        if full:
            out.append({"name": name, "month": int(full.group(2)), "day": int(full.group(3)), "year": int(full.group(1))})
            continue
        md = re.search(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})", raw, re.I)
        if md:
            out.append({"name": name, "month": MONTHS[md.group(1).lower()[:3]], "day": int(md.group(2)), "year": None})
    return out


def events(trip, people_dir):
    start, end = trip["trip"].get("start"), trip["trip"].get("end")
    if not (start and end):
        return []
    s, e = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    out = []
    for y in range(s.year, e.year + 1):
        for d, name in us_holidays(y).items():
            if s <= d <= e:
                out.append({"date": d.isoformat(), "event": name, "kind": "holiday"})
        for b in read_birthdays(people_dir):
            try:
                d = dt.date(y, b["month"], b["day"])
            except ValueError:
                if (b["month"], b["day"]) != (2, 29):
                    continue
                d = dt.date(y, 2, 28)  # born on 29 February: celebrated on the 28th in a common year
            if s <= d <= e:
                age = " (turns %d)" % (y - b["year"]) if b["year"] else ""
                out.append({"date": d.isoformat(), "event": "%s's birthday%s" % (b["name"], age), "kind": "birthday"})
    return sorted(out, key=lambda x: x["date"])


# ---- render ----

def day(iso):
    return dt.date.fromisoformat(iso).strftime("%a %b %d").replace(" 0", " ") if iso else "date unknown"


# Large US airports; a trip whose every flight code is here counts as domestic.
US_AIRPORTS = set("""ATL LAX ORD DFW DEN JFK SFO SEA LAS MCO EWR CLT PHX IAH MIA BOS MSP FLL DTW PHL LGA BWI SLC
SAN IAD DCA MDW TPA PDX HNL AUS BNA DAL STL HOU OAK SJC SMF MSY RDU SNA MCI SAT CLE PIT IND CMH CVG
RSW JAX OGG ABQ BUR ONT BDL MKE OMA TUL OKC ELP BOI ANC RNO PBI MEM RIC ORF CHS SAV BUF ALB SYR ROC
HPN ISP PVD MHT PWM BTV SDF LIT BHM GSP TUS SJU""".split())


def hm(minutes):
    """520 -> '8 h 40 min'; None -> '?'."""
    if minutes is None:
        return "?"
    h, m = divmod(int(round(minutes)), 60)
    return ("%d h %02d min" % (h, m)) if h else ("%d min" % m)


def is_abroad(trip):
    """trip['abroad'] wins when set; else any flight code outside US_AIRPORTS counts, and so does a trip
    with neither flights nor drive legs."""
    if trip.get("abroad") is not None:
        return bool(trip["abroad"])
    codes = [c for i in trip["items"] if i["kind"] == "flight" for c in (i.get("from"), i.get("to")) if c]
    if not codes and any(i["kind"] == "drive" for i in trip["items"]):
        return False  # a road trip with no flights: set "abroad": true by hand for a border crossing
    return not codes or any(c not in US_AIRPORTS for c in codes)


def render(trip, people_dir=None, today=None):
    today = today or dt.date.today().isoformat()
    t = trip["trip"]
    lines = ["# Trip checklist (%s to %s)" % (day(t.get("start")), day(t.get("end"))), "",
             "Built %s from booking emails. Lines marked (unverified) came from text matching; check them against the email." % today, ""]
    ev = trip.get("events") or events(trip, people_dir)
    if ev:
        lines += ["## Inside the trip dates", ""] + ["- **%s**: %s" % (day(e["date"]), e["event"]) for e in ev] + [""]
    lines += ["## Logistics (from email)", ""]
    for it in trip["items"]:
        flag = "" if it.get("verified") else " (unverified)"
        k = it["kind"]
        if k == "flight":
            lines.append("- %s: %s %s %s to %s, departs %s, arrives %s; confirmation %s%s" % (
                day(it.get("date")), it.get("airline"), it.get("flight"), it.get("from") or "?", it.get("to") or "?",
                it.get("depart") or "?", it.get("arrive") or "?", it.get("confirmation") or "?", flag))
        elif k == "stay":
            lines.append("- Stay: %s, %s to %s (check-in %s, check-out %s); %s; phone %s; confirmation %s%s" % (
                it.get("name") or "?", day(it.get("check_in")), day(it.get("check_out")), it.get("check_in_time") or "?",
                it.get("check_out_time") or "?", it.get("address") or "address not found", it.get("phone") or "?",
                it.get("confirmation") or "?", flag))
        elif k == "car":
            lines.append("- Car: %s, pick up %s, return %s; confirmation %s%s" % (
                it.get("company") or "?", day(it.get("pickup")), day(it.get("dropoff")), it.get("confirmation") or "?", flag))
        elif k == "ride":
            lines.append("- Ride: %s on %s, %s%s" % (it.get("company") or "?", day(it.get("date")),
                                                     "already paid" if it.get("paid") else "payment not seen", flag))
        elif k == "drive":
            miles = " (%s mi)" % it["miles"] if it.get("miles") else ""
            lines.append("- %s: Drive %s to %s, %s%s, leave %s%s" % (
                day(it.get("date")), it.get("from") or "?", it.get("to") or "?", hm(it.get("minutes")), miles,
                it.get("depart") or "?", flag))
    first_flight = next((i for i in trip["items"] if i["kind"] == "flight" and i.get("date")), None)
    flying = any(i["kind"] == "flight" for i in trip["items"])
    driving = any(i["kind"] == "drive" for i in trip["items"])
    lines += ["", "## Today (%s)" % day(today), ""]
    if first_flight:
        lines.append("- [ ] Check in online 24 hours before %s %s; save boarding passes offline." % (first_flight["flight"], day(first_flight["date"])))
    check_ins = {i.get("check_in") for i in trip["items"] if i["kind"] == "stay"}
    late = [i for i in trip["items"] if i["kind"] == "flight" and i.get("date") in check_ins
            and (i.get("arrive") or "").upper().replace(".", "").endswith("PM")
            and re.match(r"(1[01]|9):", i.get("arrive") or "")]
    if late:
        lines.append("- [ ] Late arrival: call the stay and ask them to hold the room (a no-show can cancel the rest).")
    for e in ev:
        if e["kind"] == "birthday":
            lines.append("- [ ] %s: gift packed or shipped, plan for the day." % e["event"])
    abroad = is_abroad(trip)
    lines.append("- [ ] Count every daily medicine for the trip length plus spares; leave school-only ones home.")
    if abroad:
        lines.append("- [ ] Flying abroad with controlled medicines (ADHD stimulants, strong painkillers)? Japan: do not carry amphetamine medicines at all, even with a prescription; others need a permit ahead. UAE: amphetamine and other ADHD stimulant medicines are allowed (Schedule II) up to the stay or one month's supply, whichever is less, with the prescription and an attested medical report; get e-approval before the trip.")
    if driving:
        lines.append("- [ ] Road trip: fill the tank the night before, check tyres and fluids, and plan a stop about every 2 hours with children.")
        lines.append("- [ ] Driving east loses an hour at each time-zone line: work back from the arrival time in the destination's zone (tw.py stops does it).")
        if any(i["kind"] == "stay" for i in trip["items"]):
            lines.append("- [ ] Overnight stop: photo ID and the card used to book at check-in (some resorts want the adult checking in to be 21 or over); confirm the pool is open that night before promising a swim.")
    if flying or not driving:
        lines.append("- [ ] IDs: every adult (18+) needs a REAL ID or passport for domestic flights; without one TSA ConfirmID costs $45 per adult (pay.gov, valid 10 days, may still be refused); an ID up to two years past its date is accepted. Children under 18 with an adult need no ID domestically.")
    if abroad:
        lines.append("- [ ] Abroad: a passport for every traveller, children included; check its expiry against the destination's rule (many want 6 months left). A child's passport (under 16) lasts 5 years and renewing needs both parents in person. Entry permits: the UK wants an ETA for each traveller, babies included (gov.uk); ETIAS for Europe is not running yet, do not pay anyone for one.")
    lines += ["- [ ] Download shows, games and offline maps.", "",
              "## Carry-on" if flying or not driving else "## In the car", "",
              "- [ ] IDs, boarding passes, chargers, medicines in original bottles, snacks, a change of clothes per child." if flying or not driving
              else "- [ ] Chargers, medicines in original bottles, snacks, water, a change of clothes per child; an overnight bag on top so the rest stays packed, swimsuits in it if the stop has a pool.", "",
              "## Clothes", "", "- [ ] Check the forecast the morning you leave (weather.gov); say so if no forecast exists yet.", "",
              "## Per person", "", "- [ ] One line per traveller from their FamilyTree page: medicines, diet, sensory needs, car seat by age at travel.", "",
              "## Open questions", ""]
    for it in trip["items"]:
        missing = [k for k, v in it.items() if v is None and k not in ("verified",)]
        if missing:
            label = it.get("flight") or it.get("name") or it.get("company") or (
                "%s to %s" % (it.get("from") or "?", it.get("to") or "?") if it["kind"] == "drive" else "")
            lines.append("- %s %s: not found in email: %s" % (it["kind"], label, ", ".join(missing)))
    return "\n".join(lines).rstrip() + "\n"


# ---- stops: compare overnight stops on a multi-day drive ----

SWIM_HIGH_F = 75  # below this expected high an outdoor pool does not count as a pool
COLD_MONTHS = {11, 12, 1, 2, 3}  # no high given: assume too cold for an outdoor pool (northern winter)


def _zone(place):
    """A tzinfo from utc_offset (hours on the travel date) or, where tz data is installed, tz."""
    if place.get("utc_offset") is not None:
        return dt.timezone(dt.timedelta(hours=float(place["utc_offset"])))
    if place.get("tz"):
        try:
            from zoneinfo import ZoneInfo
            return ZoneInfo(place["tz"])
        except Exception:
            raise ValueError("%s: time zone %r is not available here; give utc_offset in hours instead"
                             % (place.get("name") or "place", place["tz"]))
    raise ValueError("%s: give utc_offset (hours from UTC on the travel date) or tz" % (place.get("name") or "place"))


def _local(iso, place):
    return dt.datetime.fromisoformat(iso).replace(tzinfo=_zone(place))


def clock(d):
    return "%s %d, %d:%02d %s" % (d.strftime("%a %b"), d.day, d.hour % 12 or 12, d.minute, "AM" if d.hour < 12 else "PM")


def maps_url(a, b):
    """A Google Maps directions page; open it in a browser and read the time and miles."""
    return "https://www.google.com/maps/dir/%s/%s" % (urllib.parse.quote_plus(a), urllib.parse.quote_plus(b))


def _hhmm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def _pool_checks(c, plan, night, arrive, flags, out):
    """Pool rules. An outdoor pool in cold weather is not a pool: rule the stop out instead of flagging it."""
    needs = plan.get("needs") or {}
    p = c.get("pool") or {}
    kind = p.get("type")
    if kind == "none":
        out.append("no pool")
    elif kind is None:
        flags.append("pool type (indoor or outdoor) not confirmed on the hotel's own page")
    elif kind == "outdoor":
        high = c.get("expected_high_f", plan.get("expected_high_f"))
        cold = high < SWIM_HIGH_F if high is not None else (night is not None and night.month in COLD_MONTHS)
        if cold and not needs.get("outdoor_pool_ok"):
            why = "expected high %s F" % high if high is not None else "a cold month"
            out.append("outdoor pool only and %s: not a pool stop in that weather%s" % (
                why, ", heated or not" if p.get("heated") else ""))
        elif high is None:
            flags.append("outdoor pool: give expected_high_f for the night before counting it")
    if kind in ("indoor", "outdoor", "both"):
        if p.get("open_on_date") is False:
            out.append("pool closed on the date")
        elif p.get("open_on_date") is None:
            flags.append("pool hours on the date not confirmed (seasonal and holiday closures)")
        if needs.get("kids"):
            if p.get("kids") is False:
                out.append("children not allowed in the pool")
            elif p.get("kids") is None:
                flags.append("children in the pool not confirmed")
        if p.get("closes") and arrive is not None:
            left = _hhmm(p["closes"]) - (arrive.hour * 60 + arrive.minute)
            if left <= 0:
                flags.append("arrives after the pool closes (%s)" % p["closes"])
            elif left < 60:
                flags.append("only %d min of pool time before it closes (%s)" % (left, p["closes"]))


def stops(plan):
    """Work each candidate stop back from the arrival deadline, in each place's own time zone."""
    o, dest = plan["origin"], plan["destination"]
    per2h = plan.get("break_minutes_per_2h", 15)
    breaks = lambda minutes: int(minutes // 120) * per2h
    depart = _local(plan["depart"], o) if plan.get("depart") else None
    arrive_by = _local(dest["arrive_by"], dest) if dest.get("arrive_by") else None
    night = depart.date() if depart else (arrive_by.date() - dt.timedelta(days=1) if arrive_by else None)
    needs = plan.get("needs") or {}
    direct = (plan.get("direct") or {}).get("minutes")
    earliest = _hhmm(plan.get("earliest_start", "07:00"))
    max_day = plan.get("max_day_minutes", 600)
    rows, to_check = [], []
    if direct is None:
        to_check.append({"what": "direct drive time", "open": maps_url(o["name"], dest["name"])})
    for c in plan.get("candidates", []):
        where = c.get("town") or c["name"]
        l1, l2 = (c.get("leg1") or {}).get("minutes"), (c.get("leg2") or {}).get("minutes")
        links = {"leg1": maps_url(o["name"], where), "leg2": maps_url(where, dest["name"])}
        flags, out = [], []
        for leg, val in (("leg1", l1), ("leg2", l2)):
            if val is None:
                to_check.append({"what": "%s: %s drive time" % (c["name"], leg), "open": links[leg]})
                flags.append("%s drive time not read" % leg)
        zone = _zone(c)
        arrive = (depart + dt.timedelta(minutes=l1 + breaks(l1))).astimezone(zone) if depart and l1 is not None else None
        leave = (arrive_by - dt.timedelta(minutes=l2 + breaks(l2))).astimezone(zone) if arrive_by and l2 is not None else None
        if l1 is not None and l1 > max_day:
            flags.append("day 1 is %s at the wheel before breaks" % hm(l1))
        if leave is not None and leave.hour * 60 + leave.minute < earliest:
            flags.append("day 2 has to start by %s" % clock(leave).split(", ")[1])
        if needs.get("pool"):
            _pool_checks(c, plan, night, arrive, flags, out)
        total, rate = c.get("total"), c.get("rate")
        if total is None and rate is None:
            cost, basis = None, None
            flags.append("price not read")
        else:
            cost = (total if total is not None else rate) + (c.get("parking") or 0)
            basis = "with taxes and fees" if total is not None else "before taxes and fees"
            if total is None:
                flags.append("price is before taxes and mandatory fees")
        if c.get("bed_guaranteed") is False:
            flags.append("bed type not guaranteed at this rate")
        if plan.get("party") and c.get("max_occupancy") and c["max_occupancy"] < plan["party"]:
            flags.append("room sleeps %d, party is %d: price a suite or two rooms" % (c["max_occupancy"], plan["party"]))
        if (c.get("min_check_in_age") or 0) > 18:
            flags.append("check-in needs an adult of %d or over" % c["min_check_in_age"])
        if not c.get("verified"):
            flags.append("not checked against the hotel's own page")
        both = l1 is not None and l2 is not None
        rows.append({
            "name": c["name"], "town": c.get("town"), "fits": not out, "ruled_out": out,
            "day1_minutes": l1, "day2_minutes": l2, "total_minutes": l1 + l2 if both else None,
            "extra_minutes_vs_direct": l1 + l2 - direct if both and direct is not None else None,
            "arrive_stop": clock(arrive) if arrive else None, "leave_by": clock(leave) if leave else None,
            "cost": cost, "cost_basis": basis, "pool": (c.get("pool") or {}).get("type"),
            "flags": flags, "maps": links, "url": c.get("url"), "checked": c.get("checked")})
    rows.sort(key=lambda r: not r["fits"])  # stable: stops that fit first, input order kept
    return {"depart": clock(depart) if depart else None, "arrive_by": clock(arrive_by) if arrive_by else None,
            "direct_minutes": direct, "break_minutes_per_2h": per2h, "stops": rows, "to_check": to_check,
            "note": "Times are local to each place. Drive times and prices are what the plan file holds; reread them before booking."}


def stops_md(res):
    lines = ["# Overnight stops", "",
             "Leave %s, arrive by %s. Breaks: %d min per 2 hours of driving. Direct drive: %s." % (
                 res["depart"] or "?", res["arrive_by"] or "?", res["break_minutes_per_2h"], hm(res["direct_minutes"])), "",
             "| Stop | Day 1 | Arrive | Leave by | Day 2 | Extra | Cost | Pool | Check |",
             "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for r in res["stops"]:
        if not r["fits"]:
            continue
        x = r["extra_minutes_vs_direct"]
        extra = "?" if x is None else ("+" if x >= 0 else "-") + hm(abs(x))
        cost = "$%s %s" % (("%.2f" % r["cost"]).rstrip("0").rstrip("."), r["cost_basis"]) if r["cost"] is not None else "?"
        lines.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            "%s, %s" % (r["name"], r["town"]) if r["town"] else r["name"], hm(r["day1_minutes"]), r["arrive_stop"] or "?",
            r["leave_by"] or "?", hm(r["day2_minutes"]), extra, cost, r["pool"] or "?", "; ".join(r["flags"]) or "nothing open"))
    gone = [r for r in res["stops"] if not r["fits"]]
    if gone:
        lines += ["", "Ruled out:", ""] + ["- %s: %s" % (r["name"], "; ".join(r["ruled_out"])) for r in gone]
    if res["to_check"]:
        lines += ["", "Still to read:", ""] + ["- %s: %s" % (t["what"], t["open"]) for t in res["to_check"]]
    return "\n".join(lines) + "\n"


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="tw.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("extract"); a.add_argument("emails", nargs="+"); a.add_argument("-o", "--out")
    a.add_argument("--people", help="FamilyTree people folder: adds events to trip.json")
    b = sub.add_parser("events"); b.add_argument("trip"); b.add_argument("--people", help="FamilyTree people folder: adds birthdays")
    c = sub.add_parser("render"); c.add_argument("trip"); c.add_argument("--people"); c.add_argument("-o", "--out")
    c.add_argument("--today")
    d = sub.add_parser("stops"); d.add_argument("plan"); d.add_argument("--md", action="store_true")
    d.add_argument("-o", "--out")
    args = ap.parse_args(argv)
    if args.cmd == "stops":
        with open(args.plan, encoding="utf-8") as f:
            try:
                res = stops(json.load(f))
            except (ValueError, KeyError) as e:
                print(json.dumps({"error": "plan file: %s" % (e if isinstance(e, ValueError) else "missing %s" % e)}))
                return 2
        text = stops_md(res) if args.md else json.dumps(res, indent=2, ensure_ascii=False) + "\n"
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print(json.dumps({"wrote": args.out, "stops": len(res["stops"]),
                              "fit": sum(r["fits"] for r in res["stops"]), "to_check": len(res["to_check"])}))
        else:
            print(text, end="")
        return 0
    if args.cmd == "extract":
        trip = extract(args.emails)
        if args.people:
            trip["events"] = events(trip, args.people)
        out = json.dumps(trip, indent=2, ensure_ascii=False)
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8", newline="\n") as f:
                f.write(out + "\n")
            print(json.dumps({"wrote": args.out, "items": len(trip["items"]), "skipped": len(trip["skipped"]), "trip": trip["trip"]}))
        else:
            print(out)
    elif args.cmd == "events":
        with open(args.trip, encoding="utf-8") as f:
            print(json.dumps(events(json.load(f), args.people), indent=2, ensure_ascii=False))
    else:
        with open(args.trip, encoding="utf-8") as f:
            md = render(json.load(f), args.people, args.today)
        if args.out:
            os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
            with open(args.out, "w", encoding="utf-8", newline="\n") as f:
                f.write(md)
            print(json.dumps({"wrote": args.out}))
        else:
            print(md, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())

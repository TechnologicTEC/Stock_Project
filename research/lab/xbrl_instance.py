"""
A filing's XBRL data file (its "instance"): the cover-page share counts it
gives for each class of share, and which file of the filing's folder it is.

Why. SEC's company-facts files leave out a fact that is reported for one
class of share only, so a company with several classes has no cover-page
count there (research/lab/README.md). Each report's own data file holds the
count of every class. Reports from about mid-2019 carry those facts inside
the report's page as well; older reports carry them only in this file.

Nothing here makes a call.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from datetime import date

COVER_COUNT = "EntityCommonStockSharesOutstanding"
NOT_THE_DATA = re.compile(r"(_cal|_def|_lab|_pre)\.xml$|^FilingSummary\.xml$|^R\d+\.xml$|^defnref\.xml$", re.IGNORECASE)


class InstanceError(ValueError):
    """The file is not a readable XBRL data file."""


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def class_counts(data: bytes) -> list[dict]:
    """Every cover-page count (dei EntityCommonStockSharesOutstanding) in one data file, in the file's
    order: [{"class", "shares", "on"}]. "class" is the member of the class-of-stock axis the count is
    given for (CommonClassAMember), or None where it is given for no class; "on" is the day it
    describes. A count repeated word for word is given once. A file that is not XML is an
    InstanceError, never an empty answer."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError as error:
        raise InstanceError(f"not a readable XBRL data file: {error}") from None
    contexts: dict[str, dict] = {}
    for element in root.iter():
        if _local(element.tag) != "context":
            continue
        members = [(member.get("dimension") or "", (member.text or "").strip()) for member in element.iter()
                   if _local(member.tag) == "explicitMember"]
        classes = [text.split(":")[-1] for axis, text in members if "classofstock" in axis.lower()]
        days = [(inner.text or "").strip() for inner in element.iter() if _local(inner.tag) in ("instant", "endDate")]
        contexts[element.get("id")] = {"class": classes[0] if classes else None,
                                       "on": date.fromisoformat(days[0][:10]) if days and days[0] else None}
    out: list[dict] = []
    for element in root.iter():
        if _local(element.tag) != COVER_COUNT or "/dei/" not in element.tag:
            continue
        text = (element.text or "").replace(",", "").strip()
        if not text:
            continue
        context = contexts.get(element.get("contextRef"), {})
        found = {"class": context.get("class"), "shares": float(text), "on": context.get("on")}
        if found not in out:
            out.append(found)
    return out


def facts(data: bytes, local_name: str) -> list[dict]:
    """Every fact in one data file whose tag is `local_name`, whatever taxonomy it is from (a company's
    own tags are not in SEC's company-facts files): [{"value", "on", "start", "members"}], in the file's
    order. "on" is the day it describes or the last day of its period, "start" the period's first day
    (None for a fact on a day), "members" {axis: member} for what it is given for, {} for the whole
    company. A fact with no number is left out. A file that is not XML is an InstanceError."""
    try:
        root = ET.fromstring(data)
    except ET.ParseError as error:
        raise InstanceError(f"not a readable XBRL data file: {error}") from None
    contexts: dict[str, dict] = {}
    for element in root.iter():
        if _local(element.tag) != "context":
            continue
        inside = {_local(inner.tag): (inner.text or "").strip() for inner in element.iter()
                  if _local(inner.tag) in ("instant", "startDate", "endDate")}
        day = inside.get("instant") or inside.get("endDate")
        contexts[element.get("id")] = {
            "on": date.fromisoformat(day[:10]) if day else None,
            "start": date.fromisoformat(inside["startDate"][:10]) if inside.get("startDate") else None,
            "members": {(member.get("dimension") or "").split(":")[-1]: (member.text or "").strip().split(":")[-1]
                        for member in element.iter() if _local(member.tag) == "explicitMember"}}
    out = []
    for element in root.iter():
        if _local(element.tag) != local_name:
            continue
        text = (element.text or "").replace(",", "").strip()
        try:
            value = float(text)
        except ValueError:
            continue
        context = contexts.get(element.get("contextRef"), {})
        out.append({"value": value, "on": context.get("on"), "start": context.get("start"), "members": context.get("members", {})})
    return out


def instance_file(names: list[str], primary_document: str) -> str | None:
    """Which file of a filing's folder is its data file. Where the report's page holds the facts, SEC
    makes one from the page and names it after the page (<page>_htm.xml). Otherwise it is the folder's
    one .xml file that is not a linkbase, the filing summary or a rendered page. None where there is
    no single such file: it is not guessed."""
    made_from_page = re.sub(r"\.htm[l]?$", "_htm.xml", primary_document, flags=re.IGNORECASE)
    if made_from_page != primary_document and made_from_page in names:
        return made_from_page
    others = [name for name in names if name.lower().endswith(".xml") and not NOT_THE_DATA.search(name)]
    return others[0] if len(others) == 1 else None

# -*- coding: utf-8 -*-
import collections
import re
import sys
import xml.etree.ElementTree as ET

path = sys.argv[1] if len(sys.argv) > 1 else "robomaster-race.svg"
s = open(path, encoding="utf-8").read()
root = ET.fromstring(s)
ids = [e.get("id") for e in root.iter() if e.get("id")]
dup = [k for k, v in collections.Counter(ids).items() if v > 1]
print("elements:", sum(1 for _ in root.iter()), "| ids:", len(ids), "| duplicate ids:", dup)
anim_tags = {"animate", "animateTransform", "animateMotion", "set"}
anims = [e for e in root.iter() if e.tag.split("}")[-1] in anim_tags]
print("animations:", len(anims), collections.Counter(e.tag.split("}")[-1] for e in anims))
print("image tags:", sum(1 for e in root.iter() if e.tag.split("}")[-1] == "image"))
print("script tags:", sum(1 for e in root.iter() if e.tag.split("}")[-1] == "script"))
print("href/src refs:", re.findall(r'(?:href|src)\s*=\s*"(?!#)([^"]+)"', s)[:5])
print("http urls:", sorted(set(re.findall(r'https?://[^"\'<>\s]+', s))))
durs = collections.Counter()
bad = []
for e in anims:
    tag = e.tag.split("}")[-1]
    dur = e.get("dur")
    durs[dur] += 1
    kt = e.get("keyTimes")
    vals = e.get("values")
    if kt is not None:
        k = [float(x) for x in kt.split(";")]
        if any(k[i] > k[i + 1] for i in range(len(k) - 1)):
            bad.append(("keyTimes-not-sorted", tag, e.get("attributeName"), kt[:60]))
        if k[0] != 0 or k[-1] != 1:
            bad.append(("keyTimes-range", tag, e.get("attributeName"), k[0], k[-1]))
        if vals is not None:
            n = len(vals.split(";"))
            if n != len(k):
                bad.append(("values/keyTimes-mismatch", tag, e.get("attributeName"), n, len(k)))
        if e.get("calcMode") is None and tag != "animateTransform" and len(k) > 1 and e.get("attributeName") != "width":
            pass
    if dur is None and tag not in ("set",):
        bad.append(("missing-dur", tag, e.get("attributeName")))
print("durations:", dict(sorted(durs.items(), key=lambda kv: str(kv[0]))))
print("issues:", len(bad))
for b in bad[:40]:
    print("  ", b)

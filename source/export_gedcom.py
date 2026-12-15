# يصدّر الشجرة بصيغة GEDCOM 5.5.1 (الصيغة العالمية لأشجار العائلات) إلى out/bashirab-family.ged
# لا تُصدَّر تواريخ الميلاد والوفاة (لم يُقرَّر نشرها بعد)، ولا الأسئلة المعلّقة.
import os
ns = {}
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.py"), encoding="utf-8").read(), ns)
people = ns["people"]
P = {p["id"]: p for p in people}

def num(i):
    return [int(x) for x in i.split(".")]

ids = {}
def xref(key):
    if key not in ids:
        ids[key] = f"@I{len(ids) + 1}@"
    return ids[key]

lines = ["0 HEAD", "1 SOUR BASHIRAB", "2 NAME شجرة عائلة البشيراب", "1 GEDC", "2 VERS 5.5.1",
         "2 FORM LINEAGE-LINKED", "1 CHAR UTF-8", "1 LANG Arabic"]

# العائلات: كل زوج (أب، أم) له أبناء؛ الأب أو الأم خارج الشجرة يصيران أفراداً بأسمائهم المكتوبة
fams = {}
extra = {}   # أفراد من خارج الشجرة
def outsider(name, sex, of=""):
    key = ("x", name, sex, of)
    if key not in extra:
        extra[key] = dict(name=name, sex=sex)
    return key
for p in sorted(people, key=lambda p: num(p["id"])):
    f = p["father"] if p["father"] in P else (outsider(p["father_txt"], "M") if p["father_txt"] else None)
    m = p["mother"] if p["mother"] in P else None
    if not m and p["group"] and ":" in p["group"] and p["father"] in P:
        nm = p["group"].split(":", 1)[1].strip()
        if nm: m = outsider(nm, "F", p["father"])
    if not f and not m:
        continue
    fams.setdefault((f, m), []).append(p["id"])

famx = {k: f"@F{i + 1}@" for i, k in enumerate(fams)}
fams_of = {}
for (f, m), kids in fams.items():
    for s in (f, m):
        if s: fams_of.setdefault(s, []).append(famx[(f, m)])
famc = {k: famx[fk] for fk, ks in fams.items() for k in ks}

def indi(key, name, sex, p=None):
    out = [f"0 {xref(key)} INDI", f"1 NAME {name}", f"1 SEX {sex}"]
    if p:
        if p.get("alias"): out.append(f"2 NICK {p['alias']}")
        if p["dead"]: out.append("1 DEAT Y")
        note = " · ".join(x for x in [p.get("notes"), (("زوجها: " if p["gender"] == "أنثى" else "زوجته: ") + p["spouse"]) if p.get("spouse") else "",
                                        ("أبناء لم تُسجَّل أسماؤهم: " + p["unknown"]) if p.get("unknown") else "",
                                        "مفقود" if p.get("missing") else ""] if x)
        if note: out.append(f"1 NOTE {note}")
        out.append(f"1 REFN {p['id']}")
    if key in famc: out.append(f"1 FAMC {famc[key]}")
    for fx in fams_of.get(key, []): out.append(f"1 FAMS {fx}")
    return out

for p in sorted(people, key=lambda p: num(p["id"])):
    lines += indi(p["id"], p["name"], "M" if p["gender"] == "ذكر" else "F", p)
for key, e in extra.items():
    lines += indi(key, e["name"], e["sex"])
for (f, m), kids in fams.items():
    lines.append(f"0 {famx[(f, m)]} FAM")
    if f: lines.append(f"1 HUSB {xref(f)}")
    if m: lines.append(f"1 WIFE {xref(m)}")
    for k in sorted(kids, key=num): lines.append(f"1 CHIL {xref(k)}")
lines.append("0 TRLR")

os.makedirs("out", exist_ok=True)
with open("out/bashirab-family.ged", "w", encoding="utf-8", newline="\r\n") as fh:
    fh.write("\n".join(lines) + "\n")
print("ged", len(people), "+", len(extra), "outside,", len(fams), "families")

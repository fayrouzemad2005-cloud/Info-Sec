"""Data loading, scoring and report building. No Streamlit imports so it can be tested alone."""
import csv
import io
import json
from pathlib import Path

DATA_PATH = Path(__file__).parent / "data" / "checklist.json"

RISK_SCORE = {"High": 3, "Medium": 2, "Low": 1}
URGENCY_SCORE = {"Immediate": 3, "1-2 Weeks": 2, "1-3 Months": 1}

LABELS = {
    "risk": {"High": {"en": "High", "ar": "مرتفع"}, "Medium": {"en": "Medium", "ar": "متوسط"}, "Low": {"en": "Low", "ar": "منخفض"}},
    "urgency": {"Immediate": {"en": "Immediate", "ar": "فوري"},
                "1-2 Weeks": {"en": "1–2 Weeks", "ar": "خلال 1–2 أسبوع"},
                "1-3 Months": {"en": "1–3 Months", "ar": "خلال 1–3 أشهر"}},
}

UI = {
    "title": {"en": "Cybersecurity Audit Checklist — Banking & Payments", "ar": "قائمة تدقيق الأمن السيبراني — البنوك والمدفوعات"},
    "client": {"en": "Client organization", "ar": "الجهة العميلة"},
    "lang": {"en": "Language", "ar": "اللغة"},
    "filters": {"en": "Filters", "ar": "التصفية"},
    "domain": {"en": "Domain", "ar": "المجال"},
    "risk": {"en": "Risk / Severity", "ar": "الخطورة"},
    "urgency": {"en": "Urgency", "ar": "الأولوية الزمنية"},
    "hide_done": {"en": "Hide satisfied items", "ar": "إخفاء البنود المستوفاة"},
    "progress": {"en": "Items satisfied", "ar": "البنود المستوفاة"},
    "tab_check": {"en": "Checklist", "ar": "قائمة التدقيق"},
    "tab_report": {"en": "Prioritized report", "ar": "التقرير حسب الأولوية"},
    "tab_method": {"en": "Method & standards", "ar": "المنهجية والمعايير"},
    "question": {"en": "Audit question", "ar": "سؤال التدقيق"},
    "actions": {"en": "Associated action items", "ar": "الإجراءات المرتبطة"},
    "justification": {"en": "Justification", "ar": "المبرر"},
    "owner": {"en": "Responsible stakeholder", "ar": "الجهة المسؤولة"},
    "standards": {"en": "Standards & controls (click for source)", "ar": "المعايير والضوابط (اضغط لعرض المصدر)"},
    "satisfied": {"en": "Item satisfied (agreed with client)", "ar": "البند مستوفى (بالاتفاق مع العميل)"},
    "notes": {"en": "Interview notes / evidence seen", "ar": "ملاحظات المقابلة / الأدلة المقدمة"},
    "open_source": {"en": "Open standard", "ar": "فتح المعيار"},
    "no_text": {"en": "⚠ Exact requirement text not added yet — paste it from the official standard.",
                "ar": "⚠ لم يُضف نص المتطلب بعد — انسخه من المعيار الرسمي."},
    "unverified": {"en": "references not yet verified by team", "ar": "مراجع لم يتحقق منها الفريق بعد"},
    "report_intro": {"en": "Unresolved items ordered from highest to lowest priority (score = risk × urgency).",
                     "ar": "البنود غير المستوفاة مرتبة من الأعلى إلى الأدنى أولوية (الدرجة = الخطورة × الأولوية الزمنية)."},
    "all_done": {"en": "All items are satisfied — no open action items.", "ar": "جميع البنود مستوفاة — لا توجد إجراءات مفتوحة."},
    "score": {"en": "Score", "ar": "الدرجة"},
    "dl_csv": {"en": "Download report (CSV)", "ar": "تنزيل التقرير (CSV)"},
    "dl_md": {"en": "Download report (Markdown)", "ar": "تنزيل التقرير (Markdown)"},
    "save": {"en": "Save session progress", "ar": "حفظ تقدم الجلسة"},
    "load": {"en": "Resume a saved session", "ar": "استئناف جلسة محفوظة"},
    "open_actions": {"en": "Open action items", "ar": "الإجراءات المفتوحة"},
    "nothing": {"en": "No items match the current filters.", "ar": "لا توجد بنود تطابق التصفية الحالية."},
}


def t(key, lang):
    return UI[key][lang]


def label(kind, value, lang):
    return LABELS[kind][value][lang]


def load_data():
    """Reads the items straight from tools/build_data.py, so editing that one file is enough."""
    import importlib.util
    src = Path(__file__).parent / "tools" / "build_data.py"
    spec = importlib.util.spec_from_file_location("build_data", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    data = {"domains": mod.D, "items": mod.ITEMS}
    ids = [it["id"] for it in data["items"]]
    dupes = {i for i in ids if ids.count(i) > 1}
    assert not dupes, f"Duplicate item IDs: {dupes}"
    for it in data["items"]:
        assert it["risk"] in RISK_SCORE, f"{it['id']}: bad risk {it['risk']}"
        assert it["urgency"] in URGENCY_SCORE, f"{it['id']}: bad urgency {it['urgency']}"
        assert len(it["actions"]["en"]) == len(it["actions"]["ar"]), f"{it['id']}: EN/AR action counts differ"
        assert it["domain"] in data["domains"].values(), f"{it['id']}: unknown domain"
    return data


def score(item):
    return RISK_SCORE[item["risk"]] * URGENCY_SCORE[item["urgency"]]


def unresolved_report(items, done, action_done, notes, lang):
    """Rows for every item not marked satisfied, highest priority first.

    done: {item_id: bool}; action_done: {(item_id, idx): bool}; notes: {item_id: str}
    """
    rows = []
    for it in items:
        if done.get(it["id"]):
            continue
        open_actions = [a for i, a in enumerate(it["actions"][lang]) if not action_done.get(f"{it['id']}|{i}")]
        rows.append({
            "id": it["id"],
            "domain": it["domain"][lang],
            "summary": it["tldr"][lang],
            "risk": it["risk"],
            "urgency": it["urgency"],
            "score": score(it),
            "owner": it["owner"][lang],
            "standards": "; ".join(f"{s['framework']} {s['control']}" for s in it["standards"]),
            "open_actions": open_actions,
            "notes": notes.get(it["id"], ""),
            "justification": it["justification"][lang],
        })
    rows.sort(key=lambda r: (-r["score"], -RISK_SCORE[r["risk"]], r["id"]))
    return rows


def report_csv(rows, lang):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Rank", "ID", "Domain", "Summary", "Risk", "Urgency", "Score", "Owner", "Standards", "Open action items", "Notes"])
    for n, r in enumerate(rows, 1):
        w.writerow([n, r["id"], r["domain"], r["summary"], label("risk", r["risk"], lang),
                    label("urgency", r["urgency"], lang), r["score"], r["owner"], r["standards"],
                    " | ".join(r["open_actions"]), r["notes"]])
    return ("﻿" + buf.getvalue()).encode("utf-8")  # BOM so Excel shows Arabic correctly


def report_markdown(rows, lang, client=""):
    title = t("tab_report", lang) + (f" — {client}" if client else "")
    out = [f"# {title}", "", t("report_intro", lang), ""]
    for n, r in enumerate(rows, 1):
        out.append(f"## {n}. {r['id']} — {r['summary']}")
        out.append(f"- **{t('risk', lang)}:** {label('risk', r['risk'], lang)} | "
                   f"**{t('urgency', lang)}:** {label('urgency', r['urgency'], lang)} | "
                   f"**{t('score', lang)}:** {r['score']}")
        out.append(f"- **{t('owner', lang)}:** {r['owner']}")
        out.append(f"- **Standards:** {r['standards']}")
        out.append(f"- **{t('justification', lang)}:** {r['justification']}")
        if r["open_actions"]:
            out.append(f"- **{t('open_actions', lang)}:**")
            out += [f"  - [ ] {a}" for a in r["open_actions"]]
        if r["notes"]:
            out.append(f"- **{t('notes', lang)}:** {r['notes']}")
        out.append("")
    return "\n".join(out).encode("utf-8")

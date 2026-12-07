import pandas as pd
import streamlit as st

from logic import RISK_SCORE, label, load_data, report_csv, report_markdown, score, t, unresolved_report

st.set_page_config(page_title="Cybersecurity Audit Checklist", layout="wide")

RISK_ICON = {"High": "\U0001f534", "Medium": "\U0001f7e0", "Low": "\U0001f7e2"}
DONE_ICON = "\u2705"
RISK_COLOR = {"High": "red", "Medium": "orange", "Low": "green"}

data = load_data()
ITEMS = data["items"]
DOMAINS = data["domains"]

# progress is stored separately from the widgets so hidden items keep their state
for store in ("done", "adone", "notes"):
    st.session_state.setdefault(store, {})


def sync(store, key, widget_key):
    st.session_state[store][key] = st.session_state[widget_key]


# sidebar
with st.sidebar:
    lang_choice = st.radio("Language / \u0627\u0644\u0644\u063a\u0629", ["English", "\u0627\u0644\u0639\u0631\u0628\u064a\u0629"], horizontal=True)
    lang = "ar" if lang_choice == "\u0627\u0644\u0639\u0631\u0628\u064a\u0629" else "en"

    done_count = sum(1 for it in ITEMS if st.session_state.done.get(it["id"]))
    st.metric(t("progress", lang), f"{done_count} / {len(ITEMS)}")
    st.progress(done_count / len(ITEMS) if ITEMS else 0.0)

    st.subheader(t("filters", lang))
    dom_names = [d[lang] for d in DOMAINS.values()]
    sel_domains = st.multiselect(t("domain", lang), dom_names, default=dom_names, key=f"f_dom_{lang}")
    risk_opts = list(RISK_SCORE)
    sel_risks = st.multiselect(t("risk", lang), risk_opts, default=risk_opts,
                               format_func=lambda r: label("risk", r, lang), key=f"f_risk_{lang}")
    hide_done = st.toggle(t("hide_done", lang), value=True)

# right-to-left layout for Arabic
if lang == "ar":
    st.markdown("""<style>
      [data-testid="stAppViewContainer"], [data-testid="stSidebar"] {direction: rtl; text-align: right;}
      [data-testid="stExpander"] summary {direction: rtl;}
    </style>""", unsafe_allow_html=True)

st.title(t("title", lang))

tab_check, tab_report = st.tabs([t("tab_check", lang), t("tab_report", lang)])

# checklist
with tab_check:
    shown = 0
    for code, dom in DOMAINS.items():
        if dom[lang] not in sel_domains:
            continue
        dom_items = [it for it in ITEMS if it["domain"]["en"] == dom["en"] and it["risk"] in sel_risks]
        if not dom_items:
            continue
        dom_items.sort(key=lambda it: -score(it))
        visible = [it for it in dom_items if not (hide_done and st.session_state.done.get(it["id"]))]
        n_done = sum(1 for it in dom_items if st.session_state.done.get(it["id"]))
        st.subheader(f"{dom[lang]}  \u00b7  {n_done}/{len(dom_items)} \u2705")

        for it in visible:
            shown += 1
            iid = it["id"]
            is_done = st.session_state.done.get(iid, False)
            head = f"{DONE_ICON if is_done else RISK_ICON[it['risk']]} **{iid}** \u2014 {it['tldr'][lang]}"
            with st.expander(head):
                c1, c2, c3 = st.columns(3)
                c1.markdown(f"**{t('risk', lang)}:** :{RISK_COLOR[it['risk']]}[{label('risk', it['risk'], lang)}]")
                c2.markdown(f"**{t('urgency', lang)}:** {label('urgency', it['urgency'], lang)}")
                c3.markdown(f"**{t('owner', lang)}:** {it['owner'][lang]}")

                st.markdown(f"#### {t('question', lang)}")
                st.info(it["question"][lang])

                st.markdown(f"**{t('actions', lang)}**")
                for i, action in enumerate(it["actions"][lang]):
                    akey = f"{iid}|{i}"
                    st.checkbox(action, value=st.session_state.adone.get(akey, False), key=f"w_a_{akey}",
                                on_change=sync, args=("adone", akey, f"w_a_{akey}"))

                st.markdown(f"**{t('justification', lang)}:** {it['justification'][lang]}")

                st.markdown(f"**{t('standards', lang)}**")
                cols = st.columns(3)
                for n, s in enumerate(it["standards"]):
                    with cols[n % 3].popover(f"\U0001f4d6 {s['framework']} \u2014 {s['control']}", use_container_width=True):
                        st.markdown(f"**{s['framework']} \u00b7 {s['control']}**")
                        st.markdown(f"> {s['text']}")
                        st.link_button(t("open_source", lang), s["url"])

                st.text_area(t("notes", lang), value=st.session_state.notes.get(iid, ""), key=f"w_n_{iid}",
                             on_change=sync, args=("notes", iid, f"w_n_{iid}"), height=80)
                st.checkbox(t("satisfied", lang), value=is_done, key=f"w_d_{iid}",
                            on_change=sync, args=("done", iid, f"w_d_{iid}"))

    if shown == 0:
        st.info(t("nothing", lang) if done_count < len(ITEMS) else t("all_done", lang))

# prioritized report of unresolved items
with tab_report:
    rows = unresolved_report(ITEMS, st.session_state.done, st.session_state.adone, st.session_state.notes, lang)
    st.caption(t("report_intro", lang))
    if not rows:
        st.success(t("all_done", lang))
    else:
        df = pd.DataFrame([{
            "#": n, "ID": r["id"], t("domain", lang): r["domain"],
            t("risk", lang): f"{RISK_ICON[r['risk']]} {label('risk', r['risk'], lang)}",
            t("urgency", lang): label("urgency", r["urgency"], lang),
            t("score", lang): r["score"], t("owner", lang): r["owner"],
            t("open_actions", lang): len(r["open_actions"]),
        } for n, r in enumerate(rows, 1)])
        st.dataframe(df, hide_index=True, use_container_width=True)

        d1, d2 = st.columns(2)
        d1.download_button(t("dl_csv", lang), report_csv(rows, lang), file_name="prioritized_action_items.csv",
                           mime="text/csv")
        d2.download_button(t("dl_md", lang), report_markdown(rows, lang),
                           file_name="prioritized_action_items.md", mime="text/markdown")

        for n, r in enumerate(rows, 1):
            st.markdown(f"**{n}. {RISK_ICON[r['risk']]} {r['id']} \u2014 {r['summary']}**  \n"
                        f"{label('urgency', r['urgency'], lang)} \u00b7 {r['owner']} \u00b7 _{r['standards']}_")
            for a in r["open_actions"]:
                st.markdown(f"- {a}")
            if r["notes"]:
                st.caption(f"{t('notes', lang)}: {r['notes']}")

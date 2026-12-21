# -*- coding: utf-8 -*-
"""Customer portal for Canada CV Maroc.

Three areas:
1. Order (public, no credentials): packs + order form + payment instructions.
2. Customer area (credentials): follow-up ONLY — status, history, published
   documents, messages, password change.
3. Admin back office: orders, status, payment, credentials, CV / letters
   (generated and filled by the admin), messages, settings.

All database access goes through the object `db` from db.py.
"""

from __future__ import annotations

import html

import streamlit as st

import config
import docgen
import i18n
import theme
from db import db

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

st.set_page_config(
    page_title="Canada CV Maroc — Espace client",
    page_icon="🍁",
    layout="centered",
    initial_sidebar_state="collapsed",
)

db.init()

if "lang" not in st.session_state or st.session_state["lang"] not in i18n.LANGS:
    st.session_state["lang"] = "fr"
if st.session_state.get("order_pack_choice") not in config.PACK_BY_NAME:
    st.session_state["order_pack_choice"] = "Gold"


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def L(key: str, **fmt) -> str:
    return i18n.t(st.session_state.get("lang", "fr"), key, **fmt)


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""))


def pill(code: str, lang: str) -> str:
    return f'<span class="ccm-pill status-{esc(code)}">{esc(config.status_label(code, lang))}</span>'


def flash(key: str, message: str, kind: str = "success") -> None:
    st.session_state.setdefault("_flash", {})[key] = (kind, message)


def show_flash(key: str) -> None:
    item = st.session_state.get("_flash", {}).pop(key, None)
    if item:
        kind, message = item
        {"success": st.success, "error": st.error, "warning": st.warning, "info": st.info}.get(kind, st.info)(message)


# ---------------------------------------------------------------------------
# Header + language (same look as the website)
# ---------------------------------------------------------------------------

head_l, head_r = st.columns([3, 1.15], vertical_alignment="center")
with head_r:
    st.selectbox(
        "Language",
        i18n.LANGS,
        key="lang",
        format_func=lambda code: i18n.LANG_NAMES.get(code, code),
        label_visibility="collapsed",
    )

lang = st.session_state.get("lang", "fr")
theme.inject(lang)

with head_l:
    st.markdown(
        '<div class="ccm-brand"><img src="/app/static/img/logo.svg" alt="Canada CV Maroc">'
        f'<div><div class="name">{esc(config.BRAND_NAME)}</div>'
        f'<div class="sub">{esc(L("brand_sub"))}</div></div></div>',
        unsafe_allow_html=True,
    )

tab_order, tab_client, tab_admin = st.tabs([L("tab_order"), L("tab_client"), L("tab_admin")])


# ===========================================================================
# 1. PUBLIC PHASE — no credentials
# ===========================================================================

def pick_pack(name: str) -> None:
    st.session_state["order_pack_choice"] = name


def show_packs() -> None:
    cols = st.columns(3, gap="medium")
    for col, pack in zip(cols, config.PACKS):
        with col:
            with st.container(border=True):
                if pack["best"]:
                    st.markdown(f'<span class="ccm-pill pill-best">{esc(L("pack_best"))}</span>', unsafe_allow_html=True)
                st.markdown(f"#### {pack['name']}")
                st.markdown(f'<div class="ccm-price">{pack["price"]} <small>DH</small></div>', unsafe_allow_html=True)
                st.caption(config.pack_desc(pack["name"], lang))
                st.button(
                    L("pack_choose", name=pack["name"]),
                    key=f"pick_{pack['id']}",
                    on_click=pick_pack,
                    args=(pack["name"],),
                )


def show_confirmation(order: dict) -> None:
    with st.container(border=True):
        st.markdown(f"### {esc(L('ok_title'))}")
        st.markdown(f"**{esc(L('ok_ref', ref=order['ref']))}**")
        st.caption(L("ok_ref_help"))
        st.markdown(f"**{esc(L('ok_price', price=order['price'], pack=order['pack']))}**")
        st.markdown(
            f"{esc(L('ok_step1', price=order['price'], pack=order['pack']))}<br>"
            f"{esc(L('ok_step2', ref=order['ref']))}<br>{esc(L('ok_step3'))}",
            unsafe_allow_html=True,
        )
        st.markdown(f"#### {esc(L('ok_pay_title'))}")
        pay_rows = "".join(
            f"<div><b>{esc(name)}</b> : {esc(value)}</div>"
            for name, value in config.PAYMENT_METHODS.items()
        )
        st.markdown(f'<div class="ccm-pay">{pay_rows}</div>', unsafe_allow_html=True)
        st.caption(L("ok_pay_note"))
        wa_text = L("ok_wa_msg", ref=order["ref"], pack=order["pack"], price=order["price"])
        st.link_button(L("ok_wa"), config.wa_link(text=wa_text), type="primary")
        st.info(L("ok_client_note"))
        if st.button(L("ok_new"), key="new_order_btn"):
            st.session_state.pop("last_order_id", None)
            st.rerun()


def show_order_form() -> None:
    with st.form("order_form"):
        st.markdown(f"#### {esc(L('form_title'))}")
        st.caption(L("form_sub"))
        c1, c2 = st.columns(2)
        name = c1.text_input(L("f_name"))
        phone = c2.text_input(L("f_phone"), help=L("f_phone_help"))
        c3, c4 = st.columns(2)
        email = c3.text_input(L("f_email"))
        position = c4.text_input(L("f_position"), help=L("f_position_help"))
        pack_name = st.selectbox(
            L("f_pack"),
            [p["name"] for p in config.PACKS],
            key="order_pack_choice",
            format_func=lambda n: f"{n} — {config.PACK_BY_NAME[n]['price']} DH",
        )
        notes = st.text_area(L("f_notes"), help=L("f_notes_help"), height=110)
        submitted = st.form_submit_button(L("f_submit"), type="primary")

    if submitted:
        digits = "".join(ch for ch in phone if ch.isdigit())
        if not name.strip() or not phone.strip() or not position.strip():
            st.error(L("f_required"))
        elif len(digits) < 9:
            st.error(L("f_bad_phone"))
        else:
            pack = config.PACK_BY_NAME[pack_name]
            order = db.create_order(
                name=name,
                phone=phone,
                email=email,
                position=position,
                pack=pack["name"],
                price=pack["price"],
                notes=notes,
                lang=lang,
            )
            st.session_state["last_order_id"] = order["id"]
            st.rerun()


with tab_order:
    st.markdown(f"### {esc(L('hero_title'))}")
    st.markdown(esc(L("hero_sub")))
    st.caption(esc(config.COMPLIANCE.get(lang, config.COMPLIANCE["fr"])))
    st.write("")
    last_id = st.session_state.get("last_order_id")
    last_order = db.get_order(last_id) if last_id else {}
    if last_order:
        show_confirmation(last_order)
    else:
        show_packs()
        st.divider()
        show_order_form()


# ===========================================================================
# 2. CLIENT AREA — credentials, follow-up only
# ===========================================================================

def show_client_login() -> None:
    st.markdown(f"### {esc(L('login_title'))}")
    st.caption(L("login_sub"))
    with st.form("client_login_form"):
        username = st.text_input(L("l_username"))
        password = st.text_input(L("l_password"), type="password")
        submitted = st.form_submit_button(L("l_submit"), type="primary")
    if submitted:
        customer = db.get_customer_by_username(username)
        if customer and db.verify_password(password, customer["password_hash"]):
            db.touch_customer_login(customer["id"])
            st.session_state["customer_id"] = customer["id"]
            st.rerun()
        else:
            st.error(L("l_error"))
    st.info(L("l_no_account"))
    st.link_button(L("l_wa_help"), config.wa_link(text=L("l_wa_msg")))


def steps_html(status: str) -> str:
    steps = config.PROGRESS
    if status in steps:
        current = steps.index(status)
    elif status == "cancelled":
        current = -1
    elif status == "revision":
        current = steps.index("delivered")
    else:
        current = 0
    rows = ['<div class="ccm-steps">']
    for i, code in enumerate(steps):
        if i < current:
            cls, mark = "done", "✅"
        elif i == current:
            cls, mark = "current", "👉"
        else:
            cls, mark = "wait", "⬜"
        rows.append(
            f'<div class="ccm-step {cls}"><span>{mark}</span>'
            f"<span>{esc(config.status_label(code, lang))}</span></div>"
        )
    rows.append("</div>")
    return "".join(rows)


def thread_html(messages: list[dict], for_admin: bool = False) -> str:
    parts = ['<div class="ccm-thread">']
    for m in messages:
        is_client = m["sender"] == "client"
        if for_admin:
            label = "Client" if is_client else "Team (you)"
        else:
            label = L("msg_you") if is_client else L("msg_team")
        cls = "client" if is_client else "admin"
        parts.append(
            f'<div class="ccm-msg {cls}"><div class="ccm-msg-meta">{esc(label)} · {esc(m["created_at"])}</div>'
            f'<div>{esc(m["body"])}</div></div>'
        )
    parts.append("</div>")
    return "".join(parts)


def show_client_dashboard(customer: dict) -> None:
    order = db.get_order(customer["order_id"])
    if not order:
        st.session_state.pop("customer_id", None)
        st.rerun()
        return

    top_l, top_r = st.columns([3, 1], vertical_alignment="center")
    top_l.markdown(f"### {esc(L('dash_hello', name=order['name']))}")
    if top_r.button(L("dash_logout"), key="client_logout"):
        st.session_state.pop("customer_id", None)
        st.rerun()

    st.info(L("dash_note"))

    with st.container(border=True):
        c1, c2, c3 = st.columns(3)
        c1.markdown(f"**{esc(L('dash_ref'))}**  \n{esc(order['ref'])}")
        c2.markdown(f"**{esc(L('dash_pack'))}**  \n{esc(order['pack'])} — {order['price']} DH")
        c3.markdown(f"**{esc(L('dash_status'))}**  \n{pill(order['status'], lang)}", unsafe_allow_html=True)
        st.markdown(f"**{esc(L('dash_position'))}**  \n{esc(order['position'])}")

    st.markdown(f"#### {esc(L('dash_progress'))}")
    st.markdown(steps_html(order["status"]), unsafe_allow_html=True)

    with st.expander(L("dash_history")):
        for item in db.history(order["id"]):
            note = f" — {item['note']}" if item.get("note") else ""
            st.markdown(
                f"- `{esc(item['changed_at'])}` — {esc(config.status_label(item['status'], lang))}{esc(note)}"
            )

    st.markdown(f"#### {esc(L('dash_docs'))}")
    docs = db.list_documents(order["id"], visible_only=True)
    if not docs:
        st.caption(L("dash_docs_empty"))
    for doc in docs:
        with st.container(border=True):
            st.markdown(f"**{esc(config.doc_label(doc['kind'], lang))}**")
            st.caption(doc["filename"])
            if doc["kind"] == "cv":
                data = docgen.build_cv_bytes(doc["content"])
            elif doc["kind"] == "cover":
                data = docgen.build_cover_bytes(doc["content"])
            else:
                data = docgen.build_recommendation_bytes(doc["content"])
            st.download_button(
                L("dash_dl", name=doc["filename"]),
                data=data,
                file_name=doc["filename"],
                mime=DOCX_MIME,
                key=f"client_dl_{doc['id']}",
            )

    st.markdown(f"#### {esc(L('dash_msgs'))}")
    messages = db.list_messages(order["id"])
    if messages:
        st.markdown(thread_html(messages), unsafe_allow_html=True)
    else:
        st.caption(L("dash_msgs_empty"))
    with st.form("client_msg_form", clear_on_submit=True):
        body = st.text_area("Message", placeholder=L("dash_msg_ph"), height=90, label_visibility="collapsed")
        sent = st.form_submit_button(L("dash_msg_send"), type="primary")
    if sent and body.strip():
        db.add_message(order["id"], "client", body)
        st.rerun()

    with st.expander(L("dash_acct")):
        with st.form("client_pw_form"):
            cur_pw = st.text_input(L("dash_cur_pw"), type="password")
            new_pw = st.text_input(L("dash_new_pw"), type="password")
            confirm_pw = st.text_input(L("dash_confirm_pw"), type="password")
            saved = st.form_submit_button(L("dash_save_pw"))
        if saved:
            if len(new_pw) < 6:
                st.error(L("dash_pw_len"))
            elif new_pw != confirm_pw:
                st.error(L("dash_pw_mismatch"))
            elif not db.change_customer_password(customer["id"], cur_pw, new_pw):
                st.error(L("dash_pw_err"))
            else:
                st.success(L("dash_pw_ok"))


with tab_client:
    current_customer = (
        db.get_customer(st.session_state.get("customer_id"))
        if st.session_state.get("customer_id")
        else None
    )
    if current_customer:
        show_client_dashboard(current_customer)
    else:
        show_client_login()


# ===========================================================================
# 3. ADMIN BACK OFFICE — credentials, status, documents
# ===========================================================================

CREDS_MSG = {
    "fr": (
        "Bonjour {name}, votre paiement est confirmé ✅\n"
        "Voici vos accès pour suivre votre commande {ref} :\n"
        "Identifiant : {username}\nMot de passe : {password}\n"
        "Suivez votre commande ici : {url}"
    ),
    "ar": (
        "مرحباً {name}، تم تأكيد دفعتك ✅\n"
        "بيانات الدخول لمتابعة طلبك {ref}:\n"
        "اسم المستخدم: {username}\nكلمة المرور: {password}\n"
        "تابع طلبك هنا: {url}"
    ),
    "en": (
        "Hello {name}, your payment is confirmed ✅\n"
        "Here is your access to follow order {ref}:\n"
        "Username: {username}\nPassword: {password}\n"
        "Follow your order here: {url}"
    ),
}


def creds_message(order: dict, creds: dict) -> str:
    template = CREDS_MSG.get(order.get("lang") or "fr", CREDS_MSG["fr"])
    return template.format(
        name=order["name"],
        ref=order["ref"],
        username=creds["username"],
        password=creds["password"],
        url=config.PORTAL_URL,
    )


def show_admin_login() -> None:
    st.markdown("### Admin access")
    st.caption("Back office for the service owner. Log in with the admin account created from ADMIN_USERNAME / ADMIN_PASSWORD.")
    with st.form("admin_login_form"):
        username = st.text_input("Admin username")
        password = st.text_input("Admin password", type="password")
        submitted = st.form_submit_button("Log in as admin", type="primary")
    if submitted:
        admin = db.verify_admin(username, password)
        if admin:
            st.session_state["admin_username"] = admin["username"]
            st.rerun()
        else:
            st.error("Wrong admin username or password.")


def admin_order_status_section(order: dict) -> None:
    oid = order["id"]
    with st.container(border=True):
        c1, c2 = st.columns([3, 2])
        with c1:
            st.markdown(f"**{esc(order['ref'])}** · created {esc(order['created_at'])}")
            st.markdown(
                f"**Name:** {esc(order['name'])}  \n"
                f"**Phone:** {esc(order['phone'])}  \n"
                f"**Email:** {esc(order['email'] or '—')}  \n"
                f"**Target job:** {esc(order['position'])}  \n"
                f"**Pack:** {esc(order['pack'])} — {order['price']} DH  \n"
                f"**Form language:** {esc(order['lang'])}"
            )
        with c2:
            st.markdown(f"**Status:** {pill(order['status'], 'en')}", unsafe_allow_html=True)
            st.caption(f"Client notes: {order['notes'] or '—'}")
            if order.get("phone"):
                st.link_button("Open WhatsApp with client", config.wa_link(order["phone"]))
            if order.get("payment_method"):
                st.caption(f"Payment saved: {order['payment_method']} · {order.get('payment_ref') or '—'}")

    with st.form(f"status_form_{oid}"):
        options = config.STATUS_IDS
        current_index = options.index(order["status"]) if order["status"] in options else 0
        new_status = st.selectbox(
            "New status", options, index=current_index,
            format_func=lambda s: config.status_label(s, "en"),
        )
        note = st.text_input("History note (optional)")
        if st.form_submit_button("Update status", type="primary"):
            db.update_status(oid, new_status, note)
            flash("admin_flash", "Status updated.")
            st.rerun()

    with st.form(f"payment_form_{oid}"):
        methods = list(config.PAYMENT_METHODS)
        cur_method = order.get("payment_method")
        method_index = methods.index(cur_method) if cur_method in methods else 0
        method = st.selectbox("Payment method", methods, index=method_index)
        pay_ref = st.text_input("Payment reference / receipt", value=order.get("payment_ref") or "")
        if st.form_submit_button("Save payment"):
            db.set_payment(oid, method, pay_ref)
            flash("admin_flash", "Payment saved.")
            st.rerun()

    with st.form(f"note_form_{oid}"):
        admin_note = st.text_area("Internal note (admin only)", value=order.get("admin_note") or "", height=90)
        if st.form_submit_button("Save note"):
            db.set_admin_note(oid, admin_note)
            flash("admin_flash", "Note saved.")
            st.rerun()

    with st.expander("Status history"):
        for item in db.history(oid):
            note = f" — {item['note']}" if item.get("note") else ""
            st.markdown(
                f"- `{esc(item['changed_at'])}` — {esc(config.status_label(item['status'], 'en'))}{esc(note)}"
            )


def admin_access_section(order: dict) -> None:
    oid = order["id"]
    customer = db.get_customer_by_order(oid)
    if customer:
        st.success(
            f"Access exists — username: **{customer['username']}** · created {customer['created_at']} · "
            f"last login: {customer['last_login'] or 'never'}"
        )
        if st.button("Generate a new password", key=f"newpw_{oid}"):
            password = db.reset_customer_password(customer["id"])
            st.session_state[f"creds_{oid}"] = {"username": customer["username"], "password": password}
            st.rerun()
    else:
        st.caption(
            "No client access yet. Create the access after you confirm the payment. "
            "The client can only follow the order and download finished documents."
        )
        if st.button("Create client access", key=f"createcred_{oid}", type="primary"):
            st.session_state[f"creds_{oid}"] = db.create_customer(oid)
            st.rerun()

    creds = st.session_state.get(f"creds_{oid}")
    if creds:
        st.warning(
            "Copy this password now and send it to the client. It is shown only here; "
            "you can generate a new one if you lose it."
        )
        st.code(
            f"Username: {creds['username']}\nPassword: {creds['password']}\nPortal: {config.PORTAL_URL}",
            language=None,
        )
        message = creds_message(order, creds)
        st.link_button("Send access on WhatsApp", config.wa_link(order["phone"], message), type="primary")


def show_doc_result(order: dict, doc: dict, preview: str, builder) -> None:
    oid = order["id"]
    kind = doc["kind"]
    with st.container(border=True):
        st.markdown(f"**Saved:** {esc(doc['title'])} · updated {esc(doc['updated_at'])}")
        visible = bool(doc["visible"])
        st.markdown("Client visibility: **visible** ✅" if visible else "Client visibility: **hidden** 🔒")
        c1, c2 = st.columns(2)
        c1.download_button(
            "Download .docx (admin)",
            data=builder(doc["content"]),
            file_name=doc["filename"],
            mime=DOCX_MIME,
            key=f"admin_dl_{kind}_{oid}",
        )
        if c2.button("Hide from client" if visible else "Publish to client", key=f"toggle_{kind}_{oid}"):
            db.set_document_visibility(oid, kind, not visible)
            flash("admin_flash", "Client visibility updated.")
            st.rerun()
        with st.expander("French text preview"):
            st.code(preview, language=None)


def admin_cv_section(order: dict) -> None:
    oid = order["id"]
    doc = db.get_document(oid, "cv")
    data = doc["content"] if doc else {}
    st.caption("ATS CV in French: one column, no photo, no date of birth, no marital status. Only you write and edit it.")
    default_langs = "\n".join(data.get("languages", [])) or "Arabe : langue maternelle\nFrançais : \nAnglais : "
    with st.form(f"cv_form_{oid}"):
        c1, c2 = st.columns(2)
        full_name = c1.text_input("Full name", value=data.get("full_name", order["name"]))
        city = c2.text_input("City, Morocco", value=data.get("city", ""))
        phone = c1.text_input("Phone (WhatsApp)", value=data.get("phone", order["phone"]))
        email = c2.text_input("Email", value=data.get("email", order["email"] or ""))
        profile = st.text_area("Professional profile (French, 3 lines)", value=data.get("profile", ""), height=110)
        skills = st.text_area(
            "Key skills (French, one per line)", value="\n".join(data.get("skills", [])), height=170
        )
        stored_jobs = data.get("jobs") or []
        jobs = []
        for i in range(3):
            job = stored_jobs[i] if i < len(stored_jobs) else {}
            with st.expander(f"Job {i + 1}" + (" (optional)" if i else ""), expanded=(i == 0)):
                title = st.text_input("Job title", value=job.get("title", ""), key=f"cv_j{i}_title_{oid}")
                company = st.text_input("Company, city", value=job.get("company", ""), key=f"cv_j{i}_company_{oid}")
                dates = st.text_input("Dates (example: 2023 – 2025)", value=job.get("dates", ""), key=f"cv_j{i}_dates_{oid}")
                bullets = st.text_area(
                    "Bullets (one per line, use numbers)",
                    value="\n".join(job.get("bullets", [])),
                    key=f"cv_j{i}_bullets_{oid}",
                    height=100,
                )
                jobs.append({"title": title, "company": company, "dates": dates, "bullets": bullets})
        education = st.text_area(
            "Education (French, one per line)", value="\n".join(data.get("education", [])), height=90
        )
        languages = st.text_area("Languages (French, one per line)", value=default_langs, height=100)
        publish = st.checkbox("Visible by the client", value=bool(doc and doc["visible"]))
        saved = st.form_submit_button("Generate and save CV", type="primary")

    if saved:
        content = {
            "full_name": full_name,
            "city": city,
            "phone": phone,
            "email": email,
            "profile": profile,
            "skills": docgen.lines(skills),
            "jobs": jobs,
            "education": docgen.lines(education),
            "languages": docgen.lines(languages),
        }
        try:
            docgen.build_cv_bytes(content)
        except Exception as exc:
            st.error(f"Could not build the CV: {exc}")
        else:
            db.save_document(
                oid, "cv", f"CV ATS — {full_name.strip()}", content,
                docgen.cv_filename(content), publish,
            )
            flash("admin_flash", "CV saved.")
            st.rerun()

    doc = db.get_document(oid, "cv")
    if doc:
        show_doc_result(order, doc, docgen.cv_text(doc["content"]), docgen.build_cv_bytes)


def default_cover_body(order: dict) -> str:
    position = (order.get("position") or "votre poste").strip()
    phone = order.get("phone") or ""
    return "\n".join(
        [
            f"Je vous écris pour le poste de {position} que vous avez publié.",
            f"Diplômé(e) de [établissement] en [année], je travaille comme {position} depuis [nombre] ans.",
            "[2 à 3 lignes avec des chiffres : réalisations principales, nombre de clients ou de projets, résultats.]",
            "Je lis les plans et je respecte les règles de sécurité sur chantier.",
            "Je travaille en équipe et je forme les nouveaux employés.",
            "Je suis disponible pour le Canada, mobile et titulaire d'un permis de conduire [type].",
            "Je parle arabe, français et anglais technique.",
            "Je suis prêt(e) à passer les certifications canadiennes et à apprendre les normes canadiennes.",
            "Je cherche un emploi stable et je veux m'installer à long terme au Canada.",
            "Je peux commencer dans un délai de [nombre] semaines après l'accord.",
            "Mon CV ci-joint détaille mes réalisations avec des chiffres.",
            f"Je suis joignable sur WhatsApp au {phone} pour un entretien vidéo.",
        ]
    )


def admin_cover_section(order: dict) -> None:
    oid = order["id"]
    doc = db.get_document(oid, "cover")
    data = doc["content"] if doc else {}
    stored_body = data.get("body")
    body_value = "\n".join(stored_body) if isinstance(stored_body, list) else (stored_body or default_cover_body(order))
    st.caption("French cover letter, about 15 lines. Only you write and edit it.")
    with st.form(f"cover_form_{oid}"):
        c1, c2 = st.columns(2)
        full_name = c1.text_input("Full name", value=data.get("full_name", order["name"]))
        city = c2.text_input("City, Morocco", value=data.get("city", ""))
        phone = c1.text_input("Phone (WhatsApp)", value=data.get("phone", order["phone"]))
        email = c2.text_input("Email", value=data.get("email", order["email"] or ""))
        c3, c4 = st.columns(2)
        recipient = c3.text_input("Recipient (example: Service des ressources humaines)", value=data.get("recipient", ""))
        company = c4.text_input("Company", value=data.get("company", ""))
        c5, c6 = st.columns(2)
        company_city = c5.text_input("Company city, province", value=data.get("company_city", ""))
        place_date = c6.text_input("Place and date (example: Agadir, le 21 décembre 2026)", value=data.get("place_date", ""))
        subject = st.text_input(
            "Subject", value=data.get("subject", f"Candidature au poste de {order['position'].strip()}")
        )
        greeting = st.text_input("Greeting", value=data.get("greeting", "Madame, Monsieur,"))
        body = st.text_area("Letter body (French, one paragraph per line)", value=body_value, height=280)
        closing = st.text_input(
            "Closing",
            value=data.get("closing", "Je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées."),
        )
        publish = st.checkbox("Visible by the client", value=bool(doc and doc["visible"]))
        saved = st.form_submit_button("Generate and save cover letter", type="primary")

    if saved:
        content = {
            "full_name": full_name,
            "city": city,
            "phone": phone,
            "email": email,
            "recipient": recipient,
            "company": company,
            "company_city": company_city,
            "place_date": place_date,
            "subject": subject,
            "greeting": greeting,
            "body": docgen.lines(body),
            "closing": closing,
        }
        try:
            docgen.build_cover_bytes(content)
        except Exception as exc:
            st.error(f"Could not build the cover letter: {exc}")
        else:
            db.save_document(
                oid, "cover", f"Lettre de motivation — {full_name.strip()}", content,
                docgen.cover_filename(content), publish,
            )
            flash("admin_flash", "Cover letter saved.")
            st.rerun()

    doc = db.get_document(oid, "cover")
    if doc:
        show_doc_result(order, doc, docgen.cover_text(doc["content"]), docgen.build_cover_bytes)


def default_recommendation_body() -> str:
    return "\n".join(
        [
            "Je soussigné(e) [nom du signataire], [fonction] chez [entreprise], atteste avoir supervisé [nom du candidat] pendant [nombre] ans.",
            "[Qualités professionnelles : compétences techniques, chiffres, comportement au travail.]",
            "[Travail en équipe, relation avec les clients, ponctualité, respect des règles de sécurité.]",
            "Je recommande sa candidature à toute entreprise canadienne.",
        ]
    )


def admin_recommendation_section(order: dict) -> None:
    oid = order["id"]
    doc = db.get_document(oid, "recommendation")
    data = doc["content"] if doc else {}
    stored_body = data.get("body")
    body_value = "\n".join(stored_body) if isinstance(stored_body, list) else (stored_body or default_recommendation_body())
    st.caption("French recommendation letter, written and signed by a former supervisor. Only you write and edit it.")
    with st.form(f"rec_form_{oid}"):
        c1, c2 = st.columns(2)
        candidate_name = c1.text_input("Candidate name", value=data.get("candidate_name", order["name"]))
        author_name = c2.text_input("Signer name", value=data.get("author_name", ""))
        c3, c4 = st.columns(2)
        author_title = c3.text_input("Signer job title", value=data.get("author_title", ""))
        organization = c4.text_input("Company / organization", value=data.get("organization", ""))
        c5, c6 = st.columns(2)
        author_contact = c5.text_input("Signer phone / email", value=data.get("author_contact", ""))
        place_date = c6.text_input("Place and date", value=data.get("place_date", ""))
        greeting = st.text_input("Greeting", value=data.get("greeting", "Madame, Monsieur,"))
        body = st.text_area("Letter body (French, one paragraph per line)", value=body_value, height=220)
        closing = st.text_input("Closing", value=data.get("closing", "Cordialement,"))
        publish = st.checkbox("Visible by the client", value=bool(doc and doc["visible"]))
        saved = st.form_submit_button("Generate and save recommendation letter", type="primary")

    if saved:
        content = {
            "candidate_name": candidate_name,
            "author_name": author_name,
            "author_title": author_title,
            "organization": organization,
            "author_contact": author_contact,
            "place_date": place_date,
            "greeting": greeting,
            "body": docgen.lines(body),
            "closing": closing,
        }
        try:
            docgen.build_recommendation_bytes(content)
        except Exception as exc:
            st.error(f"Could not build the recommendation letter: {exc}")
        else:
            db.save_document(
                oid, "recommendation", f"Lettre de recommandation — {candidate_name.strip()}", content,
                docgen.recommendation_filename(content), publish,
            )
            flash("admin_flash", "Recommendation letter saved.")
            st.rerun()

    doc = db.get_document(oid, "recommendation")
    if doc:
        show_doc_result(order, doc, docgen.recommendation_text(doc["content"]), docgen.build_recommendation_bytes)


def admin_messages_section(order: dict) -> None:
    oid = order["id"]
    db.mark_messages_read(oid)
    messages = db.list_messages(oid)
    if messages:
        st.markdown(thread_html(messages, for_admin=True), unsafe_allow_html=True)
    else:
        st.caption("No message from the client yet.")
    with st.form(f"reply_form_{oid}", clear_on_submit=True):
        body = st.text_area("Reply to the client", height=100)
        sent = st.form_submit_button("Send reply", type="primary")
    if sent and body.strip():
        db.add_message(oid, "admin", body)
        st.rerun()


def admin_settings_section(admin: dict) -> None:
    st.markdown("#### Admin settings")
    st.markdown(f"Portal version **{config.PORTAL_VERSION}** · database: `{db.path}`")
    if not config.NUMBER_IS_COMPLETE:
        st.error(
            f"WhatsApp number « {config.WHATSAPP_NUMBER} » has 7 digits after +212. "
            "A Moroccan mobile number has 9 digits. Fix WHATSAPP_DIGITS in portal/config.py."
        )
    if db.verify_password("admin123", admin["password_hash"]):
        st.warning("The default admin password is in use. Change it below before you publish the portal.")
    if any("[" in v for v in config.PAYMENT_METHODS.values()):
        st.info("Payment details are still placeholders. Edit PAYMENT_METHODS in portal/config.py.")
    with st.form("admin_pw_form"):
        cur_pw = st.text_input("Current password", type="password")
        new_pw = st.text_input("New password (at least 6 characters)", type="password")
        confirm_pw = st.text_input("Confirm new password", type="password")
        saved = st.form_submit_button("Change admin password")
    if saved:
        if not db.verify_password(cur_pw, admin["password_hash"]):
            st.error("Current password is wrong.")
        elif len(new_pw) < 6:
            st.error("The new password must have at least 6 characters.")
        elif new_pw != confirm_pw:
            st.error("The two passwords are not the same.")
        else:
            db.set_admin_password(admin["id"], new_pw)
            flash("admin_flash", "Admin password changed.")
            st.rerun()


def show_admin_area(admin: dict) -> None:
    top_l, top_r = st.columns([3, 1], vertical_alignment="center")
    top_l.markdown(f"### Back office — {esc(admin['username'])}")
    if top_r.button("Log out (admin)", key="admin_logout"):
        st.session_state.pop("admin_username", None)
        st.session_state.pop("admin_order_id", None)
        st.rerun()

    show_flash("admin_flash")

    counts = db.count_orders_by_status()
    unread = db.unread_client_messages()
    m = st.columns(6)
    m[0].metric("New", counts.get("new", 0))
    m[1].metric("Awaiting pay", counts.get("awaiting_payment", 0))
    m[2].metric("Paid", counts.get("paid", 0))
    m[3].metric("In progress", counts.get("in_progress", 0))
    m[4].metric("Delivered", counts.get("delivered", 0))
    m[5].metric("Unread msgs", unread)

    orders = db.list_orders()
    sections = [
        "Order & status",
        "Client access",
        "CV ATS",
        "Cover letter",
        "Recommendation letter",
        "Messages",
        "Admin settings",
    ]

    if not orders:
        st.info("No orders yet. New requests from the public form appear here.")
        admin_settings_section(admin)
        return

    ids = [o["id"] for o in orders]
    if st.session_state.get("admin_order_id") not in ids:
        st.session_state["admin_order_id"] = ids[0]
    if st.session_state.get("admin_section") not in sections:
        st.session_state["admin_section"] = sections[0]

    unread_by_order = {}
    for o in orders:
        unread_by_order[o["id"]] = sum(
            1 for msg in db.list_messages(o["id"]) if msg["sender"] == "client" and not msg["read"]
        )

    def order_label(oid: int) -> str:
        o = next((x for x in orders if x["id"] == oid), None)
        if not o:
            return str(oid)
        pending = unread_by_order.get(oid, 0)
        flag = f" · {pending} new msg" if pending else ""
        return f"{o['ref']} · {o['name']} · {o['pack']} · {config.status_label(o['status'], 'en')}{flag}"

    oid = st.selectbox("Order", ids, key="admin_order_id", format_func=order_label)
    section = st.selectbox("Section", sections, key="admin_section")
    order = db.get_order(oid)

    with st.expander(f"All orders ({len(orders)})"):
        st.dataframe(
            [
                {
                    "Ref": o["ref"],
                    "Created": o["created_at"],
                    "Name": o["name"],
                    "Phone": o["phone"],
                    "Pack": o["pack"],
                    "Price": o["price"],
                    "Status": o["status"],
                }
                for o in orders
            ],
            hide_index=True,
        )

    if section == "Order & status":
        admin_order_status_section(order)
    elif section == "Client access":
        admin_access_section(order)
    elif section == "CV ATS":
        admin_cv_section(order)
    elif section == "Cover letter":
        admin_cover_section(order)
    elif section == "Recommendation letter":
        admin_recommendation_section(order)
    elif section == "Messages":
        admin_messages_section(order)
    else:
        admin_settings_section(admin)


with tab_admin:
    current_admin = (
        db.get_admin(st.session_state.get("admin_username"))
        if st.session_state.get("admin_username")
        else None
    )
    if current_admin:
        show_admin_area(current_admin)
    else:
        show_admin_login()


st.divider()
st.caption(f"{config.BRAND_NAME} · v{config.PORTAL_VERSION}")

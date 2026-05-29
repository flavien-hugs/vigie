"""Construit le résumé sous trois formes : HTML (email), texte brut, SMS court.
N'utilise que la bibliothèque standard."""
import html
from collections import defaultdict
from datetime import date


def group_by_source(items):
    grouped = defaultdict(list)
    for it in items:
        grouped[it["source"]].append(it)
    return dict(grouped)


def build_text(items):
    today = date.today().isoformat()
    if not items:
        return f"Aucune nouvelle information aujourd'hui ({today})."
    grouped = group_by_source(items)
    lines = [f"Résumé quotidien — {today}", ""]
    for source, src_items in grouped.items():
        lines.append(f"== {source} ({len(src_items)}) ==")
        for it in src_items:
            lines.append(f"- {it['title']}")
            if it.get("url"):
                lines.append(f"  {it['url']}")
        lines.append("")
    lines.append(f"Total : {len(items)} infos")
    return "\n".join(lines)


def build_html(items):
    today = date.today().isoformat()
    if not items:
        return f"<p>Aucune nouvelle information aujourd'hui ({today}).</p>"
    grouped = group_by_source(items)
    parts = [
        '<div style="font-family:-apple-system,Segoe UI,Roboto,sans-serif;'
        'max-width:640px;margin:0 auto;color:#1a1a1a;">',
        f'<h1 style="font-size:20px;border-bottom:2px solid #e0e0e0;'
        f'padding-bottom:8px;">Résumé quotidien — {today}</h1>',
    ]
    for source, src_items in grouped.items():
        parts.append(
            f'<h2 style="font-size:16px;color:#444;margin-top:24px;">'
            f'{html.escape(source)} '
            f'<span style="color:#999;font-weight:normal;">({len(src_items)})</span></h2>'
        )
        parts.append('<ul style="padding-left:18px;line-height:1.6;">')
        for it in src_items:
            title = html.escape(it["title"])
            if it.get("url"):
                link = html.escape(it["url"])
                parts.append(
                    f'<li><a href="{link}" '
                    f'style="color:#1a5fb4;text-decoration:none;">{title}</a></li>'
                )
            else:
                parts.append(f"<li>{title}</li>")
        parts.append("</ul>")
    parts.append(
        f'<p style="color:#aaa;font-size:12px;margin-top:32px;">'
        f"Total : {len(items)} infos</p></div>"
    )
    return "\n".join(parts)


def build_sms_summary(items, max_len=320):
    """SMS court : un résumé ne tient pas en SMS, on envoie juste un décompte."""
    today = date.today().isoformat()
    if not items:
        return f"Résumé {today} : aucune nouvelle info."
    grouped = group_by_source(items)
    counts = ", ".join(f"{s} {len(v)}" for s, v in grouped.items())
    return f"Résumé {today} : {len(items)} infos ({counts}). Détails par email."[:max_len]

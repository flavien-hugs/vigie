"""Construit le résumé sous trois formes : HTML (email), texte brut, SMS court.

Le résumé est regroupé par **catégorie** ; la source de chaque info reste affichée.
N'utilise que la bibliothèque standard.
"""

from __future__ import annotations

import html
from collections import defaultdict
from collections.abc import Sequence
from datetime import date

from vigie.classify import DEFAULT_CATEGORY
from vigie.models import Item


def group_by_category(items: Sequence[Item]) -> dict[str, list[Item]]:
    """Regroupe par catégorie en conservant l'ordre d'apparition ; « Divers » en dernier."""
    grouped: dict[str, list[Item]] = defaultdict(list)
    for it in items:
        grouped[it.category or DEFAULT_CATEGORY].append(it)
    ordered = {k: v for k, v in grouped.items() if k != DEFAULT_CATEGORY}
    if DEFAULT_CATEGORY in grouped:
        ordered[DEFAULT_CATEGORY] = grouped[DEFAULT_CATEGORY]
    return ordered


def build_text(items: Sequence[Item]) -> str:
    today = date.today().isoformat()
    if not items:
        return f"Aucune nouvelle information aujourd'hui ({today})."
    lines = [f"Résumé quotidien — {today}", ""]
    for category, cat_items in group_by_category(items).items():
        lines.append(f"== {category} ({len(cat_items)}) ==")
        for it in cat_items:
            lines.append(f"- {it.title}  [{it.source}]")
            if it.url:
                lines.append(f"  {it.url}")
        lines.append("")
    lines.append(f"Total : {len(items)} infos")
    return "\n".join(lines)


def build_html(items: Sequence[Item]) -> str:
    today = date.today().isoformat()
    if not items:
        return f"<p>Aucune nouvelle information aujourd'hui ({today}).</p>"
    parts = [
        '<div style="font-family:-apple-system,Segoe UI,Roboto,sans-serif;'
        'max-width:640px;margin:0 auto;color:#1a1a1a;">',
        f'<h1 style="font-size:20px;border-bottom:2px solid #e0e0e0;'
        f'padding-bottom:8px;">Résumé quotidien — {today}</h1>',
    ]
    for category, cat_items in group_by_category(items).items():
        parts.append(
            f'<h2 style="font-size:16px;color:#444;margin-top:24px;">'
            f"{html.escape(category)} "
            f'<span style="color:#999;font-weight:normal;">({len(cat_items)})</span></h2>'
        )
        parts.append('<ul style="padding-left:18px;line-height:1.6;">')
        for it in cat_items:
            title = html.escape(it.title)
            source = f' <span style="color:#999;font-size:12px;">— {html.escape(it.source)}</span>'
            if it.url:
                link = html.escape(it.url)
                parts.append(
                    f'<li><a href="{link}" '
                    f'style="color:#1a5fb4;text-decoration:none;">{title}</a>{source}</li>'
                )
            else:
                parts.append(f"<li>{title}{source}</li>")
        parts.append("</ul>")
    parts.append(
        f'<p style="color:#aaa;font-size:12px;margin-top:32px;">'
        f"Total : {len(items)} infos</p></div>"
    )
    return "\n".join(parts)


def build_sms_summary(items: Sequence[Item], max_len: int = 320) -> str:
    """SMS court : un résumé ne tient pas en SMS, on envoie un décompte par catégorie."""
    today = date.today().isoformat()
    if not items:
        return f"Résumé {today} : aucune nouvelle info."
    counts = ", ".join(f"{c} {len(v)}" for c, v in group_by_category(items).items())
    return f"Résumé {today} : {len(items)} infos ({counts}). Détails par email."[:max_len]

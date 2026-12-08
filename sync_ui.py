#!/usr/bin/env python3
"""
Shared Option 1 Glassmorphic Sync Modal for Streamlit control-center pages.
Replaces the cramped button spinner with a centered frosted-glass stepper overlay.
"""
from __future__ import annotations

import html as html_lib
from typing import Dict, List


def render_sync_modal(
    placeholder,
    title: str,
    step: int,
    total_steps: int,
    items: List[Dict[str, str]],
) -> None:
    """Render a centered glassmorphic sync overlay into a Streamlit st.empty() placeholder."""
    pct = min(100, max(0, int(round((step / max(1, total_steps)) * 100))))
    rows_html = []
    for item in items:
        state = item.get("state", "pending")
        label = html_lib.escape(str(item.get("label", "")))
        detail = html_lib.escape(str(item.get("detail", "")))
        if state == "done":
            icon = '<span style="color:#4ade80;font-weight:800;margin-right:8px;">✓</span>'
            det_color = "#4ade80"
        elif state == "running":
            icon = '<span style="color:#e6b34b;font-weight:800;margin-right:8px;display:inline-block;animation:syncSpin 1s linear infinite;">⟳</span>'
            det_color = "#e6b34b"
        elif state == "error":
            icon = '<span style="color:#f87171;font-weight:800;margin-right:8px;">!</span>'
            det_color = "#f87171"
        else:
            icon = '<span style="color:#64748b;font-weight:700;margin-right:8px;">○</span>'
            det_color = "#64748b"

        rows_html.append(
            f'<div style="display:flex;justify-content:space-between;align-items:center;'
            f'font-size:12.5px;padding:7px 0;border-bottom:1px solid rgba(255,255,255,0.06);">'
            f'<span style="color:#e2e8f0;">{icon}{label}</span>'
            f'<span class="tabular-num" style="color:{det_color};font-weight:600;font-size:11.5px;">{detail}</span>'
            f'</div>'
        )

    placeholder.html(
        f"""
        <style>
        @keyframes syncSpin {{
            from {{ transform: rotate(0deg); }}
            to {{ transform: rotate(360deg); }}
        }}
        </style>
        <div style="position:fixed;inset:0;background:rgba(2,6,23,0.74);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);z-index:999999;display:flex;align-items:center;justify-content:center;padding:16px;" aria-busy="true">
            <div style="width:100%;max-width:460px;background:rgba(14,20,37,0.96);border:1px solid rgba(230,179,75,0.38);border-radius:16px;padding:20px 22px;box-shadow:0 24px 60px rgba(0,0,0,0.75);font-family:-apple-system,BlinkMacSystemFont,'Inter',sans-serif;">
                <div style="display:flex;justify-content:space-between;align-items:center;">
                    <span style="font-size:14.5px;font-weight:700;color:#f8fafc;">{html_lib.escape(title)}</span>
                    <span class="tabular-num" style="font-size:11.5px;font-weight:700;color:#e6b34b;">Step {step} of {total_steps} · {pct}%</span>
                </div>
                <div style="height:6px;background:#1e293b;border-radius:99px;overflow:hidden;margin:12px 0 14px 0;">
                    <div style="height:100%;width:{pct}%;background:linear-gradient(90deg,#d4af37,#f59e0b);border-radius:99px;transition:width 200ms ease;"></div>
                </div>
                <div>{"".join(rows_html)}</div>
            </div>
        </div>
        """
    )

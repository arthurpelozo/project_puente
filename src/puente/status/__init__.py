"""Receipt-code status page and consent management under ``/estado`` (Phase 3).

Receipt codes travel only in POST bodies, never in URLs, so they cannot end
up in browser history, proxy logs or the Referer header.
"""

"""Anonymous intake under ``/reportar`` (design section 7, Phase 3).

Requests on these routes arrive without client address or User-Agent
(see ``puente.web.privacy``). Code here must not try to recover them.
"""

"""Install Project Oracle's shared FootyStats budget hook before application code."""
try:
    from scripts.footystats_shared_budget import install_http_attempt_hook
    install_http_attempt_hook()
except Exception:
    import os
    if os.environ.get("ORACLE_FOOTYSTATS_BUDGET_REQUIRED", "").lower() in {"1", "true", "yes"}:
        raise

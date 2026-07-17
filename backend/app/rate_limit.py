"""
Rate limiter global (slowapi).

Aislado en su propio módulo para evitar import circular entre `app.main`
(ya que `main.py` importa los routers, y éstos necesitan el limiter).

Uso:
    from app.rate_limit import limiter
    @limiter.limit("5/minute")
"""
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

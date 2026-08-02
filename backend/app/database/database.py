import socket
from urllib.parse import quote, urlparse, urlunparse

import dns.resolver
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import settings


def _resolve_ipv6_database_url(database_url: str) -> str:
    parsed = urlparse(database_url)
    host = parsed.hostname

    if not host or host.startswith("["):
        return database_url

    try:
        socket.getaddrinfo(host, parsed.port or 5432, family=socket.AF_UNSPEC)
        return database_url
    except OSError:
        pass

    try:
        answers = dns.resolver.resolve(host, "AAAA")
    except Exception:
        return database_url

    ipv6_address = None
    for answer in answers:
        ipv6_address = answer.to_text()
        break

    if not ipv6_address:
        return database_url

    userinfo = ""
    if parsed.username:
        userinfo += quote(parsed.username, safe="")
        if parsed.password:
            userinfo += ":" + quote(parsed.password, safe="")
        userinfo += "@"

    host_part = f"[{ipv6_address}]"
    if parsed.port:
        host_part += f":{parsed.port}"

    normalized = parsed._replace(netloc=f"{userinfo}{host_part}")
    return urlunparse(normalized)


def _build_connect_args(database_url: str) -> dict:
    parsed = urlparse(database_url)
    if parsed.scheme.startswith("postgres"):
        return {"sslmode": "require"}
    return {}


engine = create_engine(
    _resolve_ipv6_database_url(settings.DATABASE_URL),
    future=True,
    pool_pre_ping=True,
    connect_args=_build_connect_args(settings.DATABASE_URL),
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    future=True,
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()
import socket
from urllib.parse import quote, urlparse, urlunparse

import dns.resolver
from pydantic_settings import BaseSettings, SettingsConfigDict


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

    new_netloc = f"{userinfo}{host_part}"
    normalized = parsed._replace(netloc=new_netloc)

    return urlunparse(normalized)


class Settings(BaseSettings):

    # ==========================================================
    # Database
    # ==========================================================

    DATABASE_URL: str

    GROQ_API_KEY: str = ""

    LLM_PROVIDER: str = "ollama"

    OLLAMA_MODEL: str = "llama3.2"

    GROQ_MODEL: str = "llama-3.1-8b-instant"

    # ==========================================================
    # JWT Authentication
    # ==========================================================

    SECRET_KEY: str

    ALGORITHM: str = "HS256"

    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True
    )


settings = Settings()
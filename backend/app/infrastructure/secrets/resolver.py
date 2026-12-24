import os
from abc import ABC, abstractmethod


class SecretResolver(ABC):
    """Resolves secret references (e.g., env://DEEPGRAM_API_KEY) without storing plaintext in DB."""

    @abstractmethod
    def resolve(self, reference_uri: str) -> str | None:
        raise NotImplementedError


class EnvSecretResolver(SecretResolver):
    PREFIX = "env://"

    def resolve(self, reference_uri: str) -> str | None:
        if not reference_uri.startswith(self.PREFIX):
            raise ValueError(f"Unsupported secret reference scheme: {reference_uri}")
        env_key = reference_uri[len(self.PREFIX) :].strip()
        if not env_key:
            return None
        return os.getenv(env_key)

class ProviderError(Exception):
    """Base exception for all AI provider errors."""

    def __init__(
        self,
        message: str,
        *,
        provider_slug: str = "unknown",
        retryable: bool = False,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.provider_slug = provider_slug
        self.retryable = retryable
        self.status_code = status_code


class ProviderTimeoutError(ProviderError):
    def __init__(self, message: str, *, provider_slug: str = "unknown") -> None:
        super().__init__(message, provider_slug=provider_slug, retryable=True, status_code=504)


class ProviderRateLimitError(ProviderError):
    def __init__(self, message: str, *, provider_slug: str = "unknown") -> None:
        super().__init__(message, provider_slug=provider_slug, retryable=True, status_code=429)


class ProviderAuthError(ProviderError):
    def __init__(self, message: str, *, provider_slug: str = "unknown") -> None:
        super().__init__(message, provider_slug=provider_slug, retryable=False, status_code=401)


class ProviderUnavailableError(ProviderError):
    def __init__(self, message: str, *, provider_slug: str = "unknown") -> None:
        super().__init__(message, provider_slug=provider_slug, retryable=True, status_code=503)


class ProviderCapabilityError(ProviderError):
    def __init__(self, message: str, *, provider_slug: str = "unknown") -> None:
        super().__init__(message, provider_slug=provider_slug, retryable=False, status_code=400)


class ProviderCircuitOpenError(ProviderError):
    def __init__(self, message: str, *, provider_slug: str = "unknown") -> None:
        super().__init__(message, provider_slug=provider_slug, retryable=True, status_code=503)


class ProviderConfigurationError(ProviderError):
    def __init__(self, message: str, *, provider_slug: str = "unknown") -> None:
        super().__init__(message, provider_slug=provider_slug, retryable=False, status_code=400)

import httpx

from app.modules.providers.exceptions import (
    ProviderAuthError,
    ProviderError,
    ProviderRateLimitError,
    ProviderTimeoutError,
    ProviderUnavailableError,
)


def raise_for_provider_status(response: httpx.Response, *, provider_slug: str) -> None:
    if response.is_success:
        return
    status = response.status_code
    if status in (401, 403):
        raise ProviderAuthError(
            f"Authentication failed for provider '{provider_slug}' (HTTP {status}).",
            provider_slug=provider_slug,
        )
    if status == 429:
        raise ProviderRateLimitError(
            f"Rate limit exceeded for provider '{provider_slug}'.",
            provider_slug=provider_slug,
        )
    if status >= 500:
        raise ProviderUnavailableError(
            f"Provider '{provider_slug}' returned HTTP {status}.",
            provider_slug=provider_slug,
        )
    raise ProviderError(
        f"Provider '{provider_slug}' request failed (HTTP {status}).",
        provider_slug=provider_slug,
        retryable=False,
        status_code=status,
    )


def map_httpx_exception(exc: Exception, *, provider_slug: str) -> ProviderError:
    if isinstance(exc, httpx.TimeoutException):
        return ProviderTimeoutError(
            f"Request to provider '{provider_slug}' timed out.",
            provider_slug=provider_slug,
        )
    return ProviderUnavailableError(
        f"Network error contacting provider '{provider_slug}': {exc.__class__.__name__}.",
        provider_slug=provider_slug,
    )

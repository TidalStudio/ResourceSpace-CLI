"""ResourceSpace API client."""

from __future__ import annotations

import hashlib
from typing import Any
from urllib.parse import urlencode

import httpx

from resourcespace_cli.config import Config
from resourcespace_cli.exceptions import APIError, ConfigurationError


class ResourceSpaceClient:
    """Client for interacting with the ResourceSpace API."""

    def __init__(self, config: Config) -> None:
        """Initialize the client with configuration.

        Args:
            config: Configuration object with API credentials.

        Raises:
            ConfigurationError: If configuration is incomplete.
        """
        if not config.is_complete():
            raise ConfigurationError(
                "Configuration is incomplete. Run 'rs config get' to see missing values."
            )

        self.api_url = config.api_url
        self.api_key = config.api_key
        self.user = config.user
        self._client = httpx.Client(timeout=30.0)

    def _sign_query(self, query: str) -> str:
        """Generate SHA256 signature for API request.

        Args:
            query: The query string to sign (without the sign parameter).

        Returns:
            SHA256 hexadecimal hash of api_key + query.
        """
        return hashlib.sha256(f"{self.api_key}{query}".encode()).hexdigest()

    def _build_query(self, function: str, **params: Any) -> str:
        """Build the query string for an API request.

        Args:
            function: The API function name.
            **params: Additional parameters for the function.

        Returns:
            URL-encoded query string.
        """
        query_params = {"user": self.user, "function": function, **params}
        return urlencode(query_params)

    def call(self, function: str, **params: Any) -> Any:
        """Make an API call to ResourceSpace.

        Args:
            function: The API function name.
            **params: Additional parameters for the function.

        Returns:
            Parsed JSON response from the API.

        Raises:
            APIError: If the API returns an error or request fails.
        """
        query = self._build_query(function, **params)
        sign = self._sign_query(query)

        url = f"{self.api_url}?{query}&sign={sign}"

        try:
            response = self._client.get(url)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            raise APIError(f"API request failed: {e.response.status_code}") from e
        except httpx.RequestError as e:
            raise APIError(f"Request failed: {e}") from e
        except ValueError as e:
            raise APIError(f"Invalid JSON response: {e}") from e

    def get_user_collections(self) -> list[dict[str, Any]]:
        """Get all collections for the authenticated user.

        Returns:
            List of collection dictionaries with ref, name, and count fields.
        """
        return self.call("get_user_collections")

    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()

    def __enter__(self) -> ResourceSpaceClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

"""Resource API functions for ResourceSpace CLI."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from resourcespace_cli.client import ResourceSpaceClient


def get_resource_data(client: ResourceSpaceClient, resource_id: int) -> dict[str, Any]:
    """Get metadata for a single resource.

    Args:
        client: An authenticated ResourceSpace API client.
        resource_id: The resource ID to fetch.

    Returns:
        Resource dictionary with metadata fields.
    """
    result: dict[str, Any] = client.call("get_resource_data", resource=resource_id)
    return result


def get_resource_path(
    client: ResourceSpaceClient,
    resource_id: int,
    *,
    size: str = "",
) -> str:
    """Get the download path/URL for a resource.

    Args:
        client: An authenticated ResourceSpace API client.
        resource_id: The resource ID.
        size: Size variant (empty for original).

    Returns:
        Download URL for the resource.
    """
    result: str = client.call("get_resource_path", resource=resource_id, size=size)
    return result

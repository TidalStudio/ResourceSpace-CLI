"""Collections commands for ResourceSpace CLI."""

from __future__ import annotations

import json
from typing import Any

import click
from rich.console import Console
from rich.table import Table

from resourcespace_cli.api.resources import get_collection
from resourcespace_cli.api.search import do_search
from resourcespace_cli.client import ResourceSpaceClient
from resourcespace_cli.config import load_config
from resourcespace_cli.exceptions import APIError
from resourcespace_cli.output import get_console
from resourcespace_cli.utils.errors import handle_exception
from resourcespace_cli.utils.validation import validate_collection_show


@click.group()
def collections() -> None:
    """Manage ResourceSpace collections."""


@collections.command("list")
@click.pass_context
def collections_list(ctx: click.Context) -> None:
    """List all available collections.

    Displays collection ID, name, and resource count for each collection.

    \b
    Examples:
        rs collections list
        rs --json collections list
    """
    json_output: bool = ctx.obj.get("json_output", False)

    try:
        config = load_config()

        with ResourceSpaceClient(config) as client:
            collections_data = client.get_user_collections()

        if json_output:
            click.echo(
                json.dumps(
                    {
                        "status": "success",
                        "collections": collections_data,
                        "count": len(collections_data),
                    },
                    indent=2,
                )
            )
        else:
            console = get_console(ctx)
            _print_collections_table(console, collections_data)

    except Exception as e:
        handle_exception(ctx, e)


def _print_collections_table(console: Console, collections_data: list[dict[str, Any]]) -> None:
    """Print collections as a Rich table.

    Args:
        console: Rich Console instance.
        collections_data: List of collection dictionaries from the API.
    """
    if not collections_data:
        console.print("[dim]No collections found.[/dim]")
        return

    table = Table(title="Collections")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Name", style="green")
    table.add_column("Resources", style="yellow", justify="right")

    for collection in collections_data:
        coll_id = str(collection.get("ref", collection.get("id", "?")))
        name = collection.get("name", "Unnamed")
        count = str(collection.get("count", collection.get("resource_count", "?")))

        table.add_row(coll_id, name, count)

    console.print()
    console.print(table)
    console.print()
    console.print(f"[dim]Total: {len(collections_data)} collection(s)[/dim]")


@collections.command("show")
@click.argument("collection_id", type=int)
@click.option(
    "--page",
    type=int,
    default=1,
    help="Page number (default: 1).",
)
@click.option(
    "--limit",
    type=int,
    default=20,
    help="Results per page (default: 20).",
)
@click.pass_context
def collections_show(
    ctx: click.Context,
    collection_id: int,
    page: int,
    limit: int,
) -> None:
    """Show resources in a collection.

    Displays all resources within the specified collection, with pagination support.

    \b
    Examples:
        rs collections show 1
        rs --json collections show 1
        rs collections show 1 --page 2 --limit 50
    """
    json_output: bool = ctx.obj.get("json_output", False)

    try:
        validated = validate_collection_show(
            collection_id=collection_id,
            page=page,
            limit=limit,
        )

        offset = (validated.page - 1) * validated.limit

        config = load_config()

        with ResourceSpaceClient(config) as client:
            # Verify collection exists first
            try:
                collection_info = get_collection(client, validated.collection_id)
            except Exception:
                raise APIError(
                    f"Collection {validated.collection_id} not found or not accessible."
                )

            # Search for resources in the collection
            results = do_search(
                client,
                f"!collection{validated.collection_id}",
                offset=offset,
                limit=validated.limit,
            )

        collection_name = collection_info.get("name", f"Collection {validated.collection_id}")

        if json_output:
            click.echo(
                json.dumps(
                    {
                        "status": "success",
                        "collection_id": validated.collection_id,
                        "collection_name": collection_name,
                        "resources": results,
                        "count": len(results),
                        "page": validated.page,
                        "limit": validated.limit,
                    },
                    indent=2,
                )
            )
        else:
            _print_collection_resources_table(
                ctx, results, collection_name, validated.page, validated.limit
            )

    except Exception as e:
        handle_exception(ctx, e)


def _print_collection_resources_table(
    ctx: click.Context,
    resources: list[dict[str, Any]],
    collection_name: str,
    page: int,
    limit: int,
) -> None:
    """Print collection resources as a Rich table.

    Args:
        ctx: Click context.
        resources: List of resource dictionaries from the API.
        collection_name: Name of the collection.
        page: Current page number.
        limit: Results per page.
    """
    console = get_console(ctx)

    if not resources:
        console.print(f"[dim]No resources found in '{collection_name}'.[/dim]")
        return

    table = Table(title=f"Resources in '{collection_name}'")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Title", style="green")
    table.add_column("Preview URL", style="blue")

    for resource in resources:
        resource_id = str(resource.get("ref", resource.get("id", "?")))
        title = resource.get("field8", resource.get("title", "Untitled"))
        preview_url = _build_preview_url(resource)

        table.add_row(resource_id, title, preview_url)

    console.print()
    console.print(table)
    console.print()
    console.print(f"[dim]Page {page} | Showing {len(resources)} resource(s) (limit: {limit})[/dim]")


def _build_preview_url(resource: dict[str, Any]) -> str:
    """Build a preview URL for a resource.

    Args:
        resource: Resource dictionary from the API.

    Returns:
        Preview URL string or placeholder if not available.
    """
    preview_url = resource.get("preview", resource.get("url_pre", ""))

    if preview_url:
        return str(preview_url)

    return "[dim]N/A[/dim]"

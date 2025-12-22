"""Integration tests for the collections command."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner
from pytest_httpx import HTTPXMock

from resourcespace_cli.main import main


@pytest.fixture
def get_collection_pattern() -> re.Pattern[str]:
    """Pattern matching get_collection API calls."""
    return re.compile(r".*function=get_collection.*")


class TestCollectionsList:
    """Integration tests for rs collections list command."""

    def test_collections_list_text_output(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        collections_url_pattern: re.Pattern[str],
        sample_collections: list[dict[str, Any]],
    ) -> None:
        """Test listing collections with default text output."""
        httpx_mock.add_response(
            url=collections_url_pattern,
            json=sample_collections,
        )

        result = cli_runner.invoke(main, ["collections", "list"])

        assert result.exit_code == 0
        assert "Nature Photos" in result.output
        assert "Architecture" in result.output
        assert "Portraits" in result.output
        assert "25" in result.output  # count

    def test_collections_list_json_output(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        collections_url_pattern: re.Pattern[str],
        sample_collections: list[dict[str, Any]],
    ) -> None:
        """Test listing collections with JSON output."""
        httpx_mock.add_response(
            url=collections_url_pattern,
            json=sample_collections,
        )

        result = cli_runner.invoke(main, ["--json", "collections", "list"])

        assert result.exit_code == 0
        output = json.loads(result.output)
        assert output["status"] == "success"
        assert output["count"] == 3
        assert len(output["collections"]) == 3

    def test_collections_list_empty(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        collections_url_pattern: re.Pattern[str],
    ) -> None:
        """Test listing collections when none exist."""
        httpx_mock.add_response(
            url=collections_url_pattern,
            json=[],
        )

        result = cli_runner.invoke(main, ["collections", "list"])

        assert result.exit_code == 0
        assert "No collections found" in result.output

    def test_collections_list_empty_json(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        collections_url_pattern: re.Pattern[str],
    ) -> None:
        """Test listing empty collections with JSON output."""
        httpx_mock.add_response(
            url=collections_url_pattern,
            json=[],
        )

        result = cli_runner.invoke(main, ["--json", "collections", "list"])

        assert result.exit_code == 0
        output = json.loads(result.output)
        assert output["count"] == 0
        assert output["collections"] == []


class TestCollectionsShow:
    """Integration tests for rs collections show command."""

    def test_collections_show_text_output(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        get_collection_pattern: re.Pattern[str],
        search_url_pattern: re.Pattern[str],
        sample_search_results: list[dict[str, Any]],
    ) -> None:
        """Test showing collection resources with default text output."""
        httpx_mock.add_response(
            url=get_collection_pattern,
            json={"ref": "1", "name": "Nature Photos", "count": "25"},
        )
        httpx_mock.add_response(
            url=search_url_pattern,
            json=sample_search_results,
        )

        result = cli_runner.invoke(main, ["collections", "show", "1"])

        assert result.exit_code == 0
        assert "Nature Photos" in result.output
        assert "Sunset Landscape" in result.output
        assert "101" in result.output  # resource ID

    def test_collections_show_json_output(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        get_collection_pattern: re.Pattern[str],
        search_url_pattern: re.Pattern[str],
        sample_search_results: list[dict[str, Any]],
    ) -> None:
        """Test showing collection resources with JSON output."""
        httpx_mock.add_response(
            url=get_collection_pattern,
            json={"ref": "1", "name": "Nature Photos", "count": "25"},
        )
        httpx_mock.add_response(
            url=search_url_pattern,
            json=sample_search_results,
        )

        result = cli_runner.invoke(main, ["--json", "collections", "show", "1"])

        assert result.exit_code == 0
        output = json.loads(result.output)
        assert output["status"] == "success"
        assert output["collection_id"] == 1
        assert output["collection_name"] == "Nature Photos"
        assert output["count"] == 3
        assert len(output["resources"]) == 3

    def test_collections_show_pagination(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        get_collection_pattern: re.Pattern[str],
        search_url_pattern: re.Pattern[str],
        sample_search_results: list[dict[str, Any]],
    ) -> None:
        """Test showing collection resources with pagination options."""
        httpx_mock.add_response(
            url=get_collection_pattern,
            json={"ref": "1", "name": "Nature Photos", "count": "25"},
        )
        httpx_mock.add_response(
            url=search_url_pattern,
            json=sample_search_results[:1],  # Simulate limited results
        )

        result = cli_runner.invoke(
            main, ["collections", "show", "1", "--page", "2", "--limit", "10"]
        )

        assert result.exit_code == 0
        assert "Page 2" in result.output
        assert "limit: 10" in result.output

    def test_collections_show_json_pagination(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        get_collection_pattern: re.Pattern[str],
        search_url_pattern: re.Pattern[str],
        sample_search_results: list[dict[str, Any]],
    ) -> None:
        """Test showing collection resources with JSON output and pagination."""
        httpx_mock.add_response(
            url=get_collection_pattern,
            json={"ref": "1", "name": "Nature Photos", "count": "25"},
        )
        httpx_mock.add_response(
            url=search_url_pattern,
            json=sample_search_results,
        )

        result = cli_runner.invoke(
            main, ["--json", "collections", "show", "1", "--page", "3", "--limit", "50"]
        )

        assert result.exit_code == 0
        output = json.loads(result.output)
        assert output["page"] == 3
        assert output["limit"] == 50

    def test_collections_show_empty(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        get_collection_pattern: re.Pattern[str],
        search_url_pattern: re.Pattern[str],
    ) -> None:
        """Test showing collection with no resources."""
        httpx_mock.add_response(
            url=get_collection_pattern,
            json={"ref": "1", "name": "Empty Collection", "count": "0"},
        )
        httpx_mock.add_response(
            url=search_url_pattern,
            json=[],
        )

        result = cli_runner.invoke(main, ["collections", "show", "1"])

        assert result.exit_code == 0
        assert "No resources found" in result.output

    def test_collections_show_empty_json(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        get_collection_pattern: re.Pattern[str],
        search_url_pattern: re.Pattern[str],
    ) -> None:
        """Test showing empty collection with JSON output."""
        httpx_mock.add_response(
            url=get_collection_pattern,
            json={"ref": "1", "name": "Empty Collection", "count": "0"},
        )
        httpx_mock.add_response(
            url=search_url_pattern,
            json=[],
        )

        result = cli_runner.invoke(main, ["--json", "collections", "show", "1"])

        assert result.exit_code == 0
        output = json.loads(result.output)
        assert output["count"] == 0
        assert output["resources"] == []

    def test_collections_show_invalid_collection(
        self,
        httpx_mock: HTTPXMock,
        integration_env: Path,
        cli_runner: CliRunner,
        get_collection_pattern: re.Pattern[str],
    ) -> None:
        """Test showing non-existent collection."""
        httpx_mock.add_response(
            url=get_collection_pattern,
            status_code=404,
            json={"error": "Collection not found"},
        )

        result = cli_runner.invoke(main, ["collections", "show", "9999"])

        assert result.exit_code == 1
        assert "not found" in result.output.lower() or "error" in result.output.lower()

    def test_collections_show_invalid_page(
        self,
        integration_env: Path,
        cli_runner: CliRunner,
    ) -> None:
        """Test showing collection with invalid page number."""
        result = cli_runner.invoke(main, ["collections", "show", "1", "--page", "0"])

        assert result.exit_code == 1
        assert "error" in result.output.lower()

    def test_collections_show_invalid_limit(
        self,
        integration_env: Path,
        cli_runner: CliRunner,
    ) -> None:
        """Test showing collection with invalid limit."""
        result = cli_runner.invoke(main, ["collections", "show", "1", "--limit", "0"])

        assert result.exit_code == 1
        assert "error" in result.output.lower()

    def test_collections_show_invalid_collection_id(
        self,
        integration_env: Path,
        cli_runner: CliRunner,
    ) -> None:
        """Test showing collection with invalid collection ID."""
        result = cli_runner.invoke(main, ["collections", "show", "0"])

        assert result.exit_code == 1
        assert "error" in result.output.lower()

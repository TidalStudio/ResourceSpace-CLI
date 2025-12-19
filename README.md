# ResourceSpace-CLI

A command-line tool for interacting with ResourceSpace digital asset management systems.

## Installation

```bash
pip install resourcespace-cli
```

For development:

```bash
git clone https://github.com/TidalStudio/ResourceSpace-CLI.git
cd ResourceSpace-CLI
pip install -e ".[dev]"
```

## Usage

```bash
rs --help
```

## Development

This project uses:
- [Click](https://click.palletsprojects.com/) for CLI framework
- [httpx](https://www.python-httpx.org/) for HTTP requests
- [Rich](https://rich.readthedocs.io/) for terminal formatting
- [Ruff](https://docs.astral.sh/ruff/) for linting and formatting

### Linting

```bash
ruff check src/
ruff format src/
```

## License

MIT License - see [LICENSE](LICENSE) for details.

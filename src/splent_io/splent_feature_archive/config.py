"""
archive feature configuration.

[tool.splent.config_schema] in pyproject.toml declares every key this
feature reads, and the framework resolves each one into app.config, typed,
right after inject_config: the default, the product's [tool.splent.config],
then the environment. ARCHIVE_NAV is bound at runtime: the settings panel
may change it.
"""


def inject_config(app):
    """Nothing to derive: the framework resolves every declared key."""

from splent_framework.blueprints.base_blueprint import create_blueprint

archive_bp = create_blueprint(__name__)


def init_feature(app):
    # Whether the archive is advertised in the menu is a decision somebody
    # revisits: it goes in the panel. Where it is served from and where its
    # files live are not, since both are read when the routes are built and
    # a value typed here would appear to do nothing until a restart.
    from splent_framework.settings.settings_schema import register_settings

    register_settings(
        "archive",
        "Archive",
        [
            {
                "key": "nav",
                "env": "ARCHIVE_NAV",
                "type": "bool",
                "default": "1",
                "label": "Show the archive in the menu",
                "help": (
                    "Turning it off keeps every link into the archive "
                    "working; it only stops advertising it."
                ),
            },
        ],
        icon="archive",
    )


def inject_context_vars(app):
    return {}

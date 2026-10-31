from splent_framework.blueprints.base_blueprint import create_blueprint

archive_bp = create_blueprint(__name__)


def init_feature(app):
    # Whether the archive is advertised in the menu is a decision somebody
    # revisits: it goes in the panel. Where it is served from and where its
    # files live are not, since both are read when the routes are built and
    # a value typed here would appear to do nothing until a restart.
    from splent_framework.settings.settings_schema import register_settings

    # The field is ARCHIVE_NAV's, the one runtime parameter of the schema.
    register_settings("archive", "Archive", icon="archive")


def inject_context_vars(app):
    return {}

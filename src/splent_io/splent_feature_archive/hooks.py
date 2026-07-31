"""A way into the archive from the wiki that replaced it.

Shown only when there is an archive to show, so a product that installs
this feature and never imports an old wiki does not advertise an empty
link, and only when the product wants the archive to be a section of the
site at all: ARCHIVE_NAV=false keeps it reachable from the pages that
reference it without offering the header a flat list of everything.
"""

from flask import url_for
from flask_babel import gettext as _
from werkzeug.routing import BuildError

from splent_framework.hooks.template_hooks import register_template_hook

from splent_io.splent_feature_archive.routes import archive_root


def archive_nav_link():
    # Through the resolver: the switch is in the admin panel, and reading
    # the environment alone would ignore whatever was set there.
    from splent_framework.settings.settings_schema import setting_value

    if not setting_value("archive", "nav"):
        return ""
    if archive_root() is None:
        return ""
    try:
        href = url_for("archive.root")
    except BuildError:
        # The rules are built from configuration during blueprint
        # registration. If that has not happened, drop the link rather than
        # taking the layout down with it.
        return ""
    # nofollow for the same reason the responses carry noindex: this is a
    # record, not current material.
    return f'<a class="nav-link" href="{href}" rel="nofollow">{_("Archive")}</a>'


register_template_hook("layout.nav", archive_nav_link)

"""A way into the archive from the wiki that replaced it.

Shown only when there is an archive to show, so a product that installs
this feature and never imports an old wiki does not advertise an empty
link.
"""

from flask import url_for
from flask_babel import gettext as _
from werkzeug.routing import BuildError

from splent_framework.hooks.template_hooks import register_template_hook

from splent_io.splent_feature_archive.routes import archive_root


def archive_nav_link():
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

"""Serving a frozen archive of a wiki that came before.

A course wiki that replaces an older one inherits years of student work.
That material is worth keeping reachable and worth not pretending is
current: it is read only, it was written for a course that has finished,
and it may well link to hosts that stopped answering long ago.

So it is served as files, exactly as they were built, from a directory
outside the application. Nothing here parses or rewrites them. Whatever
generated the archive already decided what it says, and a page that
renders differently in ten years than it does today would be a worse
record than one that does not render at all.
"""

import os

from flask import abort, current_app, send_from_directory

from splent_io.splent_feature_archive import archive_bp


def archive_root() -> str | None:
    """The directory the archive was built into, if it is there.

    A product may install this feature before the content exists, or
    deploy without ever importing an old wiki, and neither is an error.
    """
    configured = current_app.config.get("ARCHIVE_DIR") or ""
    if not configured:
        return None
    root = os.path.realpath(configured)
    return root if os.path.isdir(root) else None


def serve_archive(relative_path: str = "index.html"):
    """Send one file out of the archive."""
    root = archive_root()
    if root is None:
        abort(404)

    if not relative_path or relative_path.endswith("/"):
        relative_path = f"{relative_path}index.html"

    # send_from_directory resolves the path and refuses anything climbing
    # out of the root, which is the whole guard this needs: the archive is
    # a directory of files with no logic of its own.
    try:
        response = send_from_directory(root, relative_path)
    except (NotADirectoryError, ValueError):
        abort(404)

    # Old material written by students for a course that has ended.
    # Keeping it out of search results is the point: someone looking for
    # this year's lab script must not land on the one from 2016.
    response.headers["X-Robots-Tag"] = "noindex"
    # It never changes once built, so unlike anything the wiki itself
    # serves, it can be cached.
    response.headers["Cache-Control"] = "public, max-age=3600"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response


def register_archive_routes(state):
    """Build the rules from the configured path word.

    Done here rather than as decorators because the word is a product's
    decision: a wiki replacing an older one serves the archive wherever the
    old links already point. record_once runs during register_blueprint,
    after the feature's config has been injected.

    Deliberately NOT a catch-all at the root. A <path:> rule mounted at "/"
    would swallow every other feature's URLs.
    """
    path = (state.app.config.get("ARCHIVE_PATH") or "archivo").strip("/")

    state.app.add_url_rule(
        f"/{path}/",
        endpoint="archive.root",
        view_func=serve_archive,
        methods=["GET"],
    )
    state.app.add_url_rule(
        f"/{path}/<path:relative_path>",
        endpoint="archive.file",
        view_func=serve_archive,
        methods=["GET"],
    )


archive_bp.record_once(register_archive_routes)

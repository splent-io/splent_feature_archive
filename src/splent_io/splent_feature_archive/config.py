"""
archive feature configuration.

Injects environment variables into Flask app.config.

To regenerate from source code: splent feature:inject-config splent_feature_archive
"""

import os


def inject_config(app):
    # Where the built archive lives, outside the application. Empty means
    # no archive, and the routes then answer 404 rather than erroring: a
    # product may install this feature before importing an old wiki, or
    # never import one at all.
    archive_dir = os.getenv("ARCHIVE_DIR", "")
    # The word the archive is served under. A wiki replacing an older one
    # sets this to whatever that one used, because the links are already
    # written down in course material nobody is going to reissue.
    archive_path = os.getenv("ARCHIVE_PATH", "archivo")

    app.config.update(
        {
            "ARCHIVE_DIR": archive_dir,
            "ARCHIVE_PATH": archive_path.strip("/"),
        }
    )

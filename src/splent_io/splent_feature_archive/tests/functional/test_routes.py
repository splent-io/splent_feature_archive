"""
Functional tests for the frozen archive.

The archive is a directory of files served as they were built, so what is
worth testing is the boundary: that it cannot be used to read outside its
own directory, that it stays out of search engines, and that a product
without an archive answers 404 instead of erroring.

The scaffolded version of this file requested "/archive", which is not the
path served: the word is configuration, and it defaults to Spanish because
the wikis this replaces are in Spanish.
"""

import os

import pytest

from splent_io.splent_feature_archive.routes import archive_root


@pytest.fixture
def archive(test_app, tmp_path):
    """A tiny archive on disk, wired into the running app."""
    root = tmp_path / "archive"
    root.mkdir()
    (root / "index.html").write_text("<h1>Archived wiki</h1>", encoding="utf-8")
    (root / "acta_2016.html").write_text("<h1>Acta de 2016</h1>", encoding="utf-8")
    files = root / "files"
    files.mkdir()
    (files / "guion.pdf").write_bytes(b"%PDF-1.4 old script")
    # Something outside the archive, to prove it cannot be reached through
    # it.
    (tmp_path / "secret.txt").write_text("not part of the archive", encoding="utf-8")

    previous = test_app.config.get("ARCHIVE_DIR")
    test_app.config["ARCHIVE_DIR"] = str(root)
    yield {"path": test_app.config.get("ARCHIVE_PATH", "archivo")}
    test_app.config["ARCHIVE_DIR"] = previous


def test_the_index_is_served(test_client, archive):
    response = test_client.get(f"/{archive['path']}/")
    assert response.status_code == 200
    assert b"Archived wiki" in response.data


def test_a_page_is_served(test_client, archive):
    response = test_client.get(f"/{archive['path']}/acta_2016.html")
    assert response.status_code == 200
    assert b"Acta de 2016" in response.data


def test_a_binary_is_served(test_client, archive):
    response = test_client.get(f"/{archive['path']}/files/guion.pdf")
    assert response.status_code == 200
    assert response.data == b"%PDF-1.4 old script"


def test_the_archive_is_kept_out_of_search_results(test_client, archive):
    """Someone looking for this year's lab script must not land on the one
    from 2016."""
    response = test_client.get(f"/{archive['path']}/acta_2016.html")
    assert response.headers["X-Robots-Tag"] == "noindex"


def test_the_archive_may_be_cached(test_client, archive):
    """It never changes once built, unlike anything the wiki serves."""
    response = test_client.get(f"/{archive['path']}/acta_2016.html")
    assert "max-age=3600" in response.headers["Cache-Control"]


def test_it_cannot_be_used_to_read_outside_itself(test_client, archive):
    for attempt in ("../secret.txt", "..%2fsecret.txt", "files/../../secret.txt"):
        response = test_client.get(f"/{archive['path']}/{attempt}")
        assert response.status_code != 200, f"{attempt} escaped the archive"


def test_a_missing_file_is_a_404(test_client, archive):
    assert test_client.get(f"/{archive['path']}/no-such-page.html").status_code == 404


def test_a_product_without_an_archive_answers_404(test_client, test_app):
    """Installing the feature and never importing an old wiki is normal."""
    previous = test_app.config.get("ARCHIVE_DIR")
    test_app.config["ARCHIVE_DIR"] = ""
    try:
        path = test_app.config.get("ARCHIVE_PATH", "archivo")
        assert test_client.get(f"/{path}/").status_code == 404
    finally:
        test_app.config["ARCHIVE_DIR"] = previous


def test_a_configured_directory_that_is_not_there_is_not_an_error(test_app):
    previous = test_app.config.get("ARCHIVE_DIR")
    test_app.config["ARCHIVE_DIR"] = os.path.join(os.sep, "nope", "not", "here")
    try:
        with test_app.test_request_context():
            assert archive_root() is None
    finally:
        test_app.config["ARCHIVE_DIR"] = previous

"""Shared fixtures for the test suite."""

import os

import pytest

# lets the window tests run without showing anything on the screen
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="session")
def app():
    from quintlas.app import create_app

    return create_app(["quintlas"])


@pytest.fixture(scope="session")
def countries():
    from quintlas.data.repository import CountryRepository

    return CountryRepository.load()

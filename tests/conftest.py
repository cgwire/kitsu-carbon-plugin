"""
Pytest configuration and fixtures for carbon plugin tests.

Requirements:
    - zou must be installed with test dependencies: pip install zou[test]
    - Plugin must be installed: pip install -e .
"""
import os

import pytest

from flask import Blueprint

from zou.app import app, db
from zou.app.utils import dbhelpers
from zou.app.utils.api import configure_api_from_blueprint

from carbon import routes
from carbon.models import CarbonFactor


def pytest_configure(config):
    """
    Register the plugin blueprint and create the database schema once per
    session: zou's ApiDBTestCase no longer creates it.
    """
    if "test" not in os.environ.get("DB_DATABASE", ""):
        raise pytest.UsageError("Set DB_DATABASE to a test database.")
    if "carbon" not in app.blueprints:
        blueprint = Blueprint("carbon", "carbon")
        configure_api_from_blueprint(blueprint, routes)
        app.register_blueprint(blueprint, url_prefix="/plugins/carbon")
    with app.app_context():
        dbhelpers.drop_all()
        dbhelpers.create_all()
        db.engine.dispose()


@pytest.fixture
def carbon_factors():
    """
    Create carbon factors for testing.
    """
    factors = [
        CarbonFactor(
            country_code="FR",
            country_name="France",
            rendering_co2e=12.0,
            workbench_co2e=10.0,
        ),
        CarbonFactor(
            country_code="US",
            country_name="United States",
            rendering_co2e=95.0,
            workbench_co2e=58.0,
        ),
        CarbonFactor(
            country_code="DE",
            country_name="Germany",
            rendering_co2e=80.0,
            workbench_co2e=50.0,
        ),
    ]
    for factor in factors:
        db.session.add(factor)
    db.session.commit()
    return factors

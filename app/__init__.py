"""Mnemosylva Flask application factory."""

from flask import Flask

from app import config as default_config
from app.connectors import LocalStorageConnector, StorageConnector
from app.routes import web_bp
from app.scanning import ScanState, Scanner


def create_app(
    config_overrides: dict | None = None,
    connector: StorageConnector | None = None,
) -> Flask:
    """Create and configure the Mnemosylva Flask application."""
    app = Flask(__name__)
    app.config.from_object(default_config)

    if config_overrides:
        app.config.update(config_overrides)

    storage_connector = connector if connector is not None else LocalStorageConnector()
    scan_state = ScanState(
        demo_mode=app.config['DEFAULT_DEMO_MODE'],
        verbose=app.config['DEFAULT_VERBOSE'],
    )
    app.extensions['scanner'] = Scanner(
        db_path=app.config['DB_PATH'],
        connector=storage_connector,
        state=scan_state,
        max_demo_files=app.config['MAX_DEMO_FILES'],
    )

    app.register_blueprint(web_bp)
    return app

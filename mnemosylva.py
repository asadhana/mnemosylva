"""Entry point for running the Mnemosylva web application."""

import webbrowser

from app import create_app
from app.db import create_db

app = create_app()


if __name__ == '__main__':
    create_db(app.config['DB_PATH'])
    webbrowser.open('http://127.0.0.1:5000')
    app.run(debug=False)

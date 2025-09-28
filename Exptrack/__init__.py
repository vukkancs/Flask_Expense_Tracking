from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from Exptrack.config import Config


db = SQLAlchemy()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    from Exptrack.Dashboard.routes import dashboard
    from Exptrack.Expenses.routes import expenses
    from Exptrack.Dimensions.routes import dimensions
    from Exptrack.Top.routes import top
    from Exptrack.Charts.routes import charts
    from Exptrack.Import.routes import import_data

    app.register_blueprint(dashboard)
    app.register_blueprint(expenses)
    app.register_blueprint(dimensions)
    app.register_blueprint(top)
    app.register_blueprint(charts)
    app.register_blueprint(import_data)

    app.template_folder = 'Main/templates'

    return app

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():

    app = Flask(__name__)

    app.config['SECRET_KEY'] = 'crm-rfm-secret'

    app.config['SQLALCHEMY_DATABASE_URI'] = \
        'mysql+pymysql://root:@localhost/crm_rfm'

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    login_manager.init_app(app)

    # REGISTER MODEL
    from app.models.user import User
    from app.models.customer import Customer
    from app.models.transaction import Transaction
    from app.models.rfm import RFM

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from app.routes.main_routes import main
    from app.routes.auth_routes import auth
    from app.routes.upload_routes import upload

    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(upload)

    return app
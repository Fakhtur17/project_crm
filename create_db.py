from app import create_app
from app import db

from app.models.user import User
from app.models.customer import Customer
from app.models.transaction import Transaction
from app.models.rfm import RFM

app = create_app()

with app.app_context():

    db.create_all()

    print('DATABASE BERHASIL DIBUAT')
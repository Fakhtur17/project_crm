from app import db

class Customer(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    customer_id = db.Column(db.String(100))

    nama_customer = db.Column(db.String(255))

    alamat = db.Column(db.String(255))

    kontak = db.Column(db.String(255))

    segment = db.Column(db.String(100))
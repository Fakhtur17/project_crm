from app import db

class Transaction(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    transaction_id = db.Column(db.String(100))

    customer_id = db.Column(db.String(100))

    tanggal_transaksi = db.Column(db.Date)

    total_pembelian = db.Column(db.Float)

    total_modal = db.Column(db.Float)

    profit = db.Column(db.Float)

    kategori_produk = db.Column(db.String(100))
from flask import Blueprint
from flask import render_template
from flask import request

import pandas as pd

from app import db
from app.models.transaction import Transaction

upload = Blueprint('upload', __name__)

@upload.route('/upload')
def upload_page():

    return render_template('upload/upload.html')


@upload.route('/upload-data', methods=['POST'])
def upload_data():

    file = request.files['file']

    if file.filename.endswith('.csv'):
        df = pd.read_csv(file)

    else:
        df = pd.read_excel(file)

    for _, row in df.iterrows():

        transaksi = Transaction(
            transaction_id=row['transaction_id'],
            customer_id=row['customer_id'],
            tanggal_transaksi=row['tanggal_transaksi'],
            total_pembelian=row['total_pembelian'],
            profit=row['profit'],
            kategori_produk=row['kategori_produk']
        )

        db.session.add(transaksi)

    db.session.commit()

    return "<h2>Upload Berhasil dan Data Tersimpan ke Database</h2>"
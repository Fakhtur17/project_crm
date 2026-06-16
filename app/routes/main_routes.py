from flask import Blueprint
from flask import render_template
from flask import redirect
from flask import request

from flask_login import login_required

from app import db
from app.models.transaction import Transaction
from app.models.customer import Customer
from app.models.rfm import RFM
from datetime import datetime
from io import BytesIO
from flask import send_file

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.styles import Alignment
from openpyxl.styles import PatternFill
from openpyxl.utils import get_column_letter

main = Blueprint('main', __name__)


@main.route('/')
def home():
    return redirect('/login')


@main.route('/dashboard')
@login_required
def dashboard():

    total_customer = Customer.query.count()

    total_revenue = db.session.query(
        db.func.sum(Transaction.total_pembelian)
    ).scalar() or 0

    total_profit = db.session.query(
        db.func.sum(Transaction.profit)
    ).scalar() or 0

    total_transaction = Transaction.query.count()

    high_value = RFM.query.filter_by(
        segment="High Value"
    ).count()

    medium_value = RFM.query.filter_by(
        segment="Medium Value"
    ).count()

    low_value = RFM.query.filter_by(
        segment="Low Value"
    ).count()

    recent_transactions = db.session.query(
        Transaction.transaction_id,
        Customer.nama_customer,
        Transaction.total_pembelian,
        Transaction.tanggal_transaksi
    ).join(
        Customer,
        Transaction.customer_id == Customer.customer_id
    ).order_by(
        Transaction.tanggal_transaksi.desc()
    ).limit(10).all()

    return render_template(
        'dashboard/index.html',

        total_customer=total_customer,
        total_revenue=total_revenue,
        total_profit=total_profit,
        total_transaction=total_transaction,

        high_value=high_value,
        medium_value=medium_value,
        low_value=low_value,

        recent_transactions=recent_transactions
    )

@main.route('/transactions')
@login_required
def transactions():

    data = db.session.query(
        Transaction.transaction_id,
        Transaction.customer_id,
        Customer.nama_customer,
        Transaction.tanggal_transaksi,
        Transaction.total_modal,
        Transaction.total_pembelian,
        Transaction.profit,
        Transaction.kategori_produk
    ).join(
        Customer,
        Transaction.customer_id == Customer.customer_id
    ).order_by(
        Transaction.tanggal_transaksi.desc()
    ).all()

    return render_template(
        'customer/transactions.html',
        data=data
    )
@main.route('/transaction/add', methods=['GET', 'POST'])
@login_required
def add_transaction():

    if request.method == 'POST':

        total_modal = float(
            request.form['total_modal']
        )

        total_pembelian = float(
            request.form['total_pembelian']
        )

        transaction = Transaction(
            transaction_id=request.form['transaction_id'],
            customer_id=request.form['customer_id'],

            tanggal_transaksi=datetime.strptime(
                request.form['tanggal_transaksi'],
                '%Y-%m-%d'
            ).date(),

            total_modal=total_modal,
            total_pembelian=total_pembelian,

            profit=(
                total_pembelian -
                total_modal
            ),

            kategori_produk=request.form['kategori_produk']
        )

        db.session.add(transaction)
        db.session.commit()

        return redirect('/transactions')

    return render_template(
        'customer/add_transaction.html'
    )
@main.route('/transaction/edit/<transaction_id>',
            methods=['GET', 'POST'])
@login_required
def edit_transaction(transaction_id):

    transaction = Transaction.query.filter_by(
        transaction_id=transaction_id
    ).first_or_404()

    if request.method == 'POST':

        transaction.customer_id = request.form[
            'customer_id'
        ]

        transaction.tanggal_transaksi = datetime.strptime(
        request.form['tanggal_transaksi'],
        '%Y-%m-%d'
        ).date()

        transaction.total_modal = float(
            request.form['total_modal']
        )

        transaction.total_pembelian = float(
            request.form['total_pembelian']
        )

        transaction.profit = (
            transaction.total_pembelian -
            transaction.total_modal
        )

        transaction.kategori_produk = request.form[
            'kategori_produk'
        ]

        db.session.commit()

        return redirect('/transactions')

    return render_template(
        'customer/edit_transaction.html',
        transaction=transaction
    )
@main.route('/transaction/delete/<transaction_id>')
@login_required
def delete_transaction(transaction_id):

    transaction = Transaction.query.filter_by(
        transaction_id=transaction_id
    ).first()

    if transaction:
        db.session.delete(transaction)
        db.session.commit()

    return redirect('/transactions')

@main.route('/customers')
@login_required
def customers():

    data = db.session.query(
        Customer,
        db.func.count(Transaction.id).label('jumlah_transaksi'),
        db.func.sum(Transaction.total_pembelian).label('total_belanja'),
        db.func.sum(Transaction.profit).label('total_profit')
    ).outerjoin(
        Transaction,
        Customer.customer_id == Transaction.customer_id
    ).group_by(
        Customer.id
    ).all()

    return render_template(
        'customer/customers.html',
        data=data
    )

@main.route('/customer/add', methods=['GET', 'POST'])
@login_required
def add_customer():

    if request.method == 'POST':

        customer = Customer(
            customer_id=request.form['customer_id'],
            nama_customer=request.form['nama_customer'],
            alamat=request.form['alamat'],
            kontak=request.form['kontak']
        )

        db.session.add(customer)
        db.session.commit()

        return redirect('/customers')

    return render_template(
        'customer/add_customer.html'
    )

@main.route('/customer/edit/<customer_id>',
            methods=['GET', 'POST'])
@login_required
def edit_customer(customer_id):

    customer = Customer.query.filter_by(
        customer_id=customer_id
    ).first_or_404()

    if request.method == 'POST':

        customer.nama_customer = request.form[
            'nama_customer'
        ]

        customer.alamat = request.form[
            'alamat'
        ]

        customer.kontak = request.form[
            'kontak'
        ]

        db.session.commit()

        return redirect('/customers')

    return render_template(
        'customer/edit_customer.html',
        customer=customer
    )

@main.route('/customer/delete/<customer_id>')
@login_required
def delete_customer(customer_id):

    customer = Customer.query.filter_by(
        customer_id=customer_id
    ).first()

    if customer:

        Transaction.query.filter_by(
            customer_id=customer.customer_id
        ).delete()

        RFM.query.filter_by(
            customer_id=customer.customer_id
        ).delete()

        db.session.delete(customer)
        db.session.commit()

    return redirect('/customers')


@main.route('/calculate-rfm')
@login_required
def calculate_rfm():

    # Hapus data lama
    RFM.query.delete()
    db.session.commit()

    # Ambil tanggal transaksi terakhir di seluruh dataset
    last_date = db.session.query(
        db.func.max(Transaction.tanggal_transaksi)
    ).scalar()

    customers = Customer.query.all()

    for customer in customers:

        transactions = Transaction.query.filter_by(
            customer_id=customer.customer_id
        ).all()

        if not transactions:
            continue

        # =====================
        # RECENCY
        # =====================

        last_transaction = max(
            t.tanggal_transaksi
            for t in transactions
        )

        recency = (
            last_date - last_transaction
        ).days

        # =====================
        # FREQUENCY
        # =====================

        frequency = len(transactions)

        # =====================
        # MONETARY
        # =====================

        monetary = sum(
            t.total_pembelian
            for t in transactions
        )

        # =====================
        # R SCORE
        # =====================

        if recency <= 30:
            r_score = 5
        elif recency <= 60:
            r_score = 4
        elif recency <= 90:
            r_score = 3
        elif recency <= 180:
            r_score = 2
        else:
            r_score = 1

        # =====================
        # F SCORE
        # =====================

        if frequency >= 10:
            f_score = 5
        elif frequency >= 8:
            f_score = 4
        elif frequency >= 5:
            f_score = 3
        elif frequency >= 3:
            f_score = 2
        else:
            f_score = 1

        # =====================
        # M SCORE
        # =====================

        if monetary >= 20000000:
            m_score = 5
        elif monetary >= 10000000:
            m_score = 4
        elif monetary >= 5000000:
            m_score = 3
        elif monetary >= 2000000:
            m_score = 2
        else:
            m_score = 1

        # =====================
        # TOTAL SCORE
        # =====================

        total_score = (
            r_score +
            f_score +
            m_score
        )

        # =====================
        # SEGMENTASI
        # =====================

        if total_score >= 12:
            segment = "High Value"

        elif total_score >= 8:
            segment = "Medium Value"

        else:
            segment = "Low Value"

        # Update segment customer
        customer.segment = segment

        # Simpan ke tabel RFM
        rfm = RFM(
            customer_id=customer.customer_id,
            nama_customer=customer.nama_customer,

            recency=recency,
            frequency=frequency,
            monetary=monetary,

            r_score=r_score,
            f_score=f_score,
            m_score=m_score,

            total_score=total_score,

            segment=segment
        )

        db.session.add(rfm)

    db.session.commit()

    return redirect('/rfm')


@main.route('/rfm')
@login_required
def rfm():

    data = RFM.query.order_by(
        RFM.monetary.desc()
    ).all()

    high = RFM.query.filter_by(
        segment="High Value"
    ).count()

    medium = RFM.query.filter_by(
        segment="Medium Value"
    ).count()

    low = RFM.query.filter_by(
        segment="Low Value"
    ).count()

    top_customers = data[:5]

    return render_template(
        'rfm/index.html',
        data=data,
        high=high,
        medium=medium,
        low=low,
        top_customers=top_customers
    )
# =====================================================
# EXPORT SEMUA DATA KE SATU FILE EXCEL
# =====================================================

def style_excel_sheet(ws):
    header_fill = PatternFill(
        start_color='1F4E78',
        end_color='1F4E78',
        fill_type='solid'
    )

    header_font = Font(
        color='FFFFFF',
        bold=True
    )

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(
            horizontal='center',
            vertical='center'
        )

    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(
                vertical='center'
            )

    for column_cells in ws.columns:
        max_length = 0
        column_letter = get_column_letter(
            column_cells[0].column
        )

        for cell in column_cells:
            if cell.value is not None:
                max_length = max(
                    max_length,
                    len(str(cell.value))
                )

        ws.column_dimensions[column_letter].width = max_length + 4


@main.route('/export/all')
@login_required
def export_all():

    wb = Workbook()

    # =================================================
    # SHEET 1: RINGKASAN DASHBOARD
    # =================================================

    ws_dashboard = wb.active
    ws_dashboard.title = 'Ringkasan Dashboard'

    total_customer = Customer.query.count()

    total_revenue = db.session.query(
        db.func.sum(Transaction.total_pembelian)
    ).scalar() or 0

    total_profit = db.session.query(
        db.func.sum(Transaction.profit)
    ).scalar() or 0

    total_transaction = Transaction.query.count()

    high_value = RFM.query.filter_by(
        segment='High Value'
    ).count()

    medium_value = RFM.query.filter_by(
        segment='Medium Value'
    ).count()

    low_value = RFM.query.filter_by(
        segment='Low Value'
    ).count()

    ws_dashboard.append([
        'Keterangan',
        'Nilai'
    ])

    ws_dashboard.append([
        'Total Customer',
        total_customer
    ])

    ws_dashboard.append([
        'Total Transaksi',
        total_transaction
    ])

    ws_dashboard.append([
        'Total Revenue',
        total_revenue
    ])

    ws_dashboard.append([
        'Total Profit',
        total_profit
    ])

    ws_dashboard.append([
        'High Value Customer',
        high_value
    ])

    ws_dashboard.append([
        'Medium Value Customer',
        medium_value
    ])

    ws_dashboard.append([
        'Low Value Customer',
        low_value
    ])

    style_excel_sheet(ws_dashboard)

    # =================================================
    # SHEET 2: DATA TRANSAKSI
    # =================================================

    ws_transaksi = wb.create_sheet(
        title='Data Transaksi'
    )

    ws_transaksi.append([
        'No',
        'ID Transaksi',
        'Customer ID',
        'Nama Customer',
        'Tanggal Transaksi',
        'Total Modal',
        'Total Pembelian',
        'Profit',
        'Kategori Produk'
    ])

    transaksi_data = db.session.query(
        Transaction,
        Customer
    ).join(
        Customer,
        Transaction.customer_id == Customer.customer_id
    ).order_by(
        Transaction.tanggal_transaksi.desc()
    ).all()

    for index, (transaction, customer) in enumerate(
        transaksi_data,
        start=1
    ):

        if transaction.tanggal_transaksi:
            tanggal = transaction.tanggal_transaksi.strftime(
                '%Y-%m-%d'
            )
        else:
            tanggal = ''

        ws_transaksi.append([
            index,
            transaction.transaction_id,
            transaction.customer_id,
            customer.nama_customer,
            tanggal,
            getattr(transaction, 'total_modal', 0) or 0,
            transaction.total_pembelian or 0,
            transaction.profit or 0,
            transaction.kategori_produk
        ])

    style_excel_sheet(ws_transaksi)

    # =================================================
    # SHEET 3: DATA CUSTOMER
    # =================================================

    ws_customer = wb.create_sheet(
        title='Data Customer'
    )

    ws_customer.append([
        'No',
        'Customer ID',
        'Nama Customer',
        'Alamat',
        'Kontak',
        'Segment',
        'Jumlah Transaksi',
        'Total Belanja',
        'Total Profit'
    ])

    customer_data = db.session.query(
        Customer,
        db.func.count(Transaction.id).label('jumlah_transaksi'),
        db.func.sum(Transaction.total_pembelian).label('total_belanja'),
        db.func.sum(Transaction.profit).label('total_profit')
    ).outerjoin(
        Transaction,
        Customer.customer_id == Transaction.customer_id
    ).group_by(
        Customer.id
    ).all()

    for index, (
        customer,
        jumlah_transaksi,
        total_belanja,
        total_profit
    ) in enumerate(customer_data, start=1):

        ws_customer.append([
            index,
            customer.customer_id,
            customer.nama_customer,
            customer.alamat,
            customer.kontak,
            customer.segment or '-',
            jumlah_transaksi or 0,
            total_belanja or 0,
            total_profit or 0
        ])

    style_excel_sheet(ws_customer)

    # =================================================
    # SHEET 4: HASIL RFM
    # =================================================

    ws_rfm = wb.create_sheet(
        title='Hasil RFM'
    )

    ws_rfm.append([
        'No',
        'Customer ID',
        'Nama Customer',
        'Recency',
        'Frequency',
        'Monetary',
        'R Score',
        'F Score',
        'M Score',
        'Total Score',
        'Segment'
    ])

    rfm_data = RFM.query.order_by(
        RFM.monetary.desc()
    ).all()

    for index, rfm in enumerate(
        rfm_data,
        start=1
    ):

        ws_rfm.append([
            index,
            rfm.customer_id,
            rfm.nama_customer,
            rfm.recency,
            rfm.frequency,
            rfm.monetary,
            rfm.r_score,
            rfm.f_score,
            rfm.m_score,
            rfm.total_score,
            rfm.segment
        ])

    style_excel_sheet(ws_rfm)

    # =================================================
    # DOWNLOAD FILE EXCEL
    # =================================================

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name='export_semua_data_crm_rfm.xlsx',
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
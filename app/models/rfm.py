from app import db

class RFM(db.Model):

    __tablename__ = 'rfm'

    id = db.Column(db.Integer, primary_key=True)

    customer_id = db.Column(db.String(100))

    nama_customer = db.Column(db.String(255))

    recency = db.Column(db.Integer)

    frequency = db.Column(db.Integer)

    monetary = db.Column(db.Float)

    r_score = db.Column(db.Integer)

    f_score = db.Column(db.Integer)

    m_score = db.Column(db.Integer)

    total_score = db.Column(db.Integer)

    segment = db.Column(db.String(100))
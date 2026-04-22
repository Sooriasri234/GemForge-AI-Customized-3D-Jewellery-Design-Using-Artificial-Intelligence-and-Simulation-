from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# USERS TABLE
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    role = db.Column(db.String(50))


# CLIENT REQUEST
class ClientRequest(db.Model):
    __tablename__ = 'client_request'

    id = db.Column(db.Integer, primary_key=True)

    jewelry_type = db.Column(db.String(100), nullable=False)
    material = db.Column(db.String(100), nullable=False)
    stone = db.Column(db.String(100))
    budget = db.Column(db.Float, nullable=False)

    description = db.Column(db.String(300))

    # 🔥 FIXED STATUS FIELD
    status = db.Column(
        db.String(50),
        nullable=False,
        default="Pending"
    )

    # 🔥 OPTIONAL (GOOD FOR REAL PROJECT)
    created_at = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

# DESIGN TABLE
class Design(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer)
    image_url = db.Column(db.String(200))
    status = db.Column(db.String(50), default="Selected") 

# COST ESTIMATION TABLE
class CostEstimation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    design_id = db.Column(db.Integer)
    gold_weight = db.Column(db.Float)
    gold_price = db.Column(db.Float)
    stone_cost = db.Column(db.Float)
    making_charges = db.Column(db.Float)
    total_cost = db.Column(db.Float)


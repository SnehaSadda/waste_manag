from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class WasteReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    location = db.Column(db.String(100), nullable=False)
    waste_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default="Pending")
    priority = db.Column(db.String(20), default="Medium")

    def __repr__(self):
        return f'<Report {self.id}: {self.location}>'

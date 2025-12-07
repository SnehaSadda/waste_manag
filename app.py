from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
app.secret_key = 'secret_key_123'

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'waste_reports.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Login Manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


# -------------------------
# Database Models
# -------------------------
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)


class WasteReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    location = db.Column(db.String(100), nullable=False)
    waste_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default="Pending")
    priority = db.Column(db.String(20), default="Medium")
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))


with app.app_context():
    db.create_all()
    print("Database ready!")


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# -------------------------
# ROUTES
# -------------------------
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/report')
@login_required
def report_page():
    return render_template('report.html')


@app.route('/dashboard')
@login_required
def dashboard_page():
    reports = WasteReport.query.all()
    return render_template('dashboard.html', reports=reports)


@app.route('/resolve/<int:report_id>', methods=['POST'])
@login_required
def resolve_report(report_id):
    report = WasteReport.query.get_or_404(report_id)
    report.status = "Resolved"
    db.session.commit()
    flash(f"Report {report.id} marked as resolved!", "info")
    return redirect(url_for('dashboard_page'))


# -------------------------
# Register
# -------------------------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        if User.query.filter_by(email=email).first():
            flash("Email already exists!", "danger")
            return redirect(url_for('register'))

        hashed_pw = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, email=email, password=hashed_pw)
        db.session.add(new_user)
        db.session.commit()

        flash("Account created! Please login.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')

    
@app.route('/delete_resolved')
@login_required
def delete_resolved():
    resolved_reports = WasteReport.query.filter_by(status="Resolved").all()

    if not resolved_reports:
        flash("No resolved reports found to delete.", "warning")
        return redirect(url_for('dashboard_page'))

    for report in resolved_reports:
        db.session.delete(report)

    db.session.commit()
    flash("All resolved reports have been deleted successfully!", "danger")
    return redirect(url_for('dashboard_page'))


# -------------------------
# Login
# -------------------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            flash("Login successful!", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid email or password!", "danger")

    return render_template('login.html')


# -------------------------
# Logout
# -------------------------
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.", "info")
    return redirect(url_for('login'))


# -------------------------
# Submit Report
# -------------------------
@app.route('/submit', methods=['POST'])
@login_required
def submit_report():
    location = request.form.get('location')
    waste_type = request.form.get('wasteType')
    description = request.form.get('description')

    desc = description.lower()
    if any(word in desc for word in ["overflow", "bad smell", "urgent"]):
        priority = "High"
    elif any(word in desc for word in ["full", "moderate"]):
        priority = "Medium"
    else:
        priority = "Low"

    new_report = WasteReport(
        location=location,
        waste_type=waste_type,
        description=description,
        priority=priority,
        user_id=current_user.id
    )

    db.session.add(new_report)
    db.session.commit()

    flash("Report submitted successfully!", "success")
    return redirect(url_for('dashboard_page'))


# -------------------------
# HOW TO COMPLAIN PAGE
# -------------------------
@app.route('/complaint')
def how_to_complain():
    return render_template('complaint.html')


# -------------------------
# CHECK STATUS PAGE
# -------------------------
@app.route('/status')
def check_status():
    return render_template('status.html')


# Run App
if __name__ == '__main__':
    app.run(debug=True)

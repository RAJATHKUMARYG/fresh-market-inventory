from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

# -------------------- APP CONFIG -------------------- #
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///market.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# -------------------- LOGIN MANAGER -------------------- #
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# ------------------ DATABASE MODELS ------------------ #
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    image = db.Column(db.String(150), nullable=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ------------------ ROUTES ------------------ #
@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    categories = ['Grocery', 'Fruits', 'Vegetables', 'Home Appliances', 'Snacks', 'Electronics']
    return render_template('dashboard.html', categories=categories)

@app.route('/category/<string:category>')
@login_required
def category(category):
    products = Product.query.filter_by(category=category).all()
    return render_template('category.html', products=products, category=category)

@app.route('/add_product', methods=['GET', 'POST'])
@login_required
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        category = request.form['category']
        price = float(request.form['price'])
        quantity = int(request.form['quantity'])
        image = request.form['image']
        product = Product(name=name, category=category, price=price, quantity=quantity, image=image)
        db.session.add(product)
        db.session.commit()
        flash('Product added successfully!', 'success')
        return redirect(url_for('category', category=category))
    categories = ['Grocery', 'Fruits', 'Vegetables', 'Home Appliances', 'Snacks', 'Electronics']
    return render_template('add_product.html', categories=categories)

@app.route('/edit_product/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form['name']
        product.category = request.form['category']
        product.price = float(request.form['price'])
        product.quantity = int(request.form['quantity'])
        product.image = request.form['image']
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('category', category=product.category))
    categories = ['Grocery', 'Fruits', 'Vegetables', 'Home Appliances', 'Snacks', 'Electronics']
    return render_template('edit_product.html', product=product, categories=categories)

@app.route('/delete_product/<int:id>')
@login_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    category = product.category
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('category', category=category))

# ------------------ CREATE DATABASE & DEFAULT ADMIN ------------------ #
def create_default_admin():
    with app.app_context():  # Fix: ensures application context is active
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            hashed_password = generate_password_hash('admin123', method='sha256')
            new_user = User(username='admin', password=hashed_password)
            db.session.add(new_user)
            db.session.commit()

# ------------------ RUN APP ------------------ #
if __name__ == '__main__':
    create_default_admin()   # Initialize DB and default admin
    app.run(debug=True)

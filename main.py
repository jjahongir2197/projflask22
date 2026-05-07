from flask import Flask, render_template, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

app.config['SECRET_KEY'] = 'ecommerce_secret'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'

db = SQLAlchemy(app)

# ================= MODELS =================

class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(200),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(300),
        nullable=False
    )

    orders = db.relationship(
        'Order',
        backref='user',
        lazy=True
    )

class Product(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(200),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    price = db.Column(
        db.Integer,
        nullable=False
    )

    stock = db.Column(
        db.Integer,
        default=0
    )

class Order(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    quantity = db.Column(
        db.Integer,
        nullable=False
    )

    total_price = db.Column(
        db.Integer,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id'),
        nullable=False
    )

    product_id = db.Column(
        db.Integer,
        db.ForeignKey('product.id'),
        nullable=False
    )

# ================= ROUTES =================

@app.route('/')
def home():

    products = Product.query.all()

    return render_template(
        'home.html',
        products=products
    )

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        user = User(
            username=username,
            email=email,
            password=password
        )

        db.session.add(user)
        db.session.commit()

        flash("Account Created")

        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            session['user_id'] = user.id

            return redirect('/')

        flash("Invalid Credentials")

    return render_template('login.html')

@app.route('/buy/<int:id>', methods=['GET', 'POST'])
def buy_product(id):

    product = Product.query.get_or_404(id)

    if request.method == 'POST':

        quantity = int(request.form['quantity'])

        if quantity <= product.stock:

            total_price = quantity * product.price

            order = Order(
                quantity=quantity,
                total_price=total_price,
                user_id=session['user_id'],
                product_id=product.id
            )

            product.stock -= quantity

            db.session.add(order)
            db.session.commit()

            flash("Order Successful")

            return redirect('/')

        flash("Not enough stock")

    return render_template(
        'buy.html',
        product=product
    )

# ================= MAIN =================

if __name__ == '__main__':

    with app.app_context():
        db.create_all()

    app.run(debug=True)

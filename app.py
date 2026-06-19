from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "secret"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///products.db'
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    password = db.Column(db.String(100))
    role = db.Column(db.String(20))

# Step 6 - Product Table
class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    price = db.Column(db.Float)

# Step 7 - Order Table
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    product_name = db.Column(db.String(100))
    
with app.app_context():
    db.create_all()

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        user = User(
            username=request.form['username'],
            password=request.form['password'],
            role='admin'
        )

        db.session.add(user)
        db.session.commit()

        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        user = User.query.filter_by(
            username=request.form['username'],
            password=request.form['password']
        ).first()

        if user:
            session['user'] = user.username
            session['role'] = user.role

            return redirect('/')

        return "Invalid username or password"

    return render_template('login.html')


@app.route('/add_product', methods=['GET', 'POST'])
def add_product():

    if session.get('role') != 'admin':
        return "Access Denied"

    if request.method == 'POST':

        product = Product(
            name=request.form['name'],
            price=request.form['price']
        )

        db.session.add(product)
        db.session.commit()

        return redirect('/')

    return render_template('add_product.html')


@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):

    product = Product.query.get(id)

    cart = session.get('cart', [])

    cart.append(product.name)

    session['cart'] = cart

    return redirect('/')

@app.route('/cart')
def cart():

    cart_items = session.get('cart', [])

    return render_template('cart.html', cart=cart_items)

@app.route('/checkout')
def checkout():

    cart = session.get('cart', [])

    for item in cart:

        order = Order(
            username=session['user'],
            product_name=item
        )

        db.session.add(order)

    db.session.commit()

    session['cart'] = []

    return redirect('/orders')


@app.route('/orders')
def orders():

    data = Order.query.all()

    return render_template('orders.html', orders=data)

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')

@app.route('/delete_product/<int:id>')
def delete_product(id):

    product = Product.query.get(id)

    db.session.delete(product)
    db.session.commit()

    return redirect('/')

@app.route('/')
def home():

    search = request.args.get('search')

    if search:
        products = Product.query.filter(
            Product.name.contains(search)
        ).all()
    else:
        products = Product.query.all()

    return render_template(
        'home.html',
        products=products
    )

if __name__ == '__main__':
    app.run(debug=True)

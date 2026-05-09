from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# ─────────────────────────────
# DATABASE CONFIG
# ─────────────────────────────

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///food.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

app.secret_key = 'grabex-secret-key'

# ─────────────────────────────
# DATABASE MODELS
# ─────────────────────────────

class User(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(100), unique=True, nullable=False)

    phone = db.Column(db.String(20))

    org_name = db.Column(db.String(100))

    area = db.Column(db.String(100))

    role = db.Column(db.String(20), nullable=False)

    reward_points = db.Column(db.Integer, default=0)


class FoodListing(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    food_name = db.Column(db.String(100), nullable=False)

    quantity = db.Column(db.String(50))

    donor = db.Column(db.String(100))

    prep_hours = db.Column(db.Integer)

    freshness = db.Column(db.String(20))

    pickup_by = db.Column(db.String(20))

    status = db.Column(db.String(20), default='available')

    requested_by = db.Column(db.String(100))

    partner = db.Column(db.String(100))

    timestamp = db.Column(db.String(20))


# ─────────────────────────────
# HOME
# ─────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


# ─────────────────────────────
# SIGNUP
# ─────────────────────────────

@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        existing_user = User.query.filter_by(
            email=request.form['email']
        ).first()

        if existing_user:

            return render_template(
                'signup.html',
                error='Email already exists'
            )

        new_user = User(

            name=request.form['name'],

            email=request.form['email'],

            phone=request.form.get('phone', ''),

            org_name=request.form.get('org_name', ''),

            area=request.form.get('area', ''),

            role=request.form['role']
        )

        db.session.add(new_user)
        db.session.commit()

        session['user'] = {

            'name': new_user.name,

            'email': new_user.email,

            'role': new_user.role,

            'phone': new_user.phone,

            'area': new_user.area
        }

        session['credits'] = 0

        # FIXED REDIRECTS

        if new_user.role == 'donor':
            return redirect('/donor')

        elif new_user.role == 'recipient':
            return redirect('/recipient')

        elif new_user.role == 'partner':
            return redirect('/partner')

    return render_template('signup.html')


# ─────────────────────────────
# LOGIN
# ─────────────────────────────

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']

        user = User.query.filter_by(
            email=email
        ).first()

        if user:

            session['user'] = {

                'name': user.name,

                'email': user.email,

                'role': user.role,

                'phone': user.phone,

                'area': user.area
            }

            session['credits'] = user.reward_points

            # FIXED REDIRECTS

            if user.role == 'donor':
                return redirect('/donor')

            elif user.role == 'recipient':
                return redirect('/recipient')

            elif user.role == 'partner':
                return redirect('/partner')

        return render_template(
            'login.html',
            error='Email not found'
        )

    return render_template('login.html')


# ─────────────────────────────
# LOGOUT
# ─────────────────────────────

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/')


# ─────────────────────────────
# DONOR DASHBOARD
# ─────────────────────────────

@app.route('/donor')
def donor_dashboard():

    if 'user' not in session:
        return redirect('/login')

    current_time = datetime.now().strftime('%H:%M')

    all_available = FoodListing.query.filter_by(
        status='available'
    ).all()

    for item in all_available:

        try:

            pickup_time = datetime.strptime(
                item.pickup_by,
                '%H:%M'
            ).strftime('%H:%M')

            if pickup_time < current_time:

                item.status = 'expired'

        except:
            pass

    db.session.commit()

    my_listings = FoodListing.query.filter(
        FoodListing.donor == session['user']['name'],
        FoodListing.status != 'expired'
    ).all()

    return render_template(
        'donor.html',
        listings=my_listings
    )


# ─────────────────────────────
# ADD FOOD
# ─────────────────────────────

@app.route('/donor/add', methods=['POST'])
def add_listing():

    if 'user' not in session:
        return redirect('/login')

    prep_hours = int(request.form['prep_hours'])

    if prep_hours <= 3:
        freshness = 'green'

    elif prep_hours <= 6:
        freshness = 'yellow'

    else:
        freshness = 'red'

    listing = FoodListing(

        food_name=request.form['food_name'],

        quantity=request.form['quantity'],

        donor=session['user']['name'],

        prep_hours=prep_hours,

        freshness=freshness,

        pickup_by=request.form['pickup_by'],

        status='available',

        timestamp=datetime.now().strftime('%I:%M %p')
    )

    db.session.add(listing)
    db.session.commit()

    return redirect('/donor')


# ─────────────────────────────
# DONOR IMPACT
# ─────────────────────────────

@app.route('/donor/impact')
def donor_impact():

    if 'user' not in session:
        return redirect('/login')

    donor_name = session['user']['name']

    total_listings = FoodListing.query.filter_by(
        donor=donor_name
    ).count()

    delivered = FoodListing.query.filter_by(
        donor=donor_name,
        status='delivered'
    ).count()

    available = FoodListing.query.filter_by(
        donor=donor_name,
        status='available'
    ).count()

    return render_template(
        'donor_impact.html',
        total_listings=total_listings,
        delivered=delivered,
        available=available
    )


# ─────────────────────────────
# DONOR SETTINGS
# ─────────────────────────────

@app.route('/donor/settings')
def donor_settings():

    if 'user' not in session:
        return redirect('/login')

    user = User.query.filter_by(
        email=session['user']['email']
    ).first()

    return render_template(
        'donor_settings.html',
        user=user
    )


@app.route('/donor/settings/save', methods=['POST'])
def save_donor_settings():

    user = User.query.filter_by(
        email=session['user']['email']
    ).first()

    if user:

        user.name = request.form.get('name')

        user.phone = request.form.get('phone')

        user.org_name = request.form.get('org_name')

        user.area = request.form.get('area')

        db.session.commit()

        session['user']['name'] = user.name

    return redirect('/donor/settings')


# ─────────────────────────────
# RECIPIENT DASHBOARD
# ─────────────────────────────

@app.route('/recipient')
def recipient_dashboard():

    if 'user' not in session:
        return redirect('/login')

    available = FoodListing.query.filter_by(
        status='available'
    ).all()

    return render_template(
        'recipient.html',
        listings=available
    )


# ─────────────────────────────
# REQUEST FOOD
# ─────────────────────────────

@app.route('/recipient/request/<int:listing_id>')
def request_listing(listing_id):

    if 'user' not in session:
        return redirect('/login')

    listing = FoodListing.query.get(listing_id)

    if listing and listing.status == 'available':

        listing.status = 'requested'

        listing.requested_by = session['user']['name']

        db.session.commit()

    return redirect('/recipient')


# ─────────────────────────────
# RECIPIENT REQUESTS
# ─────────────────────────────

@app.route('/recipient/requests')
def recipient_requests():

    if 'user' not in session:
        return redirect('/login')

    requested_items = FoodListing.query.filter_by(
        requested_by=session['user']['name']
    ).all()

    return render_template(
        'recipient_requests.html',
        listings=requested_items
    )


# ─────────────────────────────
# RECIPIENT SETTINGS
# ─────────────────────────────

@app.route('/recipient/settings')
def recipient_settings():

    if 'user' not in session:
        return redirect('/login')

    user = User.query.filter_by(
        email=session['user']['email']
    ).first()

    return render_template(
        'recipient_settings.html',
        user=user
    )


@app.route('/recipient/settings/save', methods=['POST'])
def save_recipient_settings():

    user = User.query.filter_by(
        email=session['user']['email']
    ).first()

    if user:

        user.name = request.form.get('name')

        user.phone = request.form.get('phone')

        user.area = request.form.get('area')

        db.session.commit()

        session['user']['name'] = user.name

    return redirect('/recipient/settings')


# ─────────────────────────────
# PARTNER DASHBOARD
# ─────────────────────────────

@app.route('/partner')
def partner_dashboard():

    if 'user' not in session:
        return redirect('/login')

    listings = FoodListing.query.filter(
        FoodListing.status.in_((
            'requested',
            'accepted'
        ))
    ).all()

    return render_template(
        'partner.html',
        listings=listings
    )


# ─────────────────────────────
# ACCEPT DELIVERY
# ─────────────────────────────

@app.route('/partner/accept/<int:listing_id>')
def accept_delivery(listing_id):

    listing = FoodListing.query.get(listing_id)

    if listing:

        listing.status = 'accepted'

        listing.partner = session['user']['name']

        db.session.commit()

    return redirect('/partner')


# ─────────────────────────────
# COMPLETE DELIVERY
# ─────────────────────────────

@app.route('/partner/deliver/<int:listing_id>')
def complete_delivery(listing_id):

    listing = FoodListing.query.get(listing_id)

    if listing:

        listing.status = 'delivered'

        user = User.query.filter_by(
            email=session['user']['email']
        ).first()

        if user:

            user.reward_points += 25

            db.session.commit()

            session['credits'] = user.reward_points

    return redirect('/partner')


# ─────────────────────────────
# DELIVERY HISTORY
# ─────────────────────────────

@app.route('/partner/deliveries')
def partner_deliveries():

    deliveries = FoodListing.query.filter_by(
        status='delivered',
        partner=session['user']['name']
    ).all()

    return render_template(
        'partner_deliveries.html',
        deliveries=deliveries
    )


# ─────────────────────────────
# REWARDS
# ─────────────────────────────

@app.route('/partner/rewards')
def partner_rewards():

    return render_template(
        'partner_rewards.html'
    )


# ─────────────────────────────
# CREATE DATABASE
# ─────────────────────────────

with app.app_context():
    db.create_all()


# ─────────────────────────────
# RUN APP
# ─────────────────────────────

if __name__ == '__main__':
    app.run(debug=True)
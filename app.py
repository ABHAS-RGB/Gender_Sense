import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email
from flask_talisman import Talisman
from pymongo import MongoClient
from bson.objectid import ObjectId
from dotenv import load_dotenv
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'default-secret-key-for-dev')

# Initialize Talisman for security headers
csp = {
    'default-src': [
        '\'self\'',
    ],
    'style-src': [
        '\'self\'',
        '\'unsafe-inline\'', 
        'fonts.googleapis.com'
    ],
    'font-src': [
        '\'self\'',
        'fonts.gstatic.com'
    ],
    'script-src': [
        '\'self\'',
        '\'unsafe-inline\'',
        '\'unsafe-eval\'',
        'https://cdn.jotfor.ms',
        'https://*.jotform.com',
        'https://cdnjs.cloudflare.com'
    ],
    'connect-src': [
        '\'self\'',
        'https://agent.jotform.com',
        'https://*.jotform.com',
        'https://*.jotfor.ms'
    ],
    'frame-src': [
        '\'self\'',
        'https://agent.jotform.com',
        'https://*.jotform.com'
    ],
    'img-src': [
        '\'self\'',
        'data:',
        'https://cdn.jotfor.ms',
        'https://*.jotform.com'
    ]
}
Talisman(app, content_security_policy=csp, force_https=False)

# Initialize Login Manager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# MongoDB Configuration
mongo_uri = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
client = MongoClient(mongo_uri, serverSelectionTimeoutMS=2000)
db = client['gendersense']
messages_collection = db['messages']
pledges_collection = db['pledges']
users_collection = db['users']

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.name = user_data['name']
        self.email = user_data['email']
        self.password_hash = user_data['password']

@login_manager.user_loader
def load_user(user_id):
    try:
        user_data = users_collection.find_one({'_id': ObjectId(user_id)})
        if user_data:
            return User(user_data)
    except Exception:
        return None
    return None

class ContactForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired()])
    message = TextAreaField('Message', validators=[DataRequired()])
    submit = SubmitField('Send Message')

@app.route('/', methods=['GET', 'POST'])
def home():
    form = ContactForm()
    if form.validate_on_submit():
        message_data = {
            'name': form.name.data,
            'email': form.email.data,
            'subject': form.subject.data,
            'message': form.message.data
        }
        messages_collection.insert_one(message_data)
        flash('Message sent successfully!', 'success')
        return redirect(url_for('home'))

    pledges = []
    try:
        pledges_cursor = pledges_collection.find()
        pledges = [p['name'] for p in pledges_cursor if 'name' in p]
    except Exception as e:
        print(f"Database error: {e}")
    return render_template('index.html', pledges=pledges, form=form)

@app.route('/pledge', methods=['POST'])
def pledge():
    name = request.form.get('name')
    if name:
        pledges_collection.insert_one({'name': name})
        flash('Thank you for taking the pledge!', 'success')
    return redirect(url_for('home'))

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    form = ContactForm()
    if form.validate_on_submit():
        message_data = {
            'name': form.name.data,
            'email': form.email.data,
            'subject': form.subject.data,
            'message': form.message.data
        }
        messages_collection.insert_one(message_data)
        
        flash('Message sent successfully!', 'success')
        return redirect(url_for('contact'))
        
    return render_template('contact.html', form=form)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            flash('Passwords do not match.', 'error')
            return redirect(url_for('signup'))
            
        existing_user = users_collection.find_one({'email': email})
        if existing_user:
            flash('Email address already exists.', 'error')
            return redirect(url_for('signup'))
            
        hashed_password = generate_password_hash(password)
        new_user = {
            'name': name,
            'email': email,
            'password': hashed_password
        }
        
        result = users_collection.insert_one(new_user)
        user_data = users_collection.find_one({'_id': result.inserted_id})
        user = User(user_data)
        login_user(user)
        
        flash('Account created successfully!', 'success')
        return redirect(url_for('home'))
        
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_data = users_collection.find_one({'email': email})
        
        if user_data and check_password_hash(user_data['password'], password):
            user = User(user_data)
            login_user(user)
            flash('Logged in successfully.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('home'))
        else:
            flash('Invalid email or password.', 'error')
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/resources')
def resources():
    return render_template('resource.html')

@app.route('/glossary')
def glossary():
    return render_template('glossary.html')

@app.route('/quiz')
def quiz():
    return render_template('quiz.html')

@app.route('/scenarios')
def scenarios():
    return render_template('scenarios.html')

@app.route('/certificate')
def certificate():
    return render_template('certificate.html')

if __name__ == '__main__':
    app.run(debug=True)
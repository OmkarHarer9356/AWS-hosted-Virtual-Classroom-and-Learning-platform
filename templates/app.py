from flask import Flask, render_template, request, redirect, url_for, flash, session
import boto3 as boto3
import pymysql
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import timedelta

app = Flask(__name__)
app.secret_key = "__YOUR_SECRET_KEY__" # 15-6-2025  updated 
app.permanent_session_lifetime = timedelta(minutes=15)  # Session timeout

# AWS S3 Config
S3_BUCKET = 'aws-project-virtualclassroom'
S3_REGION = 'eu-north-1'
s3 = boto3.client('s3', region_name=S3_REGION)

# Database Config
DB_HOST = '__YOUR_HOST_NAME__' 
DB_USER = 'admin'
DB_PASSWORD = 'Ram393'
DB_NAME = 'my-db'

def get_db_connection():
    return pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD, database=DB_NAME, cursorclass=pymysql.cursors.DictCursor)


@app.route('/')
def home():
    return render_template('home.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['email']
        password = request.form['password']
        confirm_password = request.form.get('confirm_password', '')

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return render_template('register.html')

        hashed_password = generate_password_hash(password)

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, hashed_password))
            conn.commit()
            flash('Registration successful!', 'success')
            return redirect(url_for('login'))
        except pymysql.MySQLError as e:
            if e.args[0] == 1062:  # Duplicate entry error
                flash('Username already exists!', 'danger')
            else:
                flash(f"Error: {str(e)}", 'danger')
        finally:
            cursor.close()
            conn.close()
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
            user = cursor.fetchone()
            if user and check_password_hash(user['password'], password):  # Adjusted for dict cursor
                session['username'] = username
                flash('Login successful!', 'success')
                return redirect(url_for('content'))
            else:
                flash('Invalid credentials!', 'danger')
        finally:
            cursor.close()
            conn.close()
    return render_template('login.html')


@app.route('/content')
def content():
    if 'username' not in session:
        flash('Please log in to access courses!', 'warning')
        return redirect(url_for('login'))

    courses = [
        {
            'title': 'Python Programming',
            'description': 'Master Python basics and build real-world applications.',
            'image': 'https://images.pexels.com/photos/1181675/pexels-photo-1181675.jpeg',
            'badge': 'Beginner',
            'link': 'python-programming',
        },
        {
            'title': 'Web Development',
            'description': 'Learn HTML, CSS, JavaScript and Flask for modern web apps.',
            'image': 'https://images.pexels.com/photos/1181674/pexels-photo-1181674.jpeg',
            'badge': 'Intermediate',
            'link': 'web-development',
        },
        {
            'title': 'Data Science',
            'description': 'Explore data analysis, visualization, and machine learning.',
            'image': 'https://images.pexels.com/photos/1181263/pexels-photo-1181263.jpeg',
            'badge': 'Advanced',
            'link': 'data-science',
        },
    ]

    return render_template('content.html', courses=courses)


@app.route('/enroll/<course_name>')
def enroll(course_name):
    if 'username' not in session:
        flash('Please log in to enroll in courses!', 'warning')
        return redirect(url_for('login'))

    course_title = course_name.replace('-', ' ').title()
    flash(f'You have successfully enrolled in {course_title}!', 'success')
    return redirect(url_for('content'))


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out!', 'info')
    return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(debug=True)

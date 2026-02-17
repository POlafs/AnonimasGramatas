import requests
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)

# lietosim sqlalchemy, kkas uz mana datora neiet
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///books.db'
db = SQLAlchemy(app)

# var klasi uztaisīt jau python db vienkāršošanai
class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    author = db.Column(db.String, nullable=False)
    year = db.Column(db.Integer)
    rating = db.Column(db.Integer) 
    review = db.Column(db.Text)
    image_url = db.Column(db.String(500)) 
    date_added = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/add', methods=['GET', 'POST'])
def add_book():
    if request.method == 'POST':
        if request.form.get('password') == "Parole123":
            isbn = request.form.get('isbn', '').strip().replace("-", "").replace(" ", "") #api vajag vienkārša skaitļa formātā nevis xxx-x-xxx-xxxxx-x
            url = f"https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg"
            new_book = Book(
                title=request.form.get('title'),
                author=request.form.get('author'),
                year=int(request.form.get('year')),
                rating=int(request.form.get('rating')),
                review=request.form.get('review'),
                image_url=url,
                date_added=datetime.now() #laiks
            )
            
            db.session.add(new_book)
            db.session.commit()
            return redirect(url_for('view_reviews'))#lai iet pa taisno uz review, lai var apskatīt rezultātus
            
    return render_template('add_book.html')

@app.route('/reviews')
def view_reviews():
    all_books = Book.query.order_by(Book.date_added.asc()).all()
    return render_template('reviews.html', books=all_books)

@app.route('/ranking')
def ranking():
    ranked_books = Book.query.order_by(Book.rating.desc()).all()
    return render_template('ranking.html', books=ranked_books)

if __name__ == "__main__":
    app.run(debug=True)
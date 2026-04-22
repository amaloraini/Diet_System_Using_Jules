import os
from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Meal
from sqlalchemy import func
from datetime import datetime, timezone

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'super_secret_key')  # Needed for flash messages
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///diet.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    meals = Meal.query.order_by(Meal.date.desc()).all()

    # Calculate daily totals
    today = datetime.now(timezone.utc).date()
    daily_totals = db.session.query(
        func.sum(Meal.calories).label('total_calories'),
        func.sum(Meal.protein).label('total_protein'),
        func.sum(Meal.carbs).label('total_carbs'),
        func.sum(Meal.fat).label('total_fat')
    ).filter(func.date(Meal.date) == today).first()

    return render_template('index.html', meals=meals, daily_totals=daily_totals)

@app.route('/add', methods=['GET', 'POST'])
def add_meal():
    if request.method == 'POST':
        name = request.form['name']
        calories = request.form['calories']
        protein = request.form.get('protein', '0')
        carbs = request.form.get('carbs', '0')
        fat = request.form.get('fat', '0')

        try:
            new_meal = Meal(
                name=name,
                calories=int(calories),
                protein=float(protein) if protein else 0.0,
                carbs=float(carbs) if carbs else 0.0,
                fat=float(fat) if fat else 0.0
            )
            db.session.add(new_meal)
            db.session.commit()
            return redirect(url_for('index'))
        except ValueError:
            flash("Invalid input. Please ensure numbers are entered correctly.", "error")
            return redirect(url_for('add_meal'))

    return render_template('add_meal.html')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')

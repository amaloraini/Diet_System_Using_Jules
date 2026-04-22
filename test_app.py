import os
import pytest
from app import app, db
from models import Meal

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SECRET_KEY'] = 'test_secret'

    with app.test_client() as client:
        with app.app_context():
            db.drop_all()
            db.create_all()
        yield client

def test_index_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Diet Tracker' in response.data

def test_add_meal(client):
    response = client.post('/add', data={
        'name': 'Test Meal',
        'calories': '500',
        'protein': '20',
        'carbs': '50',
        'fat': '15'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Test Meal' in response.data
    assert b'500' in response.data

    with app.app_context():
        meal = Meal.query.first()
        assert meal is not None
        assert meal.name == 'Test Meal'
        assert meal.calories == 500
        assert meal.protein == 20.0
        assert meal.carbs == 50.0
        assert meal.fat == 15.0

def test_add_meal_invalid_input(client):
    response = client.post('/add', data={
        'name': 'Invalid Meal',
        'calories': 'not_a_number',
        'protein': '20',
        'carbs': '50',
        'fat': '15'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Invalid input' in response.data

    with app.app_context():
        meal = Meal.query.first()
        assert meal is None

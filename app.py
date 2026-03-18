from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
import os

app = Flask(__name__)
base_dir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    event_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.Date, default=date.today)
    icon = db.Column(db.String(50), default="fa-star")
    quote = db.Column(db.String(200), default="")

def get_event_info(name):
    name = name.lower()
    details = {
        "ميلاد": {"icon": "fa-cake-candles", "quote": "سنة حلوة يا جميل! 🎂"},
        "سفر": {"icon": "fa-plane", "quote": "تروح وترجع بالسلامة! ✈️"},
        "تخرج": {"icon": "fa-graduation-cap", "quote": "ألف مبروك النجاح الباهر! 🎓"},
        "زواج": {"icon": "fa-ring", "quote": "بارك الله لكما وبارك عليكما! 💍"},
        "عيد": {"icon": "fa-moon", "quote": "عساكم من عواده! 🌙"},
        "مباراة": {"icon": "fa-futbol", "quote": "بالتوفيق لفريقك المفضل! ⚽"}
    }
    for key, val in details.items():
        if key in name: return val
    return {"icon": "fa-star", "quote": "يوم مميز ينتظرك! ✨"}

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form.get('event_name')
        date_str = request.form.get('event_date')
        if name and date_str:
            info = get_event_info(name)
            new_event = Event(name=name, event_date=datetime.strptime(date_str, '%Y-%m-%d').date(), icon=info['icon'], quote=info['quote'])
            db.session.add(new_event)
            db.session.commit()
            return redirect(url_for('index'))

    events = Event.query.order_by(Event.event_date).all()
    today = date.today()
    events_list = []
    for ev in events:
        days_left = (ev.event_date - today).days
        total = max(1, (ev.event_date - ev.created_at).days)
        progress = max(0, min(100, 100 - (days_left / total * 100)))
        events_list.append({'id': ev.id, 'name': ev.name, 'date': ev.event_date, 'days': days_left, 'icon': ev.icon, 'quote': ev.quote, 'progress': int(progress)})
    
    return render_template('index.html', events=events_list)

@app.route('/edit/<int:id>', methods=['POST'])
def edit(id):
    event = Event.query.get_or_404(id)
    event.name = request.form.get('name')
    date_str = request.form.get('date')
    event.event_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    # تحديث الأيقونة والقولة بناءً على الاسم الجديد
    info = get_event_info(event.name)
    event.icon = info['icon']
    event.quote = info['quote']
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete/<int:id>')
def delete(id):
    db.session.delete(Event.query.get_or_404(id))
    db.session.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    with app.app_context(): db.create_all()
    app.run(debug=True)
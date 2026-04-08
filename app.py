from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Users: username -> [password, role]
users = {
    'gwapo': ['admin123', 'admin'],
    'pangit': ['user123', 'user']
}

# Events #------------just add something there
events = [
    {'id': 1, 'name': 'Event 1', 'date': '2026-04-10'},
    {'id': 2, 'name': 'Event 2', 'date': '2026-04-12'},
    {'id': 3, 'name': 'Event 3', 'date': '2026-04-15'},
    {'id': 4, 'name': 'Event 4', 'date': '2026-04-18'},
    {'id': 5, 'name': 'Event 5', 'date': '2026-04-20'}
]

attendance_records = {}  # username -> list of attendance

# ---------------- ROUTES ----------------
@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        uname = request.form.get('username','').strip()
        pwd = request.form.get('password','').strip()
        if uname in users and users[uname][0] == pwd:
            session['username'] = uname
            session['role'] = users[uname][1]
            if session['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash("Invalid username or password")
            return redirect(url_for('login'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully")
    return redirect(url_for('login'))

# ---------------- USER ----------------
@app.route('/user/dashboard')
def user_dashboard():
    if 'username' not in session or session.get('role') != 'user':
        return redirect(url_for('login'))
    return render_template('userdashboard.html', username=session['username'])

@app.route('/user/events', methods=['GET','POST'])
def user_events():
    if 'username' not in session or session.get('role') != 'user':
        return redirect(url_for('login'))
    if request.method == 'POST':
        selected = request.form.getlist('event')
        session['selected_events'] = selected
        return redirect(url_for('user_attendance'))
    return render_template('user_events.html', events=events)

@app.route('/user/attendance', methods=['GET','POST'])
def user_attendance():
    if 'username' not in session or session.get('role') != 'user':
        return redirect(url_for('login'))
    selected_ids = session.get('selected_events', [])
    selected_events = [e for e in events if str(e['id']) in selected_ids]
    if request.method == 'POST':
        user = session['username']
        if user not in attendance_records:
            attendance_records[user] = []
        for e in selected_events:
            attendance_records[user].append({
                'event': e['name'],
                'date': e['date'],
                'morning_in': request.form.get(f'{e["id"]}_morning_in'),
                'morning_out': request.form.get(f'{e["id"]}_morning_out'),
                'afternoon_in': request.form.get(f'{e["id"]}_afternoon_in'),
                'afternoon_out': request.form.get(f'{e["id"]}_afternoon_out')
            })
        flash("Attendance submitted successfully")
        return redirect(url_for('user_dashboard'))
    return render_template('user_attendance.html', events=selected_events)

@app.route('/user/reports')
def user_reports():
    if 'username' not in session or session.get('role') != 'user':
        return redirect(url_for('login'))
    user = session['username']
    records = attendance_records.get(user, [])
    return render_template('user_reports.html', records=records)

# ---------------- ADMIN ----------------
@app.route('/admin/dashboard')
def admin_dashboard():
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template('admindashboard.html', username=session['username'])

@app.route('/admin/events', methods=['GET','POST'])
def admin_events():
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    search = request.args.get('search', '')
    filtered = [e for e in events if search.lower() in e['name'].lower()]
    return render_template('admin_events.html', events=filtered, search=search)

@app.route('/admin/reports')
def admin_reports():
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    return render_template('admin_reports.html', records=attendance_records)

@app.route('/admin/settings/add', methods=['GET','POST'])
def add_event():
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    if request.method == 'POST':
        new_id = max([e['id'] for e in events])+1 if events else 1
        name = request.form.get('name')
        date = request.form.get('date')
        events.append({'id': new_id, 'name': name, 'date': date})
        flash("Event added successfully")
        return redirect(url_for('admin_events'))
    return render_template('add_event.html')

@app.route('/admin/settings/edit/<int:event_id>', methods=['GET','POST'])
def edit_event(event_id):
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    event = next((e for e in events if e['id']==event_id), None)
    if not event:
        flash("Event not found")
        return redirect(url_for('admin_events'))
    if request.method == 'POST':
        event['name'] = request.form.get('name')
        event['date'] = request.form.get('date')
        flash("Event updated successfully")
        return redirect(url_for('admin_events'))
    return render_template('edit_event.html', event=event)

@app.route('/admin/settings/delete/<int:event_id>')
def delete_event(event_id):
    if 'username' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
    global events
    events = [e for e in events if e['id'] != event_id]
    flash("Event deleted successfully")
    return redirect(url_for('admin_events'))

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)
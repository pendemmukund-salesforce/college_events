# importing what we need
from flask import Flask, render_template, request, redirect
import mysql.connector

# creating the flask app
app = Flask(__name__)

# connecting to mysql database
def get_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="event_db"
    )
    return connection

# home page - shows all events and registration form
@app.route('/')
def home():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM events")
    events = cursor.fetchall()
    cursor.execute("SELECT registrations.id, student_name, student_email, event_name FROM registrations JOIN events ON registrations.event_id = events.id")
    registrations = cursor.fetchall()
    connection.close()
    return render_template('index.html', events=events, registrations=registrations)

# add new event
@app.route('/add_event', methods=['POST'])
def add_event():
    event_name = request.form['event_name']
    event_date = request.form['event_date']
    venue = request.form['venue']
    description = request.form['description']

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO events (event_name, event_date, venue, description) VALUES (%s, %s, %s, %s)",
        (event_name, event_date, venue, description)
    )
    connection.commit()
    connection.close()
    return redirect('/')

# register for an event
@app.route('/register', methods=['POST'])
def register():
    student_name = request.form['student_name']
    student_email = request.form['student_email']
    event_id = request.form['event_id']

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        "INSERT INTO registrations (student_name, student_email, event_id) VALUES (%s, %s, %s)",
        (student_name, student_email, event_id)
    )
    connection.commit()
    connection.close()
    return redirect('/')

# cancel registration
@app.route('/cancel/<int:reg_id>')
def cancel(reg_id):
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM registrations WHERE id = %s", (reg_id,))
    connection.commit()
    connection.close()
    return redirect('/')

# search events
@app.route('/search')
def search():
    keyword = request.args.get('keyword')
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM events WHERE event_name LIKE %s",
        ('%' + keyword + '%',)
    )
    events = cursor.fetchall()
    cursor.execute("SELECT registrations.id, student_name, student_email, event_name FROM registrations JOIN events ON registrations.event_id = events.id")
    registrations = cursor.fetchall()
    connection.close()
    return render_template('index.html', events=events, registrations=registrations)

# run the app
if __name__ == '__main__':
    app.run(debug=True,port=5002)
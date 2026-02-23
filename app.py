from flask import Flask, render_template
import sqlite3

app = Flask(__name__)

@app.route('/') 

def index():

    conn = sqlite3.connect('database/sensor_data.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM sensor_readings ORDER BY timestamp DESC LIMIT 50")
    data = cursor.fetchall()

    conn.close()

    return render_template('index.html', data=data)

if __name__ == '__main__':

    app.run(debug=True)
    
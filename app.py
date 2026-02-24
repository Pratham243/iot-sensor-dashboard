from flask import Flask, render_template
from flask import jsonify 
import sqlite3
import pandas as pd 
import plotly.express as px
import plotly.utils
import json 

app = Flask(__name__)

@app.route('/') 

def index():

    conn = sqlite3.connect('database/sensor_data.db')

    df = pd.read_sql_query("SELECT * FROM sensor_readings ORDER BY timestamp", conn)
    conn.close()

    # Creating a temperature chart.

    fig_temp = px.line(df, x='timestamp',y='temperature',
                       title='Temperature Over Time',
                       labels={'temperature': 'Temperature (°C)', 'timestamp':'Time'})
    
    # Creating humidty chart
    fig_humidity = px.line(df, x='timestamp',y='humidity',
                           title='Humidity Over Time',labels={'humidty': 'Humidity (%)','timestamp': 'Time'},
                           color_discrete_sequence=['green'])
    
    # Converting charts to JSON for HTML template

    graph_temp_json = json.dumps(fig_temp, cls=plotly.utils.PlotlyJSONEncoder)
    graph_humidity_json = json.dumps(fig_humidity, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template('dashboard.html', graph_temp_json=graph_temp_json,
                           graph_humidity_json=graph_humidity_json)
    
@app.route('/api/data')
def api_data():
    conn = sqlite3.connect('database/sensor_data.db')
    df = pd.read_sql_query("SELECT * FROM sensor_readings ORDER BY timestamp DESC LIMIT 50", conn)
    conn.close() 

    # Calculate statistics

    stats = {
        'avg_temp' : float(df['temperature'].mean()),
        'avg_humidity': float(df['humidity'].mean()),
        'total_readings': len(df),
        'recent_readings': df.head(10).to_dict('records')
    }

    return jsonify(stats)

if __name__ == '__main__':

    app.run(debug=True)
    
# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, jsonify, Response
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.utils
import json
import io
import csv
from datetime import datetime, timedelta
from database import SensorDatabase

app = Flask(__name__)

# Ensure DB is initialized
db_helper = SensorDatabase()

@app.route('/')
def index():
    filter_days = request.args.get('days', '7')
    filter_zone = request.args.get('zone', 'all')

    conn = sqlite3.connect('database/sensor_data.db')
    
    query = "SELECT * FROM sensor_readings WHERE 1=1"
    params = []
    
    if filter_days != 'all':
        try:
            days = int(filter_days)
            cutoff = datetime.now() - timedelta(days=days)
            query += " AND timestamp >= ?"
            params.append(cutoff.strftime("%Y-%m-%d %H:%M:%S"))
        except ValueError:
            pass
            
    if filter_zone != 'all':
        query += " AND zone_id = ?"
        params.append(filter_zone)
        
    query += " ORDER BY timestamp ASC"
    
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    if df.empty:
        # Generate initial sample telemetry if database is empty
        db_helper.generate_bulk_readings(100)
        conn = sqlite3.connect('database/sensor_data.db')
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()

    # Calculate statistics & threshold bounds
    mean_temp = df['temperature'].mean()
    std_temp = df['temperature'].std() if len(df) > 1 else 1.0
    lower_bound = round(mean_temp - (2 * std_temp), 1)
    upper_bound = round(mean_temp + (2 * std_temp), 1)

    # Flag statistical or recorded deviations
    if 'is_deviation' not in df.columns:
        df['is_deviation'] = ((df['temperature'] < lower_bound) | (df['temperature'] > upper_bound)).astype(int)
    
    total_samples = len(df)
    deviation_count = int(df['is_deviation'].sum())
    compliance_rate = round(((total_samples - deviation_count) / total_samples * 100), 1) if total_samples > 0 else 100.0

    # Temperature Chart with Deviation Markers
    fig_temp = px.line(
        df, x='timestamp', y='temperature', color='zone_id',
        title=f'Sample Center Temperature Telemetry (Mean: {mean_temp:.1f}°C | ±2σ Control Limits)',
        labels={'temperature': 'Temperature (°C)', 'timestamp': 'Timestamp', 'zone_id': 'Storage Zone'},
        color_discrete_map={
            'Zone-A Cleanroom Storage': '#0A8276',
            'Zone-B Sample Racks': '#003B5C',
            'Zone-C Cold-Chain Storage': '#2563EB'
        }
    )
    
    # Highlight Out-of-Spec Deviations in Red
    anomalies = df[df['is_deviation'] == 1]
    if not anomalies.empty:
        fig_temp.add_trace(go.Scatter(
            x=anomalies['timestamp'],
            y=anomalies['temperature'],
            mode='markers',
            marker=dict(color='#DC2626', size=9, symbol='diamond'),
            name='Deviation Excursion',
            hovertext=anomalies.get('deviation_reason', 'DEVIATION')
        ))
    
    fig_temp.update_layout(
        template='plotly_white',
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    # Humidity Chart
    fig_humidity = px.line(
        df, x='timestamp', y='humidity', color='zone_id',
        title='Storage Environmental Humidity Telemetry (%)',
        labels={'humidity': 'Relative Humidity (%)', 'timestamp': 'Timestamp', 'zone_id': 'Storage Zone'},
        color_discrete_map={
            'Zone-A Cleanroom Storage': '#0D9488',
            'Zone-B Sample Racks': '#6366F1',
            'Zone-C Cold-Chain Storage': '#0284C7'
        }
    )
    fig_humidity.update_layout(
        template='plotly_white',
        margin=dict(l=40, r=40, t=50, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )

    graph_temp_json = json.dumps(fig_temp, cls=plotly.utils.PlotlyJSONEncoder)
    graph_humidity_json = json.dumps(fig_humidity, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template(
        'dashboard.html',
        graph_temp_json=graph_temp_json,
        graph_humidity_json=graph_humidity_json,
        current_days=filter_days,
        current_zone=filter_zone,
        total_samples=total_samples,
        avg_temp=f"{mean_temp:.1f}",
        avg_humidity=f"{df['humidity'].mean():.1f}",
        deviation_count=deviation_count,
        compliance_rate=f"{compliance_rate}%",
        lower_bound=f"{lower_bound:.1f}",
        upper_bound=f"{upper_bound:.1f}"
    )

@app.route('/api/data')
def api_data():
    filter_days = request.args.get('days', '7')
    filter_zone = request.args.get('zone', 'all')

    conn = sqlite3.connect('database/sensor_data.db')
    query = "SELECT * FROM sensor_readings WHERE 1=1"
    params = []

    if filter_days != 'all':
        try:
            days = int(filter_days)
            cutoff = datetime.now() - timedelta(days=days)
            query += " AND timestamp >= ?"
            params.append(cutoff.strftime("%Y-%m-%d %H:%M:%S"))
        except ValueError:
            pass

    if filter_zone != 'all':
        query += " AND zone_id = ?"
        params.append(filter_zone)

    query += " ORDER BY timestamp DESC LIMIT 60"
    df = pd.read_sql_query(query, conn, params=params)
    conn.close()

    if df.empty:
        return jsonify({'avg_temp': 0, 'avg_humidity': 0, 'total_readings': 0, 'deviation_count': 0, 'recent_readings': []})

    recent_records = df.to_dict(orient='records')
    dev_count = int(df['is_deviation'].sum()) if 'is_deviation' in df.columns else 0

    return jsonify({
        'avg_temp': round(float(df['temperature'].mean()), 1),
        'avg_humidity': round(float(df['humidity'].mean()), 1),
        'total_readings': len(df),
        'deviation_count': dev_count,
        'recent_readings': recent_records
    })

@app.route('/api/sap/sync', methods=['POST'])
def sap_sync():
    """Simulate SAP S/4HANA ShapeLOG inventory sync & discrepancy reconciliation"""
    conn = sqlite3.connect('database/sensor_data.db')
    cursor = conn.cursor()
    cursor.execute("UPDATE sensor_readings SET sap_sync_status = 'RECONCILED' WHERE sap_sync_status = 'PENDING'")
    updated_rows = cursor.rowcount
    conn.commit()
    conn.close()
    return jsonify({
        'status': 'SUCCESS',
        'message': f'SAP ERP ShapeLOG synchronization complete. {updated_rows} batch discrepancies reconciled.',
        'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

@app.route('/api/export/csv')
def export_csv():
    """Export audit-compliant inventory & telemetry records for SAP logistics reporting"""
    conn = sqlite3.connect('database/sensor_data.db')
    df = pd.read_sql_query("SELECT id, timestamp, zone_id, sample_batch_id, temperature, humidity, is_deviation, deviation_reason, sap_sync_status FROM sensor_readings ORDER BY timestamp DESC", conn)
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Record_ID', 'Timestamp_UTC', 'Storage_Zone', 'Sample_Batch_ID', 'Temperature_C', 'Humidity_Pct', 'Is_Deviation', 'Deviation_Reason', 'SAP_Sync_Status'])
    
    for row in df.itertuples(index=False):
        writer.writerow(row)
        
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-disposition": "attachment; filename=Infineon_SampleCenter_Telemetry_Audit.csv"}
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)

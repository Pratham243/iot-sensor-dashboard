# -*- coding: utf-8 -*-
import sqlite3
import datetime
import random
import os

class SensorDatabase:
    def __init__(self, db_path="database/sensor_data.db"):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.create_table()
    
    def create_table(self):
        """Create and migrate the sample logistics sensor telemetry table"""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensor_readings(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                zone_id TEXT DEFAULT 'Zone-A Cleanroom Storage',
                sample_batch_id TEXT DEFAULT 'INF-SMP-1001',
                temperature REAL NOT NULL,
                humidity REAL NOT NULL,
                is_deviation INTEGER DEFAULT 0,
                deviation_reason TEXT DEFAULT 'NORMAL',
                sap_sync_status TEXT DEFAULT 'SYNCED'
            )
        ''')
        self.conn.commit()
        
        # Ensure new columns exist for existing tables
        self.cursor.execute("PRAGMA table_info(sensor_readings)")
        cols = [row[1] for row in self.cursor.fetchall()]
        new_cols = [
            ("zone_id", "TEXT DEFAULT 'Zone-A Cleanroom Storage'"),
            ("sample_batch_id", "TEXT DEFAULT 'INF-SMP-1001'"),
            ("is_deviation", "INTEGER DEFAULT 0"),
            ("deviation_reason", "TEXT DEFAULT 'NORMAL'"),
            ("sap_sync_status", "TEXT DEFAULT 'SYNCED'")
        ]
        for col_name, col_type in new_cols:
            if col_name not in cols:
                try:
                    self.cursor.execute(f"ALTER TABLE sensor_readings ADD COLUMN {col_name} {col_type}")
                    self.conn.commit()
                except Exception:
                    pass
        print("Table 'sensor_readings' is verified and ready with Smart Logistics schema.")

    def generate_reading(self, timestamp=None, zone_id=None):
        """Generate realistic semiconductor sample storage telemetry with threshold validation"""
        zones = {
            'Zone-A Cleanroom Storage': {'temp': (20.0, 22.5), 'hum': (40.0, 50.0), 'prefix': 'INF-WFR'},
            'Zone-B Sample Racks': {'temp': (19.0, 23.5), 'hum': (35.0, 55.0), 'prefix': 'INF-SMP'},
            'Zone-C Cold-Chain Storage': {'temp': (2.0, 6.0), 'hum': (30.0, 45.0), 'prefix': 'INF-CC'}
        }
        
        if not zone_id or zone_id not in zones:
            zone_id = random.choice(list(zones.keys()))
            
        z_config = zones[zone_id]
        
        # 92% normal operation, 8% controlled deviation for discrepancy audit testing
        has_anomaly = (random.random() < 0.08)
        
        if not has_anomaly:
            temp = round(random.uniform(z_config['temp'][0], z_config['temp'][1]), 1)
            hum = round(random.uniform(z_config['hum'][0], z_config['hum'][1]), 1)
            is_dev = 0
            dev_reason = 'NORMAL'
        else:
            is_dev = 1
            if random.random() < 0.6:
                temp = round(z_config['temp'][1] + random.uniform(3.0, 6.5), 1)
                hum = round(random.uniform(z_config['hum'][0], z_config['hum'][1]), 1)
                dev_reason = 'TEMPERATURE_EXCURSION'
            else:
                temp = round(random.uniform(z_config['temp'][0], z_config['temp'][1]), 1)
                hum = round(z_config['hum'][1] + random.uniform(15.0, 25.0), 1)
                dev_reason = 'HUMIDITY_SPIKE'

        if not timestamp:
            timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
        batch_id = f"{z_config['prefix']}-{random.randint(1000, 9999)}"
        sap_sync = 'PENDING' if is_dev else 'SYNCED'

        return timestamp, zone_id, batch_id, temp, hum, is_dev, dev_reason, sap_sync
    
    def insert_reading(self, timestamp, zone_id, batch_id, temperature, humidity, is_deviation=0, deviation_reason='NORMAL', sap_sync_status='SYNCED'):
        """Save sample telemetry reading to database"""
        self.cursor.execute('''
            INSERT INTO sensor_readings(timestamp, zone_id, sample_batch_id, temperature, humidity, is_deviation, deviation_reason, sap_sync_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (timestamp, zone_id, batch_id, temperature, humidity, is_deviation, deviation_reason, sap_sync_status))
        self.conn.commit()

    def generate_bulk_readings(self, count=120):
        """Generate multi-day historical time-series for logistics sample tracking"""
        print(f"Generating {count} semiconductor sample telemetry records...")
        base_time = datetime.datetime.now() - datetime.timedelta(days=7)
        
        for i in range(count):
            t = base_time + datetime.timedelta(minutes=i * 84)
            ts = t.strftime("%Y-%m-%d %H:%M:%S")
            timestamp, zone_id, batch_id, temp, hum, is_dev, dev_reason, sap_sync = self.generate_reading(timestamp=ts)
            self.insert_reading(timestamp, zone_id, batch_id, temp, hum, is_dev, dev_reason, sap_sync)
        
        print(f"Successfully initialized {count} sample logistics records.")

if __name__ == "__main__":
    print("Starting Smart Logistics and Sample Center Database Setup...")
    db = SensorDatabase()
    # Re-generate fresh bulk readings
    db.generate_bulk_readings(120)

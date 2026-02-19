import sqlite3
import datetime
import random

class SensorDatabase:
    def __init__(self, db_path="database/sensor_data.db"):

        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.create_table()
    
    def create_table(self):
        """Create the sensor readings table if it doesn't exist"""

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sensor_readings(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                temperature REAL NOT NULL,
                humidity REAL NOT NULL
            )
                            
        ''')
        self.conn.commit()
        print("Table 'sensor_readings' is ready")
        


    def generate_reading(self):
        """Generate one random sensor reading"""
        temperature = round(random.uniform(20.0, 30.0), 1)
        humidity = round(random.uniform(40.0, 70.0), 1)
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        return timestamp, temperature, humidity
    
    def insert_reading(self, timestamp, temperature, humidity):
        """Save one sensor reading to database"""
        self.cursor.execute('''
            INSERT INTO sensor_readings(timestamp,temperature, humidity)
            VALUES (?,?,?)
        ''', (timestamp, temperature ,humidity))
        self.conn.commit()
        print(f"Saved : {timestamp} - Temp {temperature}°C, Humidity: {humidity}%")

    def generate_bulk_readings(self, count=100):
        """Generate and save multiple readings at once"""
        print(f"Generating {count} sensor readings...")

        for i in range(count):
            timestamp, temp, hum = self.generate_reading()
            self.insert_reading(timestamp,temp, hum)
        
        print(f"Done! Added {count} readings to database")

if __name__ == "__main__":
    print("Starting IoT Sensor Database Setup...")

    # Create database object
    db = SensorDatabase()

    #Generate 10 test readings
    db.generate_bulk_readings(10)

    print("Database is ready with sample data.")



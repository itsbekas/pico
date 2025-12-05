import dht
from machine import Pin
import time
import lib_umqtt_simple as mqtt
from mqtt_secrets import MQTT_SERVER, MQTT_PORT, MQTT_USERNAME, MQTT_PASSWORD

# Setup DHT sensor
dht_sensor_pin = Pin(20)
dht_sensor = dht.DHT22(dht_sensor_pin)

# Setup MQTT client (connect once, reuse connection)
mqtt_client = mqtt.MQTTClient("pico-temp-check", MQTT_SERVER, port=MQTT_PORT, user=MQTT_USERNAME, password=MQTT_PASSWORD)
mqtt_client.connect()
print("Connected to MQTT broker")

def read_and_publish():
    try:
        # Read sensor data
        dht_sensor.measure()
        temperature = dht_sensor.temperature()
        humidity = dht_sensor.humidity()
        
        print("Temperature: {:.1f}C".format(temperature))
        print("Humidity: {:.1f}%".format(humidity))
        
        # Publish to bedroom sensor topics (same as main.py)
        mqtt_client.publish("sensor/bedroom/temperature", str(temperature))
        mqtt_client.publish("sensor/bedroom/humidity", str(humidity))
        
        print("Published to MQTT: sensor/bedroom/temperature and sensor/bedroom/humidity")
    except Exception as e:
        print("Error reading sensor or publishing:", e)

# Main loop - run every 2 minutes
try:
    while True:
        read_and_publish()
        time.sleep(120)  # 2 minutes = 120 seconds
except KeyboardInterrupt:
    print("Program interrupted by user")
    mqtt_client.disconnect()
    print("Disconnected from MQTT")

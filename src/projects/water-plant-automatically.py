from machine import Pin, ADC # Para definir os PINs onde os sensores estão ligados
import time

WATER_PUMP_PIN = 15
MOISTURE_SENSOR_PIN = 26

# Classes de MicroPython para ligar/desligar o sinal, entre outras coisas
water_pump = Pin(WATER_PUMP_PIN, Pin.OUT)
moisture_sensor = ADC(Pin(MOISTURE_SENSOR_PIN))

while True:
    moisture_value = moisture_sensor.read_u16()  # Lê o valor do sensor de humidade
    if moisture_value < 30000: # Tens de encontrar o valor certo para a planta e afins
        water_pump.on()  # Liga a bomba de água
        time.sleep(5)  # Mantém a bomba ligada por 5 segundos
        water_pump.off()  # Desliga a bomba de água
    time.sleep(30)  # Espera 30 segundos antes de verificar novamente


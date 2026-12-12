from machine import Pin, I2C
i2c = I2C(0, sda=Pin(11), scl=Pin(12), freq=100000)
print([hex(x) for x in i2c.scan()])

#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>

Adafruit_MPU6050 mpu;

void setup() {
  Serial.begin(9600);
  while (!Serial) { ; }
  Serial.println("Initialize MPU6050");

  if (!mpu.begin()) {
    Serial.println("Could not find a valid MPU6050 sensor, check wiring!");
    while (1);
  }

  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
}

void loop() {
  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);

  float accelX = a.acceleration.x / 9.81; // Convert m/s² to g
  float accelY = a.acceleration.y / 9.81;
  float accelZ = a.acceleration.z / 9.81;

  Serial.print("Accel X = ");
  Serial.print(accelX);
  Serial.print(" g, Accel Y = ");
  Serial.print(accelY);
  Serial.print(" g, Accel Z = ");
  Serial.print(accelZ);
  Serial.println(" g");

  delay(100);
}
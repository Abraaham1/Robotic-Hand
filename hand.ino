/*
  Robotic Hand Arduino Code
  Author: Abdulrahman
  Description: Receives serial commands from Python and controls servos
*/

#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver();

int minPulse = 130;
int maxPulse = 500;

int servoChannels[5] = {0, 1, 2, 3, 4};

void setup() {
  Serial.begin(115200);
  pwm.begin();
  pwm.setPWMFreq(50);
}

void setServo(int channel, int angle) {
  int pulse = map(angle, 0, 180, minPulse, maxPulse);
  pwm.setPWM(channel, 0, pulse);
}

void loop() {
  if (Serial.available()) {
    String data = Serial.readStringUntil('\n');

    int angles[5];
    sscanf(data.c_str(), "%d,%d,%d,%d,%d",
           &angles[0], &angles[1], &angles[2],
           &angles[3], &angles[4]);

    for (int i = 0; i < 5; i++) {
      setServo(servoChannels[i], angles[i]);
    }
  }
}

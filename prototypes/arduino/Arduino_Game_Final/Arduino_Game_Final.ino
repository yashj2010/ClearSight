#include <Adafruit_NeoPixel.h>
#include <MPU6050_tockn.h>
#include <Wire.h>
#include "OneButton.h"

MPU6050 mpu6050(Wire);
OneButton buttonTAP(4, false);

#define PIN        2
#define NUMPIXELS  73

Adafruit_NeoPixel pixels(NUMPIXELS, PIN, NEO_GRB + NEO_KHZ800);

int val = 90;
int speed = 100;
long timer = 0;
int pos = 0;
int gpos;
int bpos;
bool gameover = false;
bool dir = true;
int score = 0;

void randomField() {
  gpos = random(0, NUMPIXELS - 1);
  bpos = random(0, NUMPIXELS - 1);

  while ((abs(gpos - bpos) < 4) ||
         (abs(pos - bpos) < 5) ||
         (abs(pos - gpos) < 5)) {
    gpos = random(0, NUMPIXELS - 1);
    bpos = random(0, NUMPIXELS - 1);
  }

  pixels.clear();
  pixels.setPixelColor(gpos, pixels.Color(0, 255, 0));
  pixels.setPixelColor(bpos, pixels.Color(255, 0, 0));
  pixels.setPixelColor(pos, pixels.Color(0, 0, 255));
  pixels.show();
}

void gameOverF() {
  pixels.clear();
  Serial.println("gameover");

  for (int i = 0; i < NUMPIXELS; i++) {
    pixels.setPixelColor(i, pixels.Color(100, 0, 0));
    pixels.show();
    delay(10);
  }

  delay(1000);

  for (int i = 0; i < score; i++) {
    pixels.setPixelColor(i, pixels.Color(255, 255, 0));
    pixels.show();
    delay(100);
  }

  speed = 100;
  delay(2000);
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  mpu6050.begin();
  mpu6050.calcGyroOffsets(true);

  pinMode(4, INPUT_PULLUP);
  pixels.begin();
  pixels.setBrightness(10);

  pos = 0;
  randomField();
}

void loop() {
  buttonTAP.tick();

  if (digitalRead(7) == 0) {
    pixels.clear();
    pos = 0;
    score = 0;
    randomField();
    gameover = false;
  }

  delay(1000);

  while (!gameover) {
    buttonTAP.tick();
    click();
    mpu6050.update();

    if (millis() - timer > speed) {
      if (dir) {
        pos++;
        if (pos >= NUMPIXELS) {
          pos = 0;
          pixels.setPixelColor(NUMPIXELS - 1, pixels.Color(0, 0, 0));
        }
        pixels.setPixelColor(pos, pixels.Color(0, 0, 255));
        pixels.setPixelColor(pos - 1, pixels.Color(0, 0, 0));
      } else {
        pos--;
        if (pos < 0) {
          pos = NUMPIXELS;
          pixels.setPixelColor(0, pixels.Color(0, 0, 0));
        }
        pixels.setPixelColor(pos, pixels.Color(0, 0, 255));
        pixels.setPixelColor(pos + 1, pixels.Color(0, 0, 0));
      }

      pixels.show();
      timer = millis();
    }

    if (pos == gpos) {
      randomField();
      score++;
      if (speed >= 30) speed -= 5;
    }

    if (pos == bpos) {
      gameOverF();
      gameover = true;
    }

    if (abs(mpu6050.getGyroX()) > val ||
        abs(mpu6050.getGyroY()) > val ||
        abs(mpu6050.getGyroZ()) > val) {
      gameOverF();
      gameover = true;
      Serial.println("Head Move");
    }
  }
}

void click() {
  int buttonState = 1;
  if (digitalRead(4) == 0) {
    dir = !dir;
    Serial.println("clicked");
    while (buttonState == 0) {
      buttonState = digitalRead(4);
    }
  }
}

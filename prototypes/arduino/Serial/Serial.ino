#include <Adafruit_NeoPixel.h>
#include <AccelStepper.h>


#define stepPin1 3 // Step pin for Motor 1
#define dirPin1 2  // Direction pin for Motor 1
#define stepPin2 5 // Step pin for Motor 2
#define dirPin2 4  // Direction pin for Motor 2

Adafruit_NeoPixel pixels(1, 9, NEO_GRB + NEO_KHZ800);

AccelStepper motorA(1, stepPin1, dirPin1); 
AccelStepper motorB(1, stepPin2, dirPin2); 
void setup() {
  // put your setup code here, to run once:
  Serial.begin(9600);

  motorA.setAcceleration(1000);  
  motorA.move(100);
  motorA.setMaxSpeed(100);
  

  motorB.setAcceleration(1000); 
  motorB.move(100);
  motorB.setMaxSpeed(100);

  pixels.begin();


}

int inp = 0;
int count=0;
int x=0;
int y=0;
int r=0;
int g=0;
int b=0;
void loop() {
  
  {
    inp=Serial.parseInt();
    count++;
    if (count>5){
      count=0;
      Serial.println(x);
      Serial.println(y);
      Serial.println(r);
      Serial.println(g);
      Serial.println(b);
        
        motorB.move(y);
        motorA.move(x);
        motorA.run();
        motorB.run();

        pixels.setPixelColor(1, pixels.Color(r, g, b));
        pixels.show();


      

    }else if(count=1){
      x=inp;
    }else if(count==2){
      y=inp;
    }else if (count==3){
      r=inp;
    }else if(count==4){
      g=inp;
    }else if (count==5){
      b=inp;
    }

  }
  // put your main code here, to run repeatedly:

}

---
name: arduino-engineering-project-builder
description: >
  Creates complete project plans for safe, educational Arduino projects, including servo + ultrasonic
  radar projects. Contains the wiring, a code template, safety notes and step-by-step set-up.
when_to_use: >
  When the user wants to plan an Arduino project, needs a circuit or a code template, or asks about
  "radar", "servo", "HC-SR04" or "sensor project". For educational engineering projects.
---

# Arduino engineering project builder

## Structure of the project plan

Produce this for every Arduino project:

```
## Project: [name]
**Difficulty:** beginner / intermediate / advanced
**Time:** ~X hours
**Purpose:** education / prototype / demonstration

### 1. Parts
### 2. Circuit (as text)
### 3. Wiring table (pin map)
### 4. Code template
### 5. Safety notes
### 6. Test procedure
### 7. Ideas for extension
```

## Standard project templates

### Servo + ultrasonic radar (HC-SR04 + SG90)

```
## Project: 180° ultrasonic radar
**Difficulty:** intermediate | **Time:** 2-3 hours

### 1. Parts
- Arduino Uno / Nano
- HC-SR04 ultrasonic sensor (1)
- SG90 servo motor (1)
- Breadboard + jumper wires
- USB cable
- (Optional) Processing IDE for the display on the PC

### 2. Wiring (pin map)

HC-SR04:
  VCC  → Arduino 5V
  GND  → Arduino GND
  TRIG → Arduino D9
  ECHO → Arduino D10

SG90 servo:
  Red (VCC) → Arduino 5V
  Brown (GND) → Arduino GND
  Orange (signal) → Arduino D3 (PWM pin)

⚠️ SAFETY: an SG90 can draw 200 mA and more under load. With more than one servo use an
external 5 V supply (common GND) and do not overload the Arduino's 5V pin.

### 3. Arduino code template

#include <Servo.h>

// Pins
const int TRIG_PIN = 9;
const int ECHO_PIN = 10;
const int SERVO_PIN = 3;

// Parameters
const int SWEEP_MIN = 15;    // Servo minimum angle (°)
const int SWEEP_MAX = 165;   // Servo maximum angle (°)
const int STEP_DELAY = 15;   // Delay between steps (ms)
const int MAX_DISTANCE = 200; // Maximum distance (cm)

Servo radarServo;

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  radarServo.attach(SERVO_PIN);
  radarServo.write(SWEEP_MIN);
  delay(1000);  // Let the servo settle
}

float measureDistance() {
  // Send the TRIG pulse
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  
  // Measure the ECHO duration
  long duration = pulseIn(ECHO_PIN, HIGH, 30000); // 30ms timeout
  
  // Convert to distance: speed of sound = 343 m/s = 0.0343 cm/μs
  // There and back → /2
  float distance = (duration * 0.0343) / 2.0;
  
  // Reject invalid readings
  if (distance <= 0 || distance > MAX_DISTANCE) {
    return -1;  // Invalid
  }
  return distance;
}

void loop() {
  // Sweep right
  for (int angle = SWEEP_MIN; angle <= SWEEP_MAX; angle++) {
    radarServo.write(angle);
    delay(STEP_DELAY);
    
    float dist = measureDistance();
    
    // Send over serial as "ANGLE,DISTANCE"
    Serial.print(angle);
    Serial.print(",");
    Serial.println(dist);
  }
  
  // Sweep left
  for (int angle = SWEEP_MAX; angle >= SWEEP_MIN; angle--) {
    radarServo.write(angle);
    delay(STEP_DELAY);
    
    float dist = measureDistance();
    Serial.print(angle);
    Serial.print(",");
    Serial.println(dist);
  }
}

### 4. Display in Processing (optional)

Runs in the Processing IDE (processing.org):
- Read angle and distance from serial
- Draw the point in polar coordinates
- Simulate a radar screen

Basic structure:
import processing.serial.*;
Serial myPort;
// Polar → Cartesian: x = r*cos(θ), y = r*sin(θ)

### 5. Safety and calibration

⚠️ ELECTRICAL:
- When the Arduino runs from USB, the 5V pin can supply at most about 500 mA in total
- An SG90 draws ~10 mA idle and ~150-200 mA or more under load
- With 2 or more servos always use an external supply

⚠️ MECHANICAL:
- Forcing the servo past its limits can break the gears
- Use SWEEP_MIN=15 and SWEEP_MAX=165 (0° and 180° are the limits)
- Do not mount heavy objects on the servo (max torque: 1.8 kg·cm)

📏 CALIBRATION:
- HC-SR04: reliable between about 2 cm and 400 cm
- Readings below 2 cm are wrong
- The sound beam is a cone of about 15° (narrow objects can be missed)
- Temperature affects the speed of sound: v = 331 + 0.6*T (m/s)

### 6. Test procedure
1. Build the circuit without connecting the Arduino
2. Check the wiring by eye (especially TRIG/ECHO)
3. Connect the Arduino → open the Serial Monitor (9600 baud)
4. Hold an obstacle in front of it: does the reading make sense?
5. Does the servo move smoothly? Jitter usually means a power problem

### 7. Ideas for extension
- 2-axis radar (horizontal + vertical servo)
- Buzzer below a certain distance
- Data logging to an SD card
- Sending data to a phone over Bluetooth
- Building an occupancy grid
```

## Other kinds of project

Use the same structure:
- Always write the pin map
- Always include the safety notes
- Keep the code modular (clean setup/loop, separate functions)
- Add error checks (timeout, invalid values)
- Write comments in the user's language or in English

## Limits

- Give no guidance for circuits with mains voltage (230 V AC / 110 V AC)
- Do not suggest connecting a DC motor directly without a driver
- Warn about heat and swelling in projects with Li-Po batteries
- Do not build projects meant to cause harm

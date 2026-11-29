// KampungPing - SENSOR TEST (no WiFi, no Telegram)
// Upload, open Serial Monitor at 115200 baud, then poke each sensor.
//
//   Tilt switch  -> GPIO 6   (kettle)
//   Avoid (IR)   -> GPIO 7   (bathroom)
//   Button       -> GPIO 16  (bedroom)
//
// Prints a line every time a sensor changes, plus a status line every 3 s.

struct TestSensor {
  const char* name;
  int pin;
  int last;
  unsigned long changes;
};

TestSensor sensors[] = {
  { "KETTLE   (tilt,   GPIO 6) ", 6,  -1, 0 },
  { "BATHROOM (track,  GPIO 7) ", 7,  -1, 0 },
  { "BEDROOM  (button, GPIO 16)", 16, -1, 0 },
  { "TOUCH    (touch,  GPIO 4) ", 4,  -1, 0 },
};
const int N = sizeof(sensors) / sizeof(sensors[0]);
unsigned long lastStatus = 0;

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println();
  Serial.println("===== KampungPing sensor test =====");
  for (int i = 0; i < N; i++) {
    pinMode(sensors[i].pin, INPUT_PULLUP);
  }
  delay(100);
  for (int i = 0; i < N; i++) {
    sensors[i].last = digitalRead(sensors[i].pin);
    Serial.printf("%s  starts at %s\n", sensors[i].name, sensors[i].last ? "HIGH (1)" : "LOW  (0)");
  }
  Serial.println("Now tilt the kettle, wave at the Avoid sensor, press the button...");
  Serial.println();
}

void loop() {
  for (int i = 0; i < N; i++) {
    int v = digitalRead(sensors[i].pin);
    if (v != sensors[i].last) {
      sensors[i].changes++;
      Serial.printf("[%7.1fs] %s  %s -> %s   (changes: %lu)\n",
                    millis() / 1000.0, sensors[i].name,
                    sensors[i].last ? "HIGH" : "LOW ", v ? "HIGH" : "LOW ",
                    sensors[i].changes);
      sensors[i].last = v;
    }
  }

  if (millis() - lastStatus >= 3000) {
    lastStatus = millis();
    Serial.printf("status: kettle=%d  bathroom=%d  bedroom=%d  touch=%d\n",
                  digitalRead(6), digitalRead(7), digitalRead(16), digitalRead(4));
  }
  delay(10);
}

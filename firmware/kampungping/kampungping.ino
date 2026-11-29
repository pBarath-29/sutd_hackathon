// =====================================================================
//  KampungPing - ESP32-S3-DevKitC-1  ->  Telegram (no server needed)
// =====================================================================
//  Wiring (every module: + to 3V3, - to GND, signal pin below)
//    Tilt switch  -> GPIO 6   = kettle   (morning tea)
//    Tracking     -> GPIO 7   = bathroom door (white paper on door, sensor on frame)
//    Button       -> GPIO 16  = bedroom  (woke up / "I'm OK")
//    Touch sensor -> GPIO 4   = "call me" check-in pad (use the D0 / S pin)
//
//  Story the code follows:
//    1. Bedroom button pressed       -> "Mdm Tan is up"
//    2. Kettle tilted (poured)       -> "Morning tea made, all normal"
//    3. Woke up but NO kettle in time -> ALERT to Telegram with button
//       [I'll check on her]
//    4. Nobody taps the button in time -> ESCALATION message
//    5. Bedroom button pressed during an alert = "I'm OK", alert cleared
//    6. Many bathroom trips in a short time -> wellness note
//    7. Touch pad tapped -> "Mdm Tan would like a call" with button
//       [I'll call her]  (also clears an active alert: she's clearly OK)
//
//  Telegram commands: /status  /reset (start a new day for the demo)  /help
//
//  Libraries (Arduino IDE > Library Manager):
//    - "UniversalTelegramBot" by Brian Lough
//    - "ArduinoJson" by Benoit Blanchon
//
//  At power-on/reset: kettle UPRIGHT, bathroom door CLOSED,
//  button NOT pressed, nobody touching the touch pad
//  (the code learns each sensor's resting state).
// =====================================================================

#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <UniversalTelegramBot.h>
#include <ArduinoJson.h>
#include <time.h>

// ===================== 1. FILL THESE IN ==============================
// WiFi + Telegram credentials live in secrets.h (gitignored).
// Copy secrets.example.h -> secrets.h and fill in your own values.
#include "secrets.h"
const char* SENIOR_NAME = "Mdm Tan";

// ===================== 2. TIMINGS (demo values) ======================
// Short so you can demo in 1-2 minutes. Real-life values in comments.
const uint32_t KETTLE_WINDOW_MS     = 60UL * 1000;      // real: ~2 hours after waking
const uint32_t ESCALATE_MS          = 60UL * 1000;      // real: 15-30 minutes
const uint32_t BATHROOM_WINDOW_MS   = 5UL * 60 * 1000;  // real: 1 hour
const int      BATHROOM_ALERT_COUNT = 3;                // trips within window -> note
const bool     LOG_EVERY_EVENT      = true;             // send a Telegram msg for every sensor event
const uint32_t TELEGRAM_POLL_MS     = 2000;

// ===================== 3. PINS =======================================
const int PIN_KETTLE   = 6;
const int PIN_BATHROOM = 7;
const int PIN_BEDROOM  = 16;
const int PIN_TOUCH    = 4;

// =====================================================================

WiFiClientSecure secureClient;
UniversalTelegramBot bot(BOT_TOKEN, secureClient);

struct Sensor {
  const char*   name;
  int           pin;
  uint32_t      cooldownMs;     // ignore repeat triggers within this time
  uint32_t      rearmMs;        // must be back at rest this long before it can count again
  int           idleLevel;
  volatile bool triggered;
  uint32_t      lastEventMs;
  bool          armed;          // true = next trigger counts as a new event
  uint32_t      idleSinceMs;    // when the pin last returned to rest (0 = not at rest)
};

enum { S_KETTLE = 0, S_BATHROOM = 1, S_BEDROOM = 2, S_TOUCH = 3, NUM_SENSORS = 4 };

// Tested on real hardware: the tilt switch bounces ~10x/s while tilted and the
// door sensor can flicker as the door swings, so each sensor has
// to settle back at rest (rearmMs) before a new event is counted.
Sensor sensors[NUM_SENSORS] = {
  //  name        pin           cooldown  rearm
  { "kettle",   PIN_KETTLE,   3000,     2000 },  // upright for 2 s = kettle put down
  { "bathroom", PIN_BATHROOM, 10000,    1500 },  // in + out within 10 s = ONE trip (demo; real life ~10 min)
  { "bedroom",  PIN_BEDROOM,   500,      200 },
  { "touch",    PIN_TOUCH,   10000,     800 },  // one call request per 10 s (metal touch pads flicker while held)
};

// Interrupts latch a trigger even while the ESP32 is busy talking to Telegram
void IRAM_ATTR isrKettle()   { sensors[S_KETTLE].triggered   = true; }
void IRAM_ATTR isrBathroom() { sensors[S_BATHROOM].triggered = true; }
void IRAM_ATTR isrBedroom()  { sensors[S_BEDROOM].triggered  = true; }
void IRAM_ATTR isrTouch()    { sensors[S_TOUCH].triggered    = true; }

// ---- Day state -------------------------------------------------------
enum DayState { WAITING_WAKE, WAITING_KETTLE, ALERT_SENT, ESCALATED, SOMEONE_CHECKING, ALL_GOOD };
DayState state = WAITING_WAKE;

uint32_t wokeAtMs  = 0;
uint32_t alertAtMs = 0;
String   wokeAtStr   = "";
String   kettleAtStr = "";
int      bathroomTrips = 0;
uint32_t bathTimes[BATHROOM_ALERT_COUNT];
int      bathIdx = 0;
uint32_t lastBathNoteMs = 0;
uint32_t lastPollMs = 0;
int      callRequests = 0;
String   lastCallReqStr = "";
bool     callPending = false;     // touch pad tapped, nobody has said "I'll call" yet

// ---- Helpers ---------------------------------------------------------
String timeStr() {
  struct tm t;
  if (getLocalTime(&t, 50)) {
    char buf[16];
    strftime(buf, sizeof(buf), "%I:%M %p", &t);   // e.g. 07:42 AM
    return String(buf);
  }
  return String("t+") + (millis() / 1000) + "s";
}

void send(const String& text) {
  Serial.println("[TG] " + text);
  if (WiFi.status() == WL_CONNECTED) {
    if (!bot.sendMessage(CHAT_ID, text, "")) Serial.println("   (send failed)");
  }
}

void sendWithCheckButton(const String& text) {
  Serial.println("[TG+btn] " + text);
  if (WiFi.status() != WL_CONNECTED) return;
  String keyboard = "[[{\"text\":\"🙋 I'll check on her\",\"callback_data\":\"ack\"}]]";
  if (!bot.sendMessageWithInlineKeyboard(CHAT_ID, text, "", keyboard)) Serial.println("   (send failed)");
}

String statusText() {
  String s = "📋 Today for " + String(SENIOR_NAME) + "\n";
  s += "🛏️ Woke up: "    + (wokeAtStr.length()   ? wokeAtStr   : String("not yet")) + "\n";
  s += "☕ Morning tea: " + (kettleAtStr.length() ? kettleAtStr : String("not yet")) + "\n";
  s += "🚽 Bathroom trips: " + String(bathroomTrips) + "\n";
  s += "📞 Call requests: " + String(callRequests);
  if (callRequests) s += " (last " + lastCallReqStr + (callPending ? ", nobody has called yet" : ", answered") + ")";
  s += "\n";
  s += "Status: ";
  switch (state) {
    case WAITING_WAKE:     s += "💤 Not up yet"; break;
    case WAITING_KETTLE:   s += "👀 Up, waiting for morning routine"; break;
    case ALERT_SENT:       s += "🟡 Alert sent, waiting for a helper"; break;
    case ESCALATED:        s += "🔴 Escalated, nobody has responded"; break;
    case SOMEONE_CHECKING: s += "🙋 A helper is checking on her"; break;
    case ALL_GOOD:         s += "✅ Normal day"; break;
  }
  return s;
}

void resetDay() {
  state = WAITING_WAKE;
  wokeAtMs = alertAtMs = lastBathNoteMs = 0;
  wokeAtStr = kettleAtStr = "";
  bathroomTrips = 0;
  bathIdx = 0;
  callRequests = 0;
  lastCallReqStr = "";
  callPending = false;
  for (int i = 0; i < BATHROOM_ALERT_COUNT; i++) bathTimes[i] = 0;
}

// ---- Sensor handlers -------------------------------------------------
void onBedroom() {
  if (state == ALERT_SENT || state == ESCALATED) {
    state = ALL_GOOD;
    send("✅ " + String(SENIOR_NAME) + " pressed her bedside button at " + timeStr() +
         ". She's OK. Alert cleared, no visit needed.");
    return;
  }
  if (state == WAITING_WAKE) {
    state = WAITING_KETTLE;
    wokeAtMs = millis();
    wokeAtStr = timeStr();
    send("🛏️ " + String(SENIOR_NAME) + " is up (" + wokeAtStr + "). Watching for her morning routine...");
    return;
  }
  if (LOG_EVERY_EVENT) send("🛏️ Bedroom button pressed (" + timeStr() + ")");
}

void onKettle() {
  kettleAtStr = timeStr();
  switch (state) {
    case WAITING_WAKE:
    case WAITING_KETTLE:
      if (wokeAtStr.length() == 0) wokeAtStr = kettleAtStr;   // making tea = she's clearly up
      state = ALL_GOOD;
      send("☕ Morning tea made at " + kettleAtStr + ". Routine normal ✅");
      break;
    case ALERT_SENT:
    case ESCALATED:
    case SOMEONE_CHECKING:
      state = ALL_GOOD;
      send("☕ Kettle just used (" + kettleAtStr + "). " + String(SENIOR_NAME) +
           " is up and about. Alert cleared ✅");
      break;
    case ALL_GOOD:
      if (LOG_EVERY_EVENT) send("☕ Kettle used (" + kettleAtStr + ")");
      break;
  }
}

void onBathroom() {
  uint32_t now = millis();
  bathroomTrips++;
  bathTimes[bathIdx] = now;
  bathIdx = (bathIdx + 1) % BATHROOM_ALERT_COUNT;   // now points at the oldest entry

  if (LOG_EVERY_EVENT) send("🚽 Bathroom trip #" + String(bathroomTrips) + " (" + timeStr() + ")");

  if (bathroomTrips >= BATHROOM_ALERT_COUNT) {
    uint32_t oldest = bathTimes[bathIdx];
    bool frequent = (now - oldest) <= BATHROOM_WINDOW_MS;
    bool notRecentlyNoted = (lastBathNoteMs == 0) || (now - lastBathNoteMs > BATHROOM_WINDOW_MS);
    if (frequent && notRecentlyNoted) {
      lastBathNoteMs = now;
      send("📝 Wellness note: " + String(BATHROOM_ALERT_COUNT) + " bathroom trips in a short time. "
           "Frequent trips can be an early sign of infection or dehydration. Worth a gentle check-in call.");
    }
  }
}

void onTouch() {
  callRequests++;
  lastCallReqStr = timeStr();
  callPending = true;
  String keyboard = "[[{\"text\":\"📞 I'll call her\",\"callback_data\":\"call\"}]]";
  String text = "📞 " + String(SENIOR_NAME) + " would like someone to call her (" + lastCallReqStr + ").\n"
                "She tapped her check-in pad. Who can give her a ring?";
  if (state == ALERT_SENT || state == ESCALATED) {
    state = ALL_GOOD;   // she's awake and responsive
    text += "\n✅ She's responsive, so the earlier alert is cleared.";
  }
  Serial.println("[TG+btn] " + text);
  if (WiFi.status() == WL_CONNECTED &&
      !bot.sendMessageWithInlineKeyboard(CHAT_ID, text, "", keyboard)) Serial.println("   (send failed)");
}

// ---- Timers (missed routine + escalation) ----------------------------
void checkTimers() {
  uint32_t now = millis();
  if (state == WAITING_KETTLE && now - wokeAtMs >= KETTLE_WINDOW_MS) {
    state = ALERT_SENT;
    alertAtMs = now;
    sendWithCheckButton("🟡 ALERT: " + String(SENIOR_NAME) + " woke up at " + wokeAtStr +
                        " but hasn't made her morning tea. This is unusual for her.\n"
                        "Can a neighbour or volunteer check on her?");
  } else if (state == ALERT_SENT && now - alertAtMs >= ESCALATE_MS) {
    state = ESCALATED;
    sendWithCheckButton("🔴 ESCALATION: nobody has responded to the alert for " + String(SENIOR_NAME) +
                        ". No kettle use since waking at " + wokeAtStr +
                        ".\nFamily: please call her now. If no answer, consider calling 995.");
  }
}

// ---- Telegram commands / button taps ---------------------------------
void handleTelegram() {
  int n = bot.getUpdates(bot.last_message_received + 1);
  while (n) {
    for (int i = 0; i < n; i++) {
      telegramMessage& m = bot.messages[i];
      if (m.chat_id != String(CHAT_ID)) continue;   // ignore strangers

      if (m.type == "callback_query") {
        bot.answerCallbackQuery(m.query_id, "Thank you!");
        if (m.text == "ack" && (state == ALERT_SENT || state == ESCALATED)) {
          state = SOMEONE_CHECKING;
          send("🙋 " + m.from_name + " is going to check on " + String(SENIOR_NAME) + ". Others can stand by.");
        }
        if (m.text == "call") {
          if (callPending) {   // only the first tap counts
            callPending = false;
            send("📞 " + m.from_name + " is calling " + String(SENIOR_NAME) + " now. Others can stand by.");
          }
        }
        continue;
      }

      String t = m.text;
      if (t.startsWith("/status")) {
        send(statusText());
      } else if (t.startsWith("/reset")) {
        resetDay();
        send("🔄 New day started. Waiting for " + String(SENIOR_NAME) + " to wake up.");
      } else if (t.startsWith("/help") || t.startsWith("/start")) {
        send("KampungPing commands:\n/status - today's summary\n/reset - start a new day (demo)\n/help - this message");
      }
    }
    n = bot.getUpdates(bot.last_message_received + 1);
  }
}

// ---- Setup / loop ----------------------------------------------------
void connectWifi() {
  Serial.printf("Connecting to WiFi '%s'", WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  uint32_t start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 15000) {
    delay(300);
    Serial.print(".");
  }
  Serial.println();
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("WiFi OK, IP " + WiFi.localIP().toString());
  } else {
    Serial.println("WiFi FAILED. Check hotspot name/password and that it is 2.4 GHz.");
  }
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n=== KampungPing ===");

  for (int i = 0; i < NUM_SENSORS; i++) pinMode(sensors[i].pin, INPUT_PULLUP);
  delay(200);

  void (*isrs[NUM_SENSORS])() = { isrKettle, isrBathroom, isrBedroom, isrTouch };
  for (int i = 0; i < NUM_SENSORS; i++) {
    Sensor& s = sensors[i];
    s.idleLevel = digitalRead(s.pin);
    s.triggered = false;
    s.lastEventMs = 0;
    s.armed = true;
    s.idleSinceMs = millis();
    // trigger when the pin moves AWAY from its resting level
    attachInterrupt(digitalPinToInterrupt(s.pin), isrs[i], s.idleLevel == HIGH ? FALLING : RISING);
    Serial.printf("%-9s GPIO %2d resting=%s\n", s.name, s.pin, s.idleLevel ? "HIGH" : "LOW");
  }

  resetDay();
  connectWifi();
  secureClient.setInsecure();                          // fine for a prototype
  configTime(8 * 3600, 0, "pool.ntp.org", "time.google.com");  // Singapore time (UTC+8)

  send("🟢 KampungPing is online and watching over " + String(SENIOR_NAME) +
       "'s home.\nSend /status any time.");
}

void loop() {
  uint32_t now = millis();

  // 1. Sensor events
  for (int i = 0; i < NUM_SENSORS; i++) {
    Sensor& s = sensors[i];

    // Re-arm only after the sensor has been steadily back at rest for rearmMs
    if (digitalRead(s.pin) == s.idleLevel) {
      if (s.idleSinceMs == 0) s.idleSinceMs = now;
      if (!s.armed && now - s.idleSinceMs >= s.rearmMs) s.armed = true;
    } else {
      s.idleSinceMs = 0;
    }

    if (!s.triggered) continue;
    s.triggered = false;
    if (!s.armed) continue;                                                    // still bouncing / same event
    if (s.lastEventMs != 0 && now - s.lastEventMs < s.cooldownMs) continue;  // too soon
    s.armed = false;
    s.lastEventMs = now;
    Serial.printf("EVENT %s\n", s.name);
    if (i == S_KETTLE)   onKettle();
    if (i == S_BATHROOM) onBathroom();
    if (i == S_BEDROOM)  onBedroom();
    if (i == S_TOUCH)    onTouch();
  }

  // 2. Missed-routine + escalation timers
  checkTimers();

  // 3. Telegram commands and button taps
  if (WiFi.status() == WL_CONNECTED && now - lastPollMs >= TELEGRAM_POLL_MS) {
    lastPollMs = now;
    handleTelegram();
  }

  delay(10);
}

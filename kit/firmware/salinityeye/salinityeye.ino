#include <Wire.h>
#include <OneWire.h>
#include <DallasTemperature.h>

// Configure the EZO-EC for I2C, address 100, before connecting it.
const byte EC_ADDRESS = 100;
OneWire bus(2);
DallasTemperature thermometer(&bus);
char reply[32];

bool command(const char *message) {
  Wire.beginTransmission(EC_ADDRESS);
  Wire.write(message);
  if (Wire.endTransmission() != 0) return false;
  delay(1000);
  Wire.requestFrom(EC_ADDRESS, (byte)32);
  if (!Wire.available() || Wire.read() != 1) return false;
  byte i = 0;
  while (Wire.available() && i < sizeof(reply) - 1) {
    char c = Wire.read();
    if (!c) break;
    reply[i++] = c;
  }
  reply[i] = 0;
  return true;
}

void setup() {
  Serial.begin(9600);
  Serial.setTimeout(150);
  Wire.begin();
  thermometer.begin();
}

void loop() {
  thermometer.requestTemperatures();
  float t = thermometer.getTempCByIndex(0);
  if (t < 0 || t > 60) {
    Serial.println(F("# temperature probe unavailable or outside bench range"));
    delay(1000);
    return;
  }
  char setTemp[16] = "T,";
  dtostrf(t, 1, 2, setTemp + 2);
  if (!command(setTemp)) {
    Serial.println(F("# EC temperature compensation failed"));
    delay(1000);  // an absent or miswired carrier fails at once; do not flood the USB link
    return;
  }
  if (Serial.available()) {
    String input = Serial.readStringUntil('\n');
    input.trim();
    if (input == "Cal,dry" ||
        input == "Cal,low,1413" || input == "Cal,high,12880" ||   // irrigation and drainage water
        input == "Cal,low,12880" || input == "Cal,high,80000" ||  // brackish pond water
        input == "Cal,?" || input == "K,?" ||
        input == "K,1.0" || input == "O,EC,1") {
      if (command(input.c_str())) {
        Serial.print(F("# accepted "));
        Serial.print(input);
        Serial.print(' ');
        Serial.println(reply);
      } else Serial.println(F("# command failed"));
    } else if (input.length()) {
      Serial.print(F("# command not recognised: "));
      Serial.println(input.c_str());
    }
  }
  if (!command("R")) {
    Serial.println(F("# EC read failed"));
    delay(1000);
    return;
  }
  // EC is the first field when EC output is enabled.
  char *extra = strchr(reply, ',');
  if (extra) *extra = 0;
  char *end;
  double ec = strtod(reply, &end);
  if (!reply[0] || *end || !isfinite(ec) || ec < 0) {
    Serial.println(F("# invalid EC response"));
    return;
  }
  Serial.print(F("SE1,"));
  Serial.print(t, 2);
  Serial.print(',');
  Serial.println(ec, 2);
}

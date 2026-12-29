// Runs kit/firmware/salinityeye/salinityeye.ino unchanged on a PC.
// The Atlas EZO-EC carrier and the DS18B20 are replaced by the models below, so the
// firmware's commands, parsing and error paths can be exercised without any parts.
//
//   salinityeye_host --ec 1413 --water-temp 22 --loops 3
//   salinityeye_host --fault no-ezo --loops 2
//   salinityeye_host --send O,EC,1 --send Cal,? --loops 3
//
// Output is exactly what the Uno would print on USB serial.

#include <deque>
#include <set>
#include <vector>

#include "arduino_shim.h"
#include "Wire.h"
#include "OneWire.h"
#include "DallasTemperature.h"

HardwareSerial Serial;
TwoWire Wire;

namespace sim {
unsigned long now_ms = 0;

struct Scenario {
  double ec25 = 1413.0;           // true conductivity of the sample at 25 °C, µS/cm
  double water_temp = 25.0;       // true sample temperature, °C
  double probe_offset = 0.0;      // DS18B20 error, °C (datasheet: within ±0.5 °C)
  double solution_alpha = 0.0191; // how the sample's conductivity really changes per °C (KCl near 1.4 mS/cm)
  double device_alpha = 0.0191;   // the compensation coefficient the EZO applies (assumption, see sim/README.md)
  std::string fault = "none";
  int loops = 3;
  std::deque<std::string> serial_in;  // lines typed into the serial monitor, one per loop
} sc;

int loop_index = 0;
bool line_ready = false;

bool serial_waiting() { return line_ready && !sc.serial_in.empty(); }
std::string next_serial_line() {
  if (!serial_waiting()) return "";
  std::string s = sc.serial_in.front();
  sc.serial_in.pop_front();
  line_ready = false;
  return s + "\n";
}

float ds18b20_reading() {
  if (sc.fault == "no-temp") return DEVICE_DISCONNECTED_C;
  if (sc.fault == "power-on-85") return 85.0f;  // DS18B20 power-on reset value
  if (sc.fault == "intermittent-temp" && loop_index % 2 == 1) return DEVICE_DISCONNECTED_C;
  // The DS18B20 reports in 1/16 °C steps at 12-bit resolution.
  double t = sc.water_temp + sc.probe_offset;
  return (float)(std::round(t * 16.0) / 16.0);
}

// ---- EZO-EC model (I2C address 100) -------------------------------------------------
struct Ezo {
  double comp_temp = 25.0;
  std::set<std::string> outputs{"EC", "TDS", "S", "SG"};  // factory default: all four on
  int cal_points = 0;
  double k = 1.0;
  byte status = 255;
  std::string payload;
} ezo;

std::string ec_text(double ec) {
  // EZO prints fewer decimals as the value grows (assumed format; the parser accepts any).
  char buf[32];
  std::snprintf(buf, sizeof buf, ec < 10 ? "%.2f" : ec < 100 ? "%.1f" : "%.0f", ec);
  return buf;
}

byte i2c_write(byte address, const std::string &m) {
  if (address != 100 || sc.fault == "no-ezo") return 2;  // NACK on address
  ezo.payload.clear();
  ezo.status = 1;
  if (sc.fault == "syntax") { ezo.status = 2; return 0; }
  if (m.rfind("T,", 0) == 0) {
    ezo.comp_temp = std::atof(m.c_str() + 2);
  } else if (m == "R") {
    if (sc.fault == "busy") { ezo.status = 254; return 0; }
    if (sc.fault == "garbage") { ezo.payload = "ER"; return 0; }
    if (sc.fault == "negative") { ezo.payload = "-3.20"; return 0; }
    // Conductivity the cell sees at the real temperature, compensated back to 25 °C
    // with the temperature the firmware sent.
    double at_temp = sc.ec25 * (1.0 + sc.solution_alpha * (sc.water_temp - 25.0));
    double ec = at_temp / (1.0 + sc.device_alpha * (ezo.comp_temp - 25.0));
    std::string out;
    auto add = [&](const std::string &name, const std::string &value) {
      if (!ezo.outputs.count(name)) return;
      if (!out.empty()) out += ",";
      out += value;
    };
    char buf[32];
    add("EC", ec_text(ec));
    std::snprintf(buf, sizeof buf, "%.0f", ec * 0.54); add("TDS", buf);
    std::snprintf(buf, sizeof buf, "%.2f", ec / 1000.0 * 0.5); add("S", buf);
    add("SG", "1.000");
    ezo.payload = out;
  } else if (m == "Cal,?") {
    ezo.payload = "?CAL," + std::to_string(ezo.cal_points);
  } else if (m == "Cal,dry" || m == "Cal,low,1413" || m == "Cal,high,12880" ||
             m == "Cal,low,12880" || m == "Cal,high,80000") {
    ezo.cal_points = m == "Cal,dry" ? 0 : ezo.cal_points + 1;
  } else if (m == "K,?") {
    ezo.payload = "?K,1.0";
  } else if (m.rfind("K,", 0) == 0) {
    ezo.k = std::atof(m.c_str() + 2);
  } else if (m.rfind("O,", 0) == 0) {
    // O,EC,1 or O,TDS,0 ...
    size_t c = m.find(',', 2);
    std::string name = m.substr(2, c - 2);
    if (m.substr(c + 1) == "1") ezo.outputs.insert(name); else ezo.outputs.erase(name);
  } else {
    ezo.status = 2;
  }
  return 0;
}

std::string i2c_reply(byte address) {
  if (address != 100) return "";
  std::string r(1, (char)ezo.status);
  return r + ezo.payload;
}
}  // namespace sim

// The firmware itself, unchanged.
#include "../../kit/firmware/salinityeye/salinityeye.ino"

int main(int argc, char **argv) {
  using sim::sc;
  for (int i = 1; i + 1 < argc; i += 2) {
    std::string flag = argv[i], value = argv[i + 1];
    if (flag == "--ec") sc.ec25 = std::atof(value.c_str());
    else if (flag == "--water-temp") sc.water_temp = std::atof(value.c_str());
    else if (flag == "--probe-offset") sc.probe_offset = std::atof(value.c_str());
    else if (flag == "--solution-alpha") sc.solution_alpha = std::atof(value.c_str());
    else if (flag == "--device-alpha") sc.device_alpha = std::atof(value.c_str());
    else if (flag == "--fault") sc.fault = value;
    else if (flag == "--loops") sc.loops = std::atoi(value.c_str());
    else if (flag == "--send") sc.serial_in.push_back(value);
    else { std::fprintf(stderr, "unknown option %s\n", flag.c_str()); return 2; }
  }
  setup();
  for (sim::loop_index = 0; sim::loop_index < sc.loops; ++sim::loop_index) {
    sim::line_ready = true;  // a waiting command arrives before each pass of loop()
    loop();
  }
  std::fflush(stdout);
  std::fprintf(stderr, "virtual time %lu ms for %d loops\n", sim::now_ms, sc.loops);
  return 0;
}

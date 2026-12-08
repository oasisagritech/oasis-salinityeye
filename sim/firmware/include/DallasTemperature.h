// DS18B20 stand-in. The reading comes from the scenario in host_main.cpp.
#pragma once
#include "OneWire.h"

#define DEVICE_DISCONNECTED_C -127

namespace sim {
float ds18b20_reading();
}

class DallasTemperature {
 public:
  explicit DallasTemperature(OneWire *) {}
  void begin() {}
  void requestTemperatures() {}
  float getTempCByIndex(int) { return sim::ds18b20_reading(); }
};

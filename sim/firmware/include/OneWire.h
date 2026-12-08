#pragma once
#include "arduino_shim.h"

class OneWire {
 public:
  explicit OneWire(int pin) : pin(pin) {}
  int pin;
};

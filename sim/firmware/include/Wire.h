// I2C bus stand-in. The device on address 100 is the EZO-EC model in host_main.cpp.
#pragma once
#include "arduino_shim.h"

namespace sim {
// Returns the Wire.endTransmission() status (0 = ACK) and fills the reply the device will send.
byte i2c_write(byte address, const std::string &message);
std::string i2c_reply(byte address);
}  // namespace sim

class TwoWire {
 public:
  void begin() {}
  void beginTransmission(byte address) { address_ = address; out_.clear(); }
  size_t write(const char *s) { out_ += s; return std::strlen(s); }
  byte endTransmission() { return sim::i2c_write(address_, out_); }
  byte requestFrom(byte address, byte count) {
    in_ = sim::i2c_reply(address);
    in_.resize(count, '\0');  // a real EZO pads the rest of the request with zeros
    pos_ = 0;
    return count;
  }
  int available() { return pos_ < in_.size() ? (int)(in_.size() - pos_) : 0; }
  int read() { return pos_ < in_.size() ? (byte)in_[pos_++] : -1; }

 private:
  byte address_ = 0;
  std::string out_, in_;
  size_t pos_ = 0;
};

extern TwoWire Wire;

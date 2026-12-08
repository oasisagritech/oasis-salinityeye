// Minimal Arduino API for running SalinityEye firmware on a PC.
// Only what salinityeye.ino uses. Time is virtual: delay() advances a counter and never sleeps.
#pragma once

#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>

typedef unsigned char byte;
#define F(text) (text)

using std::isfinite;

namespace sim {
extern unsigned long now_ms;
std::string next_serial_line();  // empty when nothing is waiting
bool serial_waiting();
}  // namespace sim

inline void delay(unsigned long ms) { sim::now_ms += ms; }
inline unsigned long millis() { return sim::now_ms; }

inline char *dtostrf(double value, signed char width, unsigned char prec, char *out) {
  // Like AVR dtostrf: writes only the characters needed, so the caller's buffer size is what matters.
  char tmp[64];
  int n = std::snprintf(tmp, sizeof tmp, "%*.*f", (int)width, (int)prec, value);
  std::memcpy(out, tmp, (size_t)n + 1);
  return out;
}

class String {
 public:
  String() = default;
  String(const char *s) : s_(s) {}
  String(const std::string &s) : s_(s) {}
  void trim() {
    const char *ws = " \t\r\n";
    size_t a = s_.find_first_not_of(ws);
    if (a == std::string::npos) { s_.clear(); return; }
    s_ = s_.substr(a, s_.find_last_not_of(ws) - a + 1);
  }
  const char *c_str() const { return s_.c_str(); }
  unsigned int length() const { return (unsigned int)s_.size(); }
  bool operator==(const char *o) const { return s_ == o; }

 private:
  std::string s_;
};

class HardwareSerial {
 public:
  void begin(unsigned long) {}
  void setTimeout(unsigned long) {}
  int available() { return sim::serial_waiting() ? 1 : 0; }
  String readStringUntil(char) { return String(sim::next_serial_line()); }
  void print(const char *s) { std::fputs(s, stdout); }
  void print(const String &s) { print(s.c_str()); }
  void print(char c) { std::fputc(c, stdout); }
  void print(double v, int digits = 2) { std::printf("%.*f", digits, v); }
  void println(const char *s) { print(s); std::fputs("\n", stdout); }
  void println(double v, int digits = 2) { print(v, digits); std::fputs("\n", stdout); }
};

extern HardwareSerial Serial;

#pragma once
#include <cstdint>
struct Host {
  int version;
  void* window;
  int (*reg)(const char*, void*);
  void* (*get)(const char*);
};
struct Context {
  virtual ~Context() = default;
  virtual void line(const char*, ...) = 0;
  virtual int read(char*, int) = 0;
  virtual int64_t size() = 0;
  virtual int flags() = 0;
  virtual void setFlags(int) = 0;
};
struct Config {
  bool (*parse)(const char*, Context*, bool, Config*);
  void (*save)(Context*, bool, Config*);
  void (*begin)(bool, Config*);
  void* data;
};

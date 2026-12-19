// Isolated arm64 experiment. Run gmem[] assignments in REAPER's own
// EEL interpreter. Never guess block layout or write raw shared pointers.
#include "../host.hpp"
#include <chrono>
#include <cstdio>
#include <filesystem>
#include <fstream>
#include <string>
#include <vector>
namespace fs=std::filesystem;
static Host host;
static fs::path root;
static std::ofstream journal;
static void* (*current)();
static void* (*projects)(int,char*,int);

static bool publish(int id, const std::vector<int16_t>& pcm) {
  auto attach=reinterpret_cast<void**(*)(const char*,bool)>(host.get("eel_gmem_attach"));
  auto alloc=reinterpret_cast<void*(*)()>(host.get("NSEEL_VM_alloc"));
  auto release=reinterpret_cast<void(*)(void*)>(host.get("NSEEL_VM_free"));
  auto set=reinterpret_cast<void(*)(void*,void**)>(host.get("NSEEL_VM_SetGRAM"));
  auto reg=reinterpret_cast<double*(*)(void*,const char*)>(host.get("NSEEL_VM_regvar"));
  auto compile=reinterpret_cast<void*(*)(void*,const char*,int,int)>(host.get("NSEEL_code_compile_ex"));
  auto exec=reinterpret_cast<void(*)(void*)>(host.get("NSEEL_code_execute"));
  auto drop=reinterpret_cast<void(*)(void*)>(host.get("NSEEL_code_free"));
  if (!attach || !alloc || !release || !set || !reg || !compile || !exec || !drop) return false;
  auto memory=attach("PFTransferLab",true);
  if (!memory) return false;
  auto vm=alloc();
  if (!vm) return false;
  set(vm,memory);
  auto offset=reg(vm,"offset");
  auto sample=reg(vm,"value");
  auto code=compile(vm,"gmem[offset]=value;",0,0);
  bool ok=code && sample && offset;
  if (ok) {
    auto store=[&](int i,double v) {
      *offset=524288+id*131072+i;
      *sample=v;
      exec(code);
    };
    store(0,0);
    for (int i=0;i<96000;i++) store(i+1,pcm[i]/32768.0);
    store(0,id);
  }
  if (code) drop(code);
  release(vm);
  return ok;
}

static bool parse(const char* line, Context* ctx, bool undo, Config*) {
  std::string tag(line);
  if (tag!="<PF_TRANSFER eel" && tag!="<PF_TRANSFER cache") return false;
  char end[32]{};
  ctx->read(end,sizeof(end));
  if (undo) return true;
  auto proj=current();
  char path[4096]{};
  for(int i=0;;++i) {
    auto tab=projects(i,path,sizeof(path));
    if (!tab) return true;
    if (tab==proj) break;
  }
  auto folder=fs::path(path).parent_path();
  auto file=folder/"Media"/"tone.wav";
  if (folder.parent_path()!=root/"transfer") return true;
  int id=folder.filename().string().back()-'0';
  if (id!=1 && id!=2) return true;
  std::ifstream in(file,std::ios::binary);
  std::vector<int16_t> pcm(96000);
  in.seekg(44);
  if (!in.read(reinterpret_cast<char*>(pcm.data()),192000)) return true;
  for(int i=0;i<96000;++i)
    if (pcm[i]!=(i*73+id*977)%8192-4096) return true;
  using Clock=std::chrono::steady_clock;
  auto start=Clock::now();
  bool ok=false;
  if (tag=="<PF_TRANSFER eel") {
    ok=publish(id,pcm);
  } else {
    auto cache=root/"Data"/("pftransfer-"+std::to_string(id)+".wav");
    std::error_code ec;
    ok=fs::copy_file(file,cache,fs::copy_options::overwrite_existing,ec);
  }
  journal<<tag<<" id="<<id<<" ok="<<ok<<" us="
         <<std::chrono::duration_cast<std::chrono::microseconds>(Clock::now()-start).count()<<std::endl;
  return true;
}
// Read-only diagnostic marker, not a persistent RPP extension.
static Config config{parse,nullptr,nullptr,nullptr};
extern "C" int ReaperPluginEntry(void*,Host* h) {
  if (!h) {
    if (host.reg) host.reg("-projectconfig",&config);
    return 0;
  }
  if (h->version!=0x20e) return 0;
  root=reinterpret_cast<const char*(*)()>(h->get("GetResourcePath"))();
  if (!fs::exists(root/"PF-LAB-ONLY")) return 0;
  host=*h;
  current=reinterpret_cast<decltype(current)>(host.get("GetCurrentProjectInLoadSave"));
  projects=reinterpret_cast<decltype(projects)>(host.get("EnumProjects"));
  journal.open(root/"transfer.log",std::ios::app);
  return current && projects && host.reg("projectconfig",&config);
}

// Native test with artificial I/O only. No connection to real devices.
#include <cassert>
#include <iostream>
#include <string>
unsigned long now_ms=0;
unsigned long millis(){return now_ms;}
struct Timer{void start(){} void stop(){} int read(){return 0;}};
struct Relay{bool active=false;void on(){active=true;}void off(){active=false;}} pumpDevice,steamPump;
struct Boiler:Relay{void stop_brew(){}void start_brew(){}void set_temp(double){}} boilerController;
struct Steam:Relay{bool ready=false;bool is_ready(){return ready;}bool isAutoTuning(){return false;}} steamThermoblock;
struct Reservoir{bool empty=false,low=false;double g=1000;bool is_empty(){return empty;}bool is_almost_empty(){return low;}double weight(){return g;}} reservoir;
struct Settings{int shots=0;double temperature(){return 0;}void incShotCounter(){shots++;}} settings;
struct Lever{bool raised=false;bool up(){return raised;}bool down(){return !raised;}} brewSwitch;
struct ColorLed{enum Color{CYAN, GREEN, RED, BLUE, YELLOW, PURPLE};void color(Color){}} statusLed;
#include "dp_brew.cpp"
#include "dp_steam_process.cpp"
void record(const char* test,const char* expected,bool b,bool s,bool h){
  std::string state=std::string(brewProcess.get_state_name())+"/"+steamProcess.get_state_name();
  assert(state==expected && pumpDevice.active==b && steamPump.active==s && steamThermoblock.active==h);
  std::cout<<test<<','<<now_ms<<','<<state<<','<<b<<','<<s<<','<<h<<'\n';
}
// A state transition schedules the entry action for the next tick.
void tick(unsigned long delta=1,int steamMsg=0){now_ms+=delta;brewProcess.run();steamProcess.run(steamMsg);now_ms++;brewProcess.run();steamProcess.run();}
int main(){
  std::cout<<"event,ms,brew/steam,brewPump,steamPump,thermoblockRequest\n";
  steamProcess.init(); tick(); record("待机","idle/idle",0,0,0);
  brewSwitch.raised=true;tick();record("预浸供水","pre_infuse/idle",1,0,0);
  tick(3001);record("浸泡","infuse/idle",0,0,0);
  tick(4001);record("萃取","extract/idle",1,0,0);
  reservoir.g-=35;tick(10001);record("定时结束","finished/idle",0,0,0); assert(brewProcess.end_weight()==35);
  brewSwitch.raised=false;tick();record("复位","idle/idle",0,0,0);
  tick(1,SteamProcess::MSG_BUTTON);record("蒸汽预热","idle/heating",0,0,1);
  steamThermoblock.ready=true;tick();record("模拟到温","idle/ready",0,0,1);
  tick(1,SteamProcess::MSG_BUTTON);record("蒸汽运行","idle/steaming",0,1,1);
  reservoir.empty=true;tick();record("模拟缺水","empty/empty",0,0,0);
  reservoir.empty=false;steamThermoblock.ready=false;tick();record("恢复水量","idle/idle",0,0,0);
  tick(1,SteamProcess::MSG_BUTTON);tick(120001);record("模拟加热超时","idle/error",0,0,0);assert(steamProcess.is_error());
}

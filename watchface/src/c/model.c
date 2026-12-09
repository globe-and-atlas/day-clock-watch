#include "model.h"
Day day_clock(int h,int m,int s,int hockey) {
 int elapsed=h*3600+m*60+s, left=86400-elapsed;
 Day d={left/3600,(left%3600)/60,left%60,elapsed/(hockey?28800:21600)+1};
 return d;
}
int clock_hour(int h,int format,int system24) {return (format==2 || (format==0 && system24))?h:(h%12?h%12:12);}

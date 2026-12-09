#include <assert.h>
#include "model.h"
int main(void) {
 for(int t=0;t<86400;t++) for(int mode=0;mode<2;mode++) {
 Day d=day_clock(t/3600,(t/60)%60,t%60,mode);
 assert(d.hours*3600+d.minutes*60+d.seconds==86400-t);
 assert(d.period==t/(mode?28800:21600)+1);
 assert(d.period>=1 && d.period<=(mode?3:4));
 }
 for(int h=0;h<24;h++) {assert(clock_hour(h,2,0)==h); assert(clock_hour(h,1,1)==(h%12?h%12:12));}
 return 0;
}

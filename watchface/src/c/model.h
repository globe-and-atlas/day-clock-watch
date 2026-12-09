#pragma once
typedef struct {int hours,minutes,seconds,period;} Day;
Day day_clock(int h,int m,int s,int hockey);
int clock_hour(int hour,int format,int system24);

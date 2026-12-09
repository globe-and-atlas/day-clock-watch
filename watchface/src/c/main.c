#include <pebble.h>
#include "config.h"
#include "model.h"
static Window *window; static Layer *face;
static int width,height,sport=0,palette=0,format=0,date_format=0;
static struct tm current;
#if FIXTURE
static int fixture_hour=14,fixture_minute=23,fixture_second=17;
#endif
static GColor ink,accent;
static void rect(GContext *c,int x,int y,int w,int h,GColor color) {
 graphics_context_set_fill_color(c,color);graphics_fill_rect(c,GRect(x,y,w,h),0,GCornerNone);
}
static void text(GContext *c,const char *s,int y,int h,const char *font,GColor color) {
 graphics_context_set_text_color(c,color);graphics_draw_text(c,s,fonts_get_system_font(font),GRect(12,y,width-24,h),GTextOverflowModeTrailingEllipsis,GTextAlignmentCenter,NULL);
}
static void line(GContext *c,int y,int inset) {rect(c,inset,y,width-2*inset,1,GColorLightGray);}
static void digit(GContext *c,int n,int x,int y,int w,int h,int t) {
 static const unsigned char masks[]={63,6,91,79,102,109,125,7,127,111};
 int a=masks[n],half=h/2;
 if(a&1)rect(c,x+t,y,w-2*t,t,ink);
 if(a&2)rect(c,x+w-t,y+t,t,half-t,ink);
 if(a&4)rect(c,x+w-t,y+half+t,t,half-t,ink);
 if(a&8)rect(c,x+t,y+h-t,w-2*t,t,ink);
 if(a&16)rect(c,x,y+half+t,t,half-t,ink);
 if(a&32)rect(c,x,y+t,t,half-t,ink);
 if(a&64)rect(c,x+t,y+half,w-2*t,t,ink);
}
static void draw(Layer *l,GContext *c) {
 (void)l; bool round=PBL_IF_ROUND_ELSE(true,false); bool small_round=round && width==180; bool compact=width==144 || small_round;
 static const unsigned int inks[]={0xFFAA00,0xFFFFFF,0x00FFFF,0x55FFAA,0xFF5555,0xFFAAFF};
 static const unsigned int accents[]={0xAA0000,0xAA0000,0x0055AA,0x005500,0xAA0000,0x550055};
 #if defined(PBL_COLOR)
 ink=GColorFromHEX(inks[palette]);accent=GColorFromHEX(accents[palette]);
#else
 (void)inks;(void)accents;ink=GColorWhite;accent=GColorWhite;
#endif
 rect(c,0,0,width,height,GColorBlack);
 graphics_context_set_stroke_color(c,accent);graphics_context_set_stroke_width(c,3);
 if(round)graphics_draw_circle(c,GPoint(width/2,height/2),width/2-4);
 else graphics_draw_round_rect(c,GRect(5,5,width-10,height-10),7);
 int top=small_round?10:compact?3:(round?15:7);
 const char *heading=compact?FONT_KEY_GOTHIC_18_BOLD:FONT_KEY_GOTHIC_24_BOLD;
 text(c,"DAY CLOCK",top,compact?22:28,heading,GColorWhite);
 line(c,top+(compact?23:32),round?50:(compact?12:16));
 Day d=day_clock(current.tm_hour,current.tm_min,current.tm_sec,sport);
 char label[24];snprintf(label,sizeof(label),sport?"PERIOD %d":"QUARTER %d",d.period);
 text(c,label,top+(compact?24:34),25,heading,GColorWhite);
 int count=sport?3:4,cell=compact?27:(round?39:36),gap=compact?4:5,start=(width-(count*cell+(count-1)*gap))/2;
 int row=top+(compact?48:65);
 int tab_h=compact?20:23;
 for(int i=0;i<count;i++) {
  GRect b=GRect(start+i*(cell+gap),row,cell,tab_h);
  if(i+1==d.period){graphics_context_set_fill_color(c,accent);graphics_fill_rect(c,b,3,GCornersAll);}
  graphics_context_set_stroke_width(c,1);graphics_context_set_stroke_color(c,GColorLightGray);graphics_draw_round_rect(c,b,3);
  char p[4];snprintf(p,sizeof(p),"%c%d",sport?'P':'Q',i+1);
  graphics_context_set_text_color(c,PBL_IF_COLOR_ELSE(GColorWhite,i+1==d.period?GColorBlack:GColorWhite));graphics_draw_text(c,p,fonts_get_system_font(FONT_KEY_GOTHIC_18_BOLD),GRect(b.origin.x,row-1,cell,24),GTextOverflowModeTrailingEllipsis,GTextAlignmentCenter,NULL);
 }
 line(c,row+(compact?24:29),round?26:(compact?12:16));
 int y=row+(compact?29:34),w=compact?25:(round?40:34),h=compact?30:(round?52:44),g=compact?3:5,colon=compact?8:12,total=4*w+2*g+colon+2*g;
 int x=(width-total)/2,t=compact?3:5;
 digit(c,d.hours/10,x,y,w,h,t);digit(c,d.hours%10,x+w+g,y,w,h,t);
 int cx=x+2*w+2*g;rect(c,cx+(compact?2:3),y+(compact?7:13),compact?3:5,compact?3:5,ink);rect(c,cx+(compact?2:3),y+h-(compact?10:17),compact?3:5,compact?3:5,ink);
 int mx=cx+colon+g;digit(c,d.minutes/10,mx,y,w,h,t);digit(c,d.minutes%10,mx+w+g,y,w,h,t);
 char sec[16];snprintf(sec,sizeof(sec),"%02d SEC",d.seconds);
 text(c,sec,y+h+(compact?-1:1),compact?22:28,heading,GColorWhite);
 int rule=y+h+(compact?19:31);line(c,rule,round?49:16);
 bool use24=format==2 || (format==0 && clock_is_24h_style());
 char clock[20];snprintf(clock,sizeof(clock),use24?"%02d:%02d":"%d:%02d %s",clock_hour(current.tm_hour,format,clock_is_24h_style()),current.tm_min,current.tm_hour>=12?"PM":"AM");
 text(c,clock,rule+(compact?-1:1),compact?22:26,heading,GColorWhite);
 if(date_format) {
  char date[24];strftime(date,sizeof(date),date_format==1?"%Y-%m-%d":date_format==2?"%m/%d/%Y":"%d/%m/%Y",&current);
  text(c,date,rule+(compact?16:25),20,FONT_KEY_GOTHIC_14,GColorLightGray);
 }
}
static void tick(struct tm *now,TimeUnits units) {
 (void)units;current=*now;
#if FIXTURE
 current.tm_hour=fixture_hour;current.tm_min=fixture_minute;current.tm_sec=fixture_second;current.tm_year=126;current.tm_mon=10;current.tm_mday=20;
#endif
 layer_mark_dirty(face);
}
static void setting(DictionaryIterator *it,int key,int max,int *v) {
 Tuple *t=dict_find(it,key);if(t && (t->type==TUPLE_INT || t->type==TUPLE_UINT)) {int n=t->length==1?(t->type==TUPLE_INT?t->value->int8:t->value->uint8):t->length==2?(t->type==TUPLE_INT?t->value->int16:t->value->uint16):t->value->int32;if(n>=0 && n<=max){*v=n;persist_write_int(key,n);}}
}
static void inbox(DictionaryIterator *it,void *ctx) {
 (void)ctx;setting(it,MESSAGE_KEY_TimeFormat,2,&format);setting(it,MESSAGE_KEY_DateFormat,3,&date_format);setting(it,MESSAGE_KEY_Palette,5,&palette);setting(it,MESSAGE_KEY_Sport,1,&sport);
#if FIXTURE
 Tuple *t=dict_find(it,11000);if(t)fixture_hour=t->value->int32;
 t=dict_find(it,11001);if(t)fixture_minute=t->value->int32;
 t=dict_find(it,11002);if(t)fixture_second=t->value->int32;
#endif
 time_t now=time(NULL);tick(localtime(&now),0);
}
static void restore(int key,int max,int *v){if(persist_exists(key)){int n=persist_read_int(key);if(n>=0 && n<=max)*v=n;}}
static void init(void) {
 restore(MESSAGE_KEY_TimeFormat,2,&format);restore(MESSAGE_KEY_DateFormat,3,&date_format);restore(MESSAGE_KEY_Palette,5,&palette);restore(MESSAGE_KEY_Sport,1,&sport);
 window=window_create();Layer *root=window_get_root_layer(window);GRect b=layer_get_bounds(root);width=b.size.w;height=b.size.h;
 face=layer_create(b);layer_set_update_proc(face,draw);layer_add_child(root,face);window_stack_push(window,true);
 app_message_register_inbox_received(inbox);app_message_open(256,64);time_t now=time(NULL);tick(localtime(&now),0);tick_timer_service_subscribe(SECOND_UNIT,tick);
}
static void deinit(void){tick_timer_service_unsubscribe();app_message_deregister_callbacks();layer_destroy(face);window_destroy(window);}
int main(void){init();app_event_loop();deinit();}

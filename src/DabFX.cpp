// DAB FX • 128 x 64 • ATmega32U4 at 16 MHz
#include <Arduboy2.h>
#include <avr/interrupt.h>
#include <util/atomic.h>
#include "assets.h"
#include "lite.h"

Arduboy2 ard;
uint8_t *const screen=ard.getBuffer();
bool hwb,hasFX;
uint32_t startByte;

// Keep the cartridge page relocatable. The FX loader places RETI and
// a big-endian page number in the unused fifth interrupt vector.
// The standard PD1 opcodes identify an FX program to external tools.
// Keep the secondary board path distinct for scanners that prioritize Mini.
inline uint8_t readPortE() {
  uint8_t v=PORTE;
  asm volatile("" : "+r"(v));
  return v;
}
inline void deselect() {
  if(hwb) PORTE = readPortE() | _BV(PE2);
  else PORTD |= _BV(PD1);
}
inline void selectChip() {
  if(hwb) PORTE = readPortE() & ~_BV(PE2);
  else PORTD &= ~_BV(PD1);
}
static inline uint8_t exchange(uint8_t v) {
  SPDR=v;
  asm volatile("nop");
  while(!(SPSR&_BV(SPIF))) {}
  return SPDR;
}
void readFlash(uint32_t addr,uint8_t *out,uint16_t n) {
  addr+=startByte;
  selectChip();
  exchange(3);
  exchange(addr>>16);
  exchange(addr>>8);
  exchange(addr);
  while(n--) *out++=exchange(0);
  deselect();
}
bool beginFlash() {
  // HWB bootloaders leave PE2 configured as their flash select.
  hwb=(DDRE&_BV(PE2)) && !(DDRD&_BV(PD1));
  deselect();
  if(hwb) DDRE |= _BV(PE2); else DDRD |= _BV(PD1);
  uint16_t page=DATA_PAGE;
  if(pgm_read_word_near(0x14)==0x9518)
    page=(uint16_t(pgm_read_byte_near(0x16))<<8)|pgm_read_byte_near(0x17);
  startByte=uint32_t(page)<<8;
  selectChip();
  exchange(0xab);
  deselect();
  delayMicroseconds(10);
  uint8_t tag[8];
  readFlash(TAG_OFFSET,tag,sizeof(tag));
  return !memcmp_P(tag,PSTR("DABFX-01"),8);
}
void show() {
  CS_PORT &= ~_BV(CS_BIT);
  ard.display();
  CS_PORT |= _BV(CS_BIT);
}

// Timer 4 supplies complementary PWM to the piezo. The sample clock is
// also the master animation clock. The ISR never touches the SPI bus.
constexpr uint8_t BLOCK=200;
constexpr uint8_t SPEAKER_MASK=_BV(PC6)|_BV(PC7);
uint8_t blocks[2][BLOCK];
volatile uint8_t bank=0,sampleNo=0;
volatile bool quiet=false,probe=false;
volatile uint8_t probeTicks=0;
bool slow=false;
ISR(TIMER3_COMPA_vect) {
  uint8_t i=sampleNo;
  if(probe) {
    // Switch polarity every three samples (about 2 kHz). No Timer 4 or PCM.
    if(++probeTicks==3) {
      probeTicks=0;
      PORTC^=SPEAKER_MASK;
    }
  } else {
    TC4H=0;
    OCR4A=quiet?128:blocks[bank][i];
  }
  if(++i==BLOCK) { bank^=1; i=0; }
  sampleNo=i;
}
// Call with interrupts masked. TCCR4C[7:4] are writable shadows of
// TCCR4A[7:4] on the 32U4. Select complementary OC4A *after* clearing C.
void speakerPWM() {
  TCCR4B=0;
  TCCR4A=0;
  TCCR4C=0;
  TCCR4D=0;
  TCCR4E=0;
  TC4H=0; OCR4C=255;
  TC4H=0; OCR4A=128;
  TC4H=0; TCNT4=0;
  TCCR4A=_BV(COM4A0)|_BV(PWM4A);
  TCCR4B=_BV(CS40);
}
void speakerProbe(bool on) {
  if(on==probe) return;
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
    if(on) {
      PORTC=(PORTC&~SPEAKER_MASK)|_BV(PC6);
      TCCR4A=0;
      TCCR4B=0;
      probeTicks=0;
    } else {
      PORTC&=~SPEAKER_MASK;
      speakerPWM();
    }
    probe=on;
  }
}
void setSpeed(bool half) {
  if(half==slow) return;
  slow=half;
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
    TCNT3=0;
    OCR3A=half?2666:1332;
  }
}
void playClock() {
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE) {
    speakerPWM();
    TCCR3B=TCCR3A=0;
    TCNT3=0; OCR3A=1332;
    TIFR3=_BV(OCF3A);
    TIMSK3=_BV(OCIE3A);
    TCCR3B=_BV(WGM32)|_BV(CS30);
  }
}
void fillSound(uint8_t b,uint16_t frame) {
  if(hasFX) readFlash(MUSIC_OFFSET+uint32_t(frame)*BLOCK,blocks[b],BLOCK);
  else {
    uint8_t j=frame%60;
    if(j<3 || (j>=30 && j<33))memcpy_P(blocks[b],cue+uint16_t(j>=30?j-27:j)*BLOCK,BLOCK);
    else memset(blocks[b],128,BLOCK);
  }
}

// Left and right are encoded as 1 and 2, at eighth note resolution.
// Each row is two bars. The second half adds syncopation and doubles.
const uint8_t chart[] PROGMEM={
  1,0,0,0,2,0,0,0,1,0,0,0,2,0,0,0,
  1,0,2,0,1,0,0,0,2,0,1,0,2,0,0,0,
  1,0,1,0,2,0,2,0,1,0,2,0,1,0,0,0,
  2,0,2,0,1,0,1,0,2,0,1,0,2,1,0,0,
  1,0,2,0,1,2,0,0,2,0,1,0,2,1,0,0,
  1,0,1,2,0,0,2,0,2,0,2,1,0,0,1,0,
  2,0,1,0,2,1,2,0,1,0,2,0,1,2,1,0,
  1,0,2,0,1,2,0,0,2,1,2,0,1,0,0,0
};
constexpr uint8_t N=sizeof(chart);
constexpr int16_t INTRO=120, END=INTRO+N*15;
uint8_t note(uint8_t i){return i<N?pgm_read_byte(chart+i):0;}
uint8_t btn, prev;
enum Scene:uint8_t {TITLE, PLAY, JAM, SCORE};
Scene mode=TITLE;
uint16_t age=0, song=0,score=0,best=0;
uint8_t nextNote,combo,chain,perfect,hits,possible;
uint8_t anim=30, variant=0, dir=0, verdict=0,flash=0,toast=0;
bool frozen=false, speedNotice=false;
uint16_t film=0;
uint8_t chosenDir() {
  uint8_t lr=btn&(LEFT_BUTTON|RIGHT_BUTTON);
  return lr==LEFT_BUTTON?1:lr==RIGHT_BUTTON?2:0;
}
void enter(Scene m) {
  mode=m;age=0;film=0;anim=30;flash=toast=variant=0;frozen=false;
  setSpeed(false);
  if(m==PLAY) score=nextNote=perfect=hits=combo=chain=0;
  if(m==JAM) variant=4;
  if(m==SCORE && score>best)best=score;
  song=0;
}
void startDab(uint8_t d) {
  dir=d;anim=0;
  if(mode==JAM) {variant=(variant+1)%5;}
  else {
    static const uint8_t steps[] PROGMEM={0,0,3,1,0,4,2,3,4,0,2,1};
    variant=pgm_read_byte(steps+hits%12);
  }
}
void judge(uint8_t rating) {
  verdict=rating;
  flash=15;
  if(!rating)combo=0;
  else {
    ++combo;
    if(combo>chain)chain=combo;
    ++hits;
    if(rating==2)++perfect;
    score+=rating==2?100:60;
  }
  do {++nextNote;} while(nextNote<N && !note(nextNote));
}
void updatePlay() {
  if(age>=END){enter(SCORE);return;}
  uint8_t d=chosenDir();
  if(nextNote<N) {
    int16_t late=int16_t(age)-INTRO-int16_t(nextNote)*15;
    if(late>7) {
      judge(0);
      if(nextNote>=N)return;
      late=int16_t(age)-INTRO-int16_t(nextNote)*15;
    }
    if(d && late>=-7) {
      bool ok=d==note(nextNote);
      startDab(d);
      judge(!ok?0:(abs(late)<=3?2:1));
    }
  }
}
void input() {
  uint8_t now=ard.buttonsState();
  btn=now&~prev;prev=now;
  if(anim<30 && !frozen)++anim;
  if(flash)--flash;
  if(toast)--toast;
  if(btn&DOWN_BUTTON){
    ard.audio.toggle();speedNotice=false;
    toast=40;
  }
  if(mode==TITLE){
    if(btn&A_BUTTON)enter(PLAY);
    else if(btn&B_BUTTON)enter(JAM);
  }
  else if(btn&B_BUTTON) enter(TITLE);
  else if(mode==SCORE) {
    if(btn&A_BUTTON)enter(PLAY);
  }
  else if(mode==JAM) {
    if(btn&A_BUTTON) {setSpeed(!slow);speedNotice=true;toast=28;}
    if(btn&UP_BUTTON) {frozen=!frozen;toast=0;}
    uint8_t d=chosenDir();
    if(frozen && d) {
      if(anim<30)anim=(anim+(d==2?1:29))%30;
      else {
        film=(film+(d==2?1:959))%960;
        song=film;
      }
    }
    else if(d) startDab(d);

  } else updatePlay();
  quiet=frozen;
  speakerProbe(mode==TITLE && (now&UP_BUTTON) && ard.audio.enabled());
}
// Page operations keep the scoreboard, overlay and lane cheap on an 8-bit CPU.
// Coordinates passed to these routines are fully on screen.
void rect(uint8_t x,uint8_t y,uint8_t w,uint8_t h,uint8_t c) {
  while(h) {
    uint8_t shift=y&7,n=8-shift;
    if(n>h)n=h;
    uint8_t mask=((1u<<n)-1)<<shift;
    uint8_t* dst=screen+(y>>3)*128+x;
    if(mask==255)memset(dst,c?255:0,w);
    else if(c)for(uint8_t i=0;i<w;i++)dst[i]|=mask;
    else for(uint8_t i=0;i<w;i++)dst[i]&=~mask;
    y+=n;h-=n;
  }
}
void letter(uint8_t x,uint8_t y,uint8_t ch,uint8_t c=WHITE) {
  const uint8_t* src=Arduboy2::font5x7+ch*5;
  uint8_t* dst=screen+(y>>3)*128+x;
  uint8_t sh=y&7;
  for(uint8_t i=0;i<5;++i) {
    uint16_t col=uint16_t(pgm_read_byte(src++))<<sh;
    if(c){
      *dst|=uint8_t(col);
      if(y<56)dst[128]|=uint8_t(col>>8);
    } else {
      *dst&=~uint8_t(col);
      if(y<56)dst[128]&=~uint8_t(col>>8);
    }
    ++dst;
  }
}
void lettering(uint8_t x,uint8_t y,const __FlashStringHelper* s,uint8_t color=WHITE){
  PGM_P str=(PGM_P)s;
  while(uint8_t ch=pgm_read_byte(str++)) {
    letter(x,y,ch,color);x+=6;
  }
}
void value(uint8_t x,uint8_t y,uint16_t v,uint8_t places){
  x+=6*(places-1);
  while(places--) {letter(x,y,'0'+v%10);v/=10;x-=6;}
}
void key(uint8_t x,uint8_t y,char c,const __FlashStringHelper* word){
  ard.fillRoundRect(x,y,11,10,2,WHITE);
  letter(x+3,y+1,c,BLACK);
  lettering(x+15,y+1,word);
}
void banner(uint8_t y,const __FlashStringHelper* msg,uint8_t l){
  int x=64-l*3;
  rect(x-4,y-2,l*6+7,11,BLACK);
  lettering(x,y,msg);
}
void arrow(int x,uint8_t direction,uint8_t col,uint8_t y=57) {
  int s=direction==2?1:-1;
  for(int i=-4;i<=4;++i) {
    int half=(i<=-1?1:4-i);
    ard.drawFastVLine(x+i*s,y-half,2*half+1,col);
  }
}
void track(){
  // The fixed open gate stays visible even as a note crosses its edges.
  rect(0,50,128,14,BLACK);
  int16_t beat=int16_t(age)-INTRO;
  int16_t shift=(age%30);
  for(int i=20-shift;i<128;i+=30) {
    if(i<0)continue;
    ard.drawFastHLine(i-1,51,3,WHITE);ard.drawPixel(i,63,WHITE);
  }
  bool lit=flash>=10 && verdict;
  if(lit)rect(13,51,15,13,WHITE);
  ard.drawFastHLine(13,51,15,WHITE);
  ard.drawFastHLine(13,63,15,WHITE);
  for(uint8_t x=13;x<=27;x+=14) {
    ard.drawFastVLine(x,51,4,WHITE);ard.drawFastVLine(x,60,4,WHITE);
  }
  if(lit)arrow(20,dir,BLACK);
  else if(flash>=10 && !verdict) {
    ard.drawLine(17,54,23,60,WHITE);ard.drawLine(17,60,23,54,WHITE);
  }
  for(uint8_t i=nextNote;i<N;++i){
    int16_t x=20+15*int16_t(i)-beat;
    if(x>132)break;
    if(note(i))arrow(x,note(i),WHITE);
  }
  if(age<85){
    rect(28,12,72,26,BLACK);
    lettering(35,16,F("TAP "));arrow(64,1,WHITE,19);lettering(72,16,F("OR"));arrow(89,2,WHITE,19);
    lettering(35,27,F("IN THE BOX"));
  } else if(age<110)banner(18,F("GO!"),3);
}
void hud() {
  rect(0,0,33,10,BLACK);
  rect(102,0,26,10,BLACK);
  value(2,1,score,4);
  lettering(107,1,F("x"));
  value(113,1,combo,2);
  if(flash>0) {
    int y=16+(flash>11?flash-11:0);
    rect(0,y-2,31,11,BLACK);
    if(verdict==2)lettering(1,y,F("ACE!"));
    else if(verdict==1)lettering(1,y,F("GOOD"));
    else lettering(1,y,F("MISS"));
  }
  track();
}
void result(){
  rect(0,0,60,64,BLACK);
  uint8_t pct=uint32_t(score)*100/(possible*100);
  rect(1,0,56,10,WHITE);
  if(pct==100)lettering(9,1,F("PERFECT"),BLACK);
  else if(hits==possible)lettering(3,1,F("FULL DAB!"),BLACK);
  else if(pct>=80)lettering(6,1,F("ON FIRE!"),BLACK);
  else lettering(9,1,F("RESULTS"),BLACK);
  lettering(2,13,F("PTS"));value(32,13,score,4);
  lettering(2,22,F("BEST"));value(32,22,best,4);
  lettering(2,31,F("HIT"));value(26,31,hits,2);lettering(38,31,F("/"));value(44,31,possible,2);
  lettering(2,40,F("CHAIN"));value(44,40,chain,2);
  ard.drawFastHLine(2,50,54,WHITE);
  lettering(2,54,F("A"));lettering(14,54,F("RETRY"));
}
uint16_t picture(){
  uint16_t i=variant*30+anim+(dir==2?150:0);
  if(mode==JAM)return anim<30 ? LIVE_FRAME+i : SHOW_FRAME+film;
  if(mode==PLAY)return anim<30 ? HITS_FRAME+i : IDLE_FRAME+age%60;
  return MENU_FRAME+age%240;
}
// A backup for front-ends that load the HEX but skip the data file.
// Mirror one half of a 1-bit stage and XOR a sparse sprite over it.
void compact() {
  bool menu=mode==TITLE||mode==SCORE;
  uint16_t phase=(mode==JAM?film:age)+16;
  uint8_t step=phase%60/4, clip=(phase/60)%5;
  bool flip=(phase/60)&1;
  if(!menu && anim<30) {
    clip=variant;
    flip=dir==1;
    step=anim/2;
  } else if(mode==PLAY) {
    step=0;
    flip=false;
  }
  uint8_t row=mode==PLAY?0:1;
  uint8_t x=menu?62:32;
  if(menu) {
    ard.clear();
    for(uint8_t r=0;r<5;r++)memcpy_P(screen+128*r,wordmark+60*r,60);
    for(uint8_t r=0;r<7;r++)memcpy_P(screen+128*(r+1)+62,skyline+128*r+32,66);
  } else {
    memset(screen,0,128);
    memcpy_P(screen+128*row,skyline,896);
  }
  const uint8_t* src=animData+pgm_read_word(indices+clip*15+step);
  uint16_t offset=0;
  while(uint8_t n=pgm_read_byte(src++)) {
    if(n<128) {offset+=n;continue;}
    n-=127;
    do {
      uint8_t col=offset&63;
      if(flip)col=63-col;
      screen[(row+(offset>>6))*128+x+col]^=pgm_read_byte(src++);
      ++offset;
    }while(--n);
  }
}
void render() {
  if(hasFX) readFlash(uint32_t(picture())*1024,screen,1024);
  else compact();
  if(mode==TITLE) {
    key(10,40,'A',F("PLAY")); key(10,52,'B',F("JAM"));
  }
  else if(mode==PLAY) hud();
  else if(mode==SCORE)result();
  else if(mode==JAM){
    if(frozen) {
      rect(0,0,32,11,BLACK);
      lettering(1,1,F("PAUSE"));
      rect(102,0,26,11,BLACK);
      lettering(104,1,F("<  >"));
    }
    else if(age<106 && !toast && anim==30 && !slow){
      rect(0,0,29,20,BLACK);rect(99,0,29,20,BLACK);
      if(age<53) {
        lettering(10,1,F("A"));lettering(2,11,F("SLOW"));
        lettering(111,1,F("B"));lettering(102,11,F("BACK"));
      } else {
        lettering(5,1,F("L/R"));lettering(5,11,F("DAB"));
        lettering(107,1,F("UP"));lettering(102,11,F("STOP"));
      }
    }
    else if(slow) {
      rect(0,0,14,9,BLACK);
      ard.drawFastVLine(3,2,5,WHITE);
      ard.drawFastVLine(5,2,5,WHITE);
      ard.fillTriangle(8,2,8,6,11,4,WHITE);
    }
  }
  if(probe) banner(5,F("GPIO TEST"),9);
  else if(toast) {
    if(speedNotice) {
      if(slow)banner(5,F("HALF SPEED"),10);
      else banner(5,F("NORMAL"),6);
    }
    else if(ard.audio.enabled())banner(5,F("SOUND ON"),8);
    else banner(5,F("SOUND OFF"),9);
  }
}
void setup() {
  ard.boot();
  ard.flashlight();
  ard.audio.begin();
  ard.setTextWrap(false);
  CS_PORT|=_BV(CS_BIT);
  hasFX=beginFlash();
  for(uint8_t n=0;n<N;++n)if(note(n))++possible;
  fillSound(0,0);fillSound(1,1);
  render();
  show();
  playClock();
}
void loop() {
  static uint8_t last=0;
  if(bank==last) {ard.idle();return;}
  last=bank;
  if(++age>=60000) age=(mode==JAM?240:0);
  if(!frozen) {
    if(++song==960)song=0;
    if(++film==960)film=0;
  }
  input();
  // Restart at the first downbeat on the following block.
  if(!age) song=959;
  fillSound(last^1,song==959?0:song+1);
  render();
  show();
}

"""Capture and verify real native emulator frames with isolated flash and ports."""
import argparse
import bz2
from datetime import datetime, timezone
import json
from pathlib import Path
import socket
import subprocess
import time
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
SDK=Path.home()/'Library/Application Support/Pebble SDK/SDKs/4.33.1'
OUT=ROOT/'.tmp/native'
PACKAGE=json.loads((ROOT/'watchface/package.json').read_text())
UUID=PACKAGE['pebble']['uuid']
WEATHER=PACKAGE['pebble']['displayName']=='Day Drive'

def run(command):
 result=subprocess.run(command,capture_output=True,text=True,timeout=100)
 with (OUT/'commands.log').open('a') as log:log.write(result.stdout+result.stderr)
 if result.returncode:raise RuntimeError('Native command failed; see '+str(OUT/'commands.log'))
 return result.stdout

def port():
 with socket.socket() as sock:
  sock.bind(('127.0.0.1',0))
  return sock.getsockname()[1]

def capture_platform(platform,size):
 firmware=SDK/'sdk-core/pebble'/platform/'qemu'
 flash=OUT/f'{platform}-flash.bin'
 with bz2.open(firmware/'qemu_spi_flash.bin.bz2','rb') as source:flash.write_bytes(source.read())
 serial,console,monitor=port(),port(),port()
 machine={'diorite':'pebble-silk-bb','basalt':'pebble-snowy-bb'}.get(platform,'pebble-'+platform)
 flash_args=['-mtdblock',str(flash)] if platform=='diorite' else ['-drive',f'if=none,id=spi-flash,format=raw,file={flash}'] if platform=='basalt' else ['-drive',f'if=mtd,format=raw,file={flash}']
 command=[str(SDK/'toolchain/bin/qemu-pebble'),'-rtc','base=localtime','-serial','null',
  '-serial',f'tcp::{serial},server=on,wait=off','-serial',f'tcp::{console},server=on,wait=off',
  '-monitor',f'tcp::{monitor},server=on,wait=off','-kernel',str(firmware/'qemu_micro_flash.bin'),
  '-machine',machine,'-cpu','cortex-m33' if platform in ('emery','gabbro') else 'cortex-m4',*flash_args,
  '-audio','driver=none,id=audio0','-display','none']
 base=['--qemu',f'localhost:{serial}','--platform',platform]
 def send(values):
  run(['pebble','send-app-message',*base,'--app-uuid',UUID,'--int',*[f'{key}={value}' for key,value in values.items()]])
  time.sleep(.25)
 def screenshot(name):
  path=OUT/f'{platform}-{name}.png'
  run(['pebble','screenshot',*base,'--no-open','--no-correction',str(path)])
  with Image.open(path) as shot:
   assert shot.size==size
   return shot.convert('RGB')
 with (OUT/f'{platform}-qemu.log').open('wb') as log:
  process=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT)
  try:
   deadline=time.monotonic()+30
   while True:
    if process.poll() is not None:raise RuntimeError('QEMU exited')
    try:
     with socket.create_connection(('127.0.0.1',serial),timeout=.2):break
    except OSError:
     if time.monotonic()>deadline:raise TimeoutError('QEMU serial unavailable')
     time.sleep(.2)
   time.sleep(2)  # Legacy serial socket opens before firmware protocol is ready.
   install=['pebble','install',*base,str(ROOT/'.tmp/fixture.pbw')]
   run(install)
   time.sleep(2)
   send({10000:2,10001:1,10002:0,10003:0,11000:14,11001:23,11002:17})
   screenshot('quarters')
   for second in ([] if platform in ('diorite','flint','basalt') else range(17,23)):
    send({11002:second})
    screenshot(f'countdown-{second}')
   send({11002:17})
   send({10003:1,10002:1})
   screenshot('hockey')
   for palette in range(6):
    send({10002:palette})
    screenshot(f'palette-{palette}')
   for date in range(4):
    send({10001:date})
    screenshot(f'date-{date}')
   send({10000:1})
   screenshot('12h')
   send({10000:2})
   screenshot('24h')
   for hour,minute,second,name in ((0,0,0,'midnight'),(23,59,59,'last-second'),(6,0,0,'q2'),(8,0,0,'p2')):
    send({11000:hour,11001:minute,11002:second,10003:1 if name=='p2' else 0})
    screenshot(name)
   send({10000:1,10001:1,10002:3,10003:1,11000:14,11001:23,11002:17})
   before=screenshot('saved')
   run(install)
   time.sleep(1)
   send({11000:14,11001:23,11002:17})
   after=screenshot('restored')
   assert before.tobytes()==after.tobytes(),(platform,'persistence changed pixels')
   return {'platform':platform,'native_size':size,'settings_persist':True}

  finally:
   process.terminate()
   process.wait(timeout=12)

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--compact',action='store_true');args=parser.parse_args()
 OUT.mkdir(exist_ok=True)
 checks=[]
 targets=(('diorite',(144,168)),('flint',(144,168)),('basalt',(144,168))) if args.compact else (('emery',(200,228)),('gabbro',(260,260)))
 for platform,size in targets:
  checks.append(capture_platform(platform,size))
  print(checks[-1],flush=True)
 (OUT/('compact-verification.json' if args.compact else 'verification.json')).write_text(json.dumps(checks,indent=2)+'\n')
if __name__=='__main__':main()

"""Append native compact galleries while preserving the existing animated galleries."""
import argparse
from contextlib import ExitStack
import io
import json
from pathlib import Path
import shutil
import time
import zipfile
import requests
from PIL import Image
from publish_store import ROOT,API,account_mapping,PublishCommand,fetch,save,sha
STATE=ROOT/'.tmp/compact-release'
ARCHIVE=ROOT/'release/0.1.0'
PLATFORMS=['emery','gabbro','diorite','flint','basalt']

def validate():
 package=json.loads((ROOT/'watchface/package.json').read_text())
 report=json.loads((ROOT/'.tmp/production.json').read_text())
 pbw=Path(report['path'])
 assert package['version']=='0.2.0' and not report['fixture']
 assert sha(pbw.read_bytes())==report['sha256']
 with zipfile.ZipFile(pbw) as z:
  info=json.loads(z.read('appinfo.json'))
  assert info['uuid']==package['pebble']['uuid'] and info['versionLabel']=='0.2.0'
  assert info['targetPlatforms']==PLATFORMS
  for platform in PLATFORMS:assert len(z.read(platform+'/pebble-app.bin'))>100
 verification=json.loads((ROOT/'.tmp/native/compact-verification.json').read_text())
 assert [v['platform'] for v in verification]==PLATFORMS[2:]
 assert all(v['settings_persist'] and v['native_size']==[144,168] for v in verification)
 return pbw,report,package

def prepare():
 pbw,report,package=validate()
 ARCHIVE.mkdir(exist_ok=True)
 for name in ('store-release.json','public-proof.json'):
  destination=ARCHIVE/name
  if not destination.exists():shutil.copy2(ROOT/'release'/name,destination)
 baseline=json.loads((ARCHIVE/'public-proof.json').read_text())
 assert baseline['version']=='0.1.0' and baseline['public_verified']
 for record in baseline['matched_assets']:
  assert sha(fetch(record['url']))==record['sha256']
 assets=[]
 for platform in PLATFORMS[2:]:
  for i,mode in enumerate(('quarters','hockey','12h'),1):
   source=ROOT/f'.tmp/native/{platform}-{mode}.png'
   with Image.open(source) as image:assert image.size==(144,168)
   target=ROOT/f'media/store/{platform}_{i:02d}_{mode}.png'
   shutil.copy2(source,target)
   assets.append({'path':str(target),'platform':platform,'sha256':sha(target.read_bytes())})
 save(STATE/'plan.json',{'app_id':baseline['app_id'],'version':'0.2.0','uuid':package['pebble']['uuid'],'sha256':report['sha256'],'pbw':str(pbw),'assets':assets})
 print('Prepared nine native screenshots; ten existing assets verified.')

def publish():
 pbw,report,package=validate()
 plan=json.loads((STATE/'plan.json').read_text())
 receipt=ROOT/'release/store-release.json'
 if json.loads(receipt.read_text())['version']=='0.2.0':print('Existing receipt; skipping POST.');return
 guard=STATE/'inflight.json'
 if guard.exists():raise RuntimeError('Prior POST ambiguous. Reconcile before repeating.')
 assert sha(pbw.read_bytes())==plan['sha256']
 for asset in plan['assets']:assert sha(Path(asset['path']).read_bytes())==asset['sha256']
 token,mapping=account_mapping()
 assert PublishCommand._lookup_app_id_case_insensitive(mapping,plan['uuid'])==plan['app_id']
 data={'version':'0.2.0','isPublished':'true','replaceScreenshots':'false','releaseNotes':(ROOT/'media/release-notes.txt').read_text()}
 save(guard,{'app_id':plan['app_id'],'version':'0.2.0','started_at':time.time()})
 with ExitStack() as stack:
  paths=[('pbwFile',pbw)]+[('screenshots_'+v['platform'],Path(v['path'])) for v in plan['assets']]
  files=[(key,(path.name,stack.enter_context(path.open('rb')),'image/png' if path.suffix=='.png' else 'application/octet-stream')) for key,path in paths]
  try:response=requests.post(API+'/api/dashboard/apps/'+plan['app_id']+'/releases',headers={'Authorization':'Bearer '+token},data=data,files=files,timeout=(15,300))
  except requests.RequestException:raise RuntimeError('Ambiguous upload; guard retained, do not repeat POST.') from None
 if not response.ok:
  save(STATE/'error.json',{'status':response.status_code,'body':response.text[:1000]});raise RuntimeError('Release upload failed; inspect guarded error.')
 payload=response.json();save(STATE/'response.json',payload)
 result={'app_id':plan['app_id'],'name':'Day Clock','version':'0.2.0','uuid':plan['uuid'],'url':'https://apps.repebble.com/'+plan['app_id'],'sha256':report['sha256'],'public_verified':False,'screenshot_results':payload.get('screenshotResults',{})}
 save(receipt,result);guard.unlink()
 assert not result['screenshot_results'].get('failed'),'Screenshot upload failed; do not repeat release POST.'
 print(result['url'])

def verify():
 pbw,report,package=validate()
 result=json.loads((ROOT/'release/store-release.json').read_text())
 plan=json.loads((STATE/'plan.json').read_text())
 baseline=json.loads((ARCHIVE/'public-proof.json').read_text())
 galleries=json.loads((STATE/'ui-gallery.json').read_text())
 download=(STATE/'ui-download.txt').read_text().strip()
 assert download.startswith(API+'/api/assets/pbw/'+result['app_id']+'/0.2.0/') and download.endswith('.pbw')
 assert sha(fetch(download))==report['sha256']
 matched=[]
 for platform in PLATFORMS:
  urls=galleries[platform]
  if platform in ('emery','gabbro'):
   assert urls==baseline['gallery_order'][platform], 'Existing gallery changed'
   expected=[v for v in baseline['matched_assets'] if v['filename'].startswith(platform+'_')]
  else:expected=[dict(v,filename=Path(v['path']).name) for v in plan['assets'] if v['platform']==platform]
  assert len(urls)==len(expected)
  for url,asset in zip(urls,expected,strict=True):
   public=fetch(url)
   public_sha=sha(public)
   if platform in ('emery','gabbro'):
    assert public_sha==asset['sha256']
   else:
    # The store adds PNG density metadata. Require exact native RGBA pixels.
    with Image.open(io.BytesIO(public)) as actual,Image.open(asset['path']) as source:
     assert actual.size==source.size==(144,168)
     assert actual.n_frames==source.n_frames==1
     assert actual.convert('RGBA').tobytes()==source.convert('RGBA').tobytes()
   matched.append({'filename':asset['filename'],'url':url,'sha256':public_sha,'source_sha256':asset['sha256'],'native_pixels_exact':True})
 proof=dict(result,public_verified=True,pbw_url=download,pbw_exact=True,gallery_order=galleries,matched_assets=matched,existing_animated_galleries_preserved=True)
 save(ROOT/'release/public-proof.json',proof);result['public_verified']=True;save(ROOT/'release/store-release.json',result)
 print('PUBLIC VERIFIED '+result['url'])

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('action',choices=['prepare','publish','verify']);args=parser.parse_args()
 {'prepare':prepare,'publish':publish,'verify':verify}[args.action]()

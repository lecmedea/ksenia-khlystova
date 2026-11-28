import json,subprocess,urllib.request,urllib.error,sys
r=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',capture_output=True,text=True,check=True)
d=dict(l.split('=',1) for l in r.stdout.splitlines() if '=' in l)
headers={'Authorization':'Bearer '+d['password'],'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
def api(path,method='GET',data=None):
 req=urllib.request.Request('https://api.github.com'+path,method=method,headers=headers,data=json.dumps(data).encode() if data is not None else None)
 with urllib.request.urlopen(req) as f: return json.load(f)
repo='lecmedea/ksenia-khlystova'
if sys.argv[1]=='create':
 try: result=api('/repos/'+repo);print('Repository exists:',result['html_url'])
 except urllib.error.HTTPError as e:
  if e.code!=404: raise
  result=api('/user/repos','POST',{'name':'ksenia-khlystova','description':'Ксения Хлыстова — Вселенная внутри тебя. Immersive botanical 3D website.','private':False,'auto_init':False});print('Created',result['html_url'])
elif sys.argv[1]=='pages':
 try: print(api('/repos/'+repo+'/pages','POST',{'source':{'branch':'main','path':'/docs'},'build_type':'legacy'})['html_url'])
 except urllib.error.HTTPError as e:
  if e.code!=409: raise
  print(api('/repos/'+repo+'/pages')['html_url'])
elif sys.argv[1]=='status':
 print(json.dumps(api('/repos/'+repo+'/pages'),ensure_ascii=False));print(json.dumps(api('/repos/'+repo+'/pages/builds/latest'),ensure_ascii=False))

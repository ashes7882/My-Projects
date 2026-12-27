# Makes the same folder of files that the Android build packs, for testing without Android: android_www.py <out>
import json,shutil,sys,os
G=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))+'/'; O=sys.argv[1]; shutil.rmtree(O,ignore_errors=True); lists=json.load(open(G+'phone/files.json'))
for d in('css','fonts','js','art3d/nim3'): shutil.copytree(G+d,O+'/'+d)
os.remove(O+'/js/story.js')
for k,v in lists.items():
    os.makedirs(O+'/art3d/'+k,exist_ok=True); [shutil.copy(G+'art3d/%s/%s.webp'%(k,n),O+'/art3d/'+k) for n in v]
for f in('phone.js','phone-start.js'): shutil.copy(G+'phone/'+f,O+'/js/')
h=open(G+'index.html').read(); a='<script src="js/data.js"></script>'; assert h.count(a)==1 and h.count('</body>')==1; open(O+'/index.html','w').write(h.replace(a,'<script src="js/phone-start.js"></script>\n'+a).replace('</body>','<script src="js/phone.js"></script>\n</body>')); print(sum(os.path.getsize(os.path.join(p,f)) for p,_,fs in os.walk(O) for f in fs)//1024,'KB')

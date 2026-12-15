import os,json,tempfile,time,requests
from google.oauth2 import service_account as sa
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload as M
B="https://aitv.hulo.site";F=os.environ.get("DRIVE_FOLDER_ID","1r25g1svHwl2ROcnza-WEHMVKWMy1L02p");U=os.environ["AITV_USERNAME"];P=os.environ.get("AITV_PASSWORD","");D="[Visite no Loja Agro.](https://collshp.com/tradicaoagronegocio)"
S=json.load(open("state.json")) if os.path.exists("state.json") else {"posted":[]}
done={x["file_id"] for x in S.get("posted",[])}
c=sa.Credentials.from_service_account_info(json.loads(os.environ["GOOGLE_SA_JSON"]),scopes=["https://www.googleapis.com/auth/drive.readonly"])
dr=build("drive","v3",credentials=c,cache_discovery=False)
fs_all=dr.files().list(q=f"'{F}' in parents and trashed=false",fields="files(id,name,mimeType)",pageSize=1000).execute().get("files",[])
print("all children:",len(fs_all))
for x in fs_all[:10]: print("child:",x["name"],"|",x["mimeType"])
q=f"'{F}' in parents and trashed=false and mimeType='video/mp4'"
fs=dr.files().list(q=q,fields="files(id,name,modifiedTime)",pageSize=1000).execute().get("files",[])
print("videos in folder:",len(fs))
print("already posted:",len(done))
fs=[x for x in fs if x["id"] not in done]
fs.sort(key=lambda x:x.get("modifiedTime",""))
print("new videos:",len(fs))
if not fs:
    S["updated_at"]=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime());json.dump(S,open("state.json","w"),indent=2);print("no new videos; nothing to do");raise SystemExit(0)
if not P:
    raise SystemExit("AITV_PASSWORD is empty; add it to GitHub secrets")
v=fs[0]
with tempfile.TemporaryDirectory() as t:
    p=os.path.join(t,os.path.basename(v["name"]));md=M(open(p,"wb"),dr.files().get_media(fileId=v["id"]));ok=False
    while not ok:_,ok=md.next_chunk()
    cc=requests.get(f"{B}/api/v1/oauth-clients/local").json()
    r=requests.post(f"{B}/api/v1/users/token",data={"client_id":cc["client_id"],"client_secret":cc["client_secret"],"grant_type":"password","username":U,"password":P,"response_type":"code"})
    print("token status:",r.status_code,r.text[:1000])
    r.raise_for_status();tok=r.json()["access_token"]
    with open(p,"rb") as fh:
        r=requests.post(f"{B}/api/v1/videos/upload",headers={"Authorization":f"Bearer {tok}"},files={"videofile":(os.path.basename(p),fh,"video/mp4")},data={"name":v["name"][:120],"description":D,"privacy":"1","commentsEnabled":"true"},timeout=600)
    r.raise_for_status();vid=r.json()["id"]
    for _ in range(30):
        v2=requests.get(f"{B}/api/v1/videos/{vid}",headers={"Authorization":f"Bearer {tok}"}).json()
        if v2.get("state")==1:break
        if v2.get("state") in (7,12):raise RuntimeError("processing failed")
        time.sleep(10)
    else:raise RuntimeError("timeout publish")
    try: requests.post(f"{B}/api/v1/videos/{vid}/comment-threads",headers={"Authorization":f"Bearer {tok}","Content-Type":"application/json"},json={"text":D}).raise_for_status()
    except Exception: pass
    S.setdefault("posted",[]).append({"file_id":v["id"],"name":v["name"],"video_id":vid})
    S["updated_at"]=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime());json.dump(S,open("state.json","w"),indent=2)
    print("posted:",v["name"],"->",vid)

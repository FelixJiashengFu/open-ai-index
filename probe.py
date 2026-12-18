import json, urllib.request, re
UA={"User-Agent":"OpenAIIndex-probe/0.1 (+https://github.com)"}
def get(u, n=3000):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=60)
        b=r.read().decode("utf-8","replace")
        print(f"\n===== {u} [{r.status}] len={len(b)} link={r.headers.get('Link','')[:200]}")
        return b
    except Exception as e:
        print(f"\n===== {u} FAIL {e}"); return ""
b=get("https://huggingface.co/api/models?sort=downloads&direction=-1&limit=3&expand[]=downloads&expand[]=likes&expand[]=tags&expand[]=pipeline_tag&expand[]=library_name&expand[]=createdAt&expand[]=lastModified&expand[]=cardData")
print(b[:2500])
b=get("https://huggingface.co/api/models?pipeline_tag=text-to-speech&sort=likes&direction=-1&limit=2")
print(b[:1500])
b=get("https://huggingface.co/api/datasets?sort=downloads&direction=-1&limit=2&expand[]=downloads&expand[]=likes&expand[]=tags&expand[]=createdAt&expand[]=lastModified&expand[]=cardData&expand[]=description")
print(b[:2500])
b=get("https://huggingface.co/api/spaces?sort=likes&direction=-1&limit=2&expand[]=likes&expand[]=tags&expand[]=sdk&expand[]=createdAt&expand[]=lastModified&expand[]=cardData")
print(b[:2500])
b=get("https://huggingface.co/api/daily_papers?limit=2")
print(b[:2500])
b=get("https://huggingface.co/api/daily_papers?date=2026-11-03&limit=2")
print(b[:600])
b=get("https://ollama.com/library?sort=popular")
i=b.find('/library/'); print(b[max(0,i-200):i+3500])
b=get("https://ollama.com/library/llama3.1")
for pat in ["Pulls","pull_count","Updated","updated"]:
    j=b.find(pat); print(pat, repr(b[max(0,j-300):j+200]))
b=get("https://www.kaggle.com/api/v1/models/list?pageSize=2&sortBy=hotness")
print(b[:2500])
b=get("https://www.kaggle.com/api/v1/models/list?pageSize=2&sortBy=downloadCount")
print(b[:600])
b=get("https://packages.ecosyste.ms/api/v1/keywords/machine-learning?per_page=2")
print(b[:2000])
b=get("https://packages.ecosyste.ms/api/v1/registries/pypi.org/packages?sort=downloads&order=desc&per_page=2&keywords=llm")
print(b[:2000])
b=get("https://gitlab.com/api/v4/projects?topic=machine-learning&order_by=star_count&per_page=2")
print(b[:1200])
b=get("https://sourceforge.net/directory/artificial-intelligence/?sort=popular")
i=b.find('/projects/'); print(b[max(0,i-500):i+2500])

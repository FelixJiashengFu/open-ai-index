import json, urllib.request, sys, time
URLS = [
 "https://huggingface.co/api/models?sort=downloads&direction=-1&limit=2&full=true",
 "https://huggingface.co/api/models?sort=likes&direction=-1&limit=2&filter=text-generation",
 "https://huggingface.co/api/datasets?sort=downloads&direction=-1&limit=2",
 "https://huggingface.co/api/spaces?sort=likes&direction=-1&limit=2",
 "https://huggingface.co/api/daily_papers?limit=2",
 "https://huggingface.co/api/papers/search?q=diffusion",
 "https://paperswithcode.com/api/v1/repositories/?page=1",
 "https://export.arxiv.org/api/query?search_query=cat:cs.LG&sortBy=submittedDate&max_results=2",
 "https://joss.theoj.org/papers/published.json?page=1",
 "https://api.openalex.org/works?per_page=1&search=machine%20learning%20library",
 "https://packages.ecosyste.ms/api/v1/keywords/llm?per_page=2",
 "https://packages.ecosyste.ms/api/v1/keywords/machine-learning?per_page=2",
 "https://packages.ecosyste.ms/api/v1/registries/pypi.org/packages?sort=downloads&order=desc&per_page=2",
 "https://pypi.org/pypi/torch/json",
 "https://pypi.org/search/?q=llm&c=Topic+%3A%3A+Scientific%2FEngineering+%3A%3A+Artificial+Intelligence",
 "https://pypi.org/simple/",
 "https://registry.npmjs.org/-/v1/search?text=keywords:llm&size=2",
 "https://crates.io/api/v1/crates?q=machine-learning&per_page=2",
 "https://conda.anaconda.org/conda-forge/channeldata.json",
 "https://ollama.com/library",
 "https://ollama.com/search?q=&o=popular",
 "https://modelscope.cn/api/v1/models?PageSize=2&PageNumber=1",
 "https://www.kaggle.com/api/v1/models/list",
 "https://zenodo.org/api/records?q=machine%20learning&size=2&type=software",
 "https://gitlab.com/api/v4/projects?topic=machine-learning&per_page=2&order_by=star_count",
 "https://codeberg.org/api/v1/repos/search?q=llm&limit=2",
 "https://sourceforge.net/directory/artificial-intelligence/",
 "https://juliahub.com/app/packages/info",
 "https://raw.githubusercontent.com/JuliaRegistries/General/master/Registry.toml",
 "https://cran.r-project.org/web/views/MachineLearning.html",
 "https://cran.r-project.org/src/contrib/PACKAGES",
 "https://research-software-directory.org/api/v1/software?limit=2",
 "https://api.datacite.org/dois?query=machine%20learning&resource-type-id=software&page[size]=2",
 "https://openreview.net/",
 "https://api2.openreview.net/notes?invitation=ICLR.cc/2025/Conference/-/Submission&limit=1",
 "https://lmarena.ai/",
 "https://raw.githubusercontent.com/sindresorhus/awesome/main/readme.md",
 "https://artificialanalysis.ai/",
 "https://hub.docker.com/v2/search/repositories/?query=llm&page_size=2",
 "https://www.tensorflow.org/hub",
 "https://pytorch.org/hub/",
 "https://replicate.com/explore",
 "https://civitai.com/api/v1/models?limit=1",
 "https://api.semanticscholar.org/graph/v1/paper/search?query=transformer&limit=1",
 "https://dblp.org/search/publ/api?q=transformer&format=json&h=1",
]
UA = "openaiindex-probe/0.1 (+https://github.com/FelixJiashengFu/open-ai-index)"
for u in URLS:
    t = time.time()
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA, "Accept": "application/json, text/html;q=0.9, */*;q=0.5"})
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read(400000)
            print(f"OK {r.status} {len(body)}B {time.time()-t:.1f}s {u}\n   {body[:300]!r}")
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code} {time.time()-t:.1f}s {u}")
    except Exception as e:
        print(f"ERR {type(e).__name__} {e} {time.time()-t:.1f}s {u}")
    sys.stdout.flush()

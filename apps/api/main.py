import os, io, json, time, uuid
from typing import List
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
from pypdf import PdfReader
from openai import OpenAI

load_dotenv()

USE_LOCAL = os.getenv('USE_LOCAL', '1') == '1'
MODEL = os.getenv('MODEL', 'gpt-4o-mini')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
if not OPENAI_API_KEY:
    print('WARNING: OPENAI_API_KEY not set. /process will return mock output until provided.')

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
UPLOAD_DIR = os.path.join(DATA_DIR, 'uploads')
SUMMARY_DIR = os.path.join(DATA_DIR, 'summaries')
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(SUMMARY_DIR, exist_ok=True)

app = FastAPI(title='NotesGen API', version='0.1.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)

class UploadResponse(BaseModel):
    fileId: str
    filename: str
    storage: str

class ProcessResponse(BaseModel):
    status: str

class SummaryResponse(BaseModel):
    keyPoints: List[str]
    definitions: List[dict]
    fiveMarks: List[str]

@app.get('/health')
def health():
    return {'ok': True, 'useLocal': USE_LOCAL}

@app.post('/upload', response_model=UploadResponse)
async def upload(file: UploadFile = File(...)):
    if file.content_type not in ['application/pdf']:
        raise HTTPException(status_code=400, detail='Only PDF is supported in this starter')
    contents = await file.read()
    if len(contents) > 20 * 1024 * 1024:
        raise HTTPException(status_code=400, detail='File too large (max 20MB)')
    file_id = str(uuid.uuid4())
    dest = os.path.join(UPLOAD_DIR, f'{file_id}.pdf')
    with open(dest, 'wb') as f:
        f.write(contents)
    return UploadResponse(fileId=file_id, filename=file.filename, storage='local')

def chunk_text(text: str, max_chars: int = 6000) -> List[str]:
    chunks = []
    i = 0
    while i < len(text):
        chunks.append(text[i:i+max_chars])
        i += max_chars
    return chunks

def extract_text_from_pdf(path: str) -> str:
    reader = PdfReader(path)
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or '')
        except Exception:
            pass
    return '\n'.join(texts)

def call_openai_summarize(client: OpenAI, chunk: str) -> dict:
    system = (
        'You are an expert university tutor. Produce:\n'
        '1) Key Points (bullet list, max 8)\n'
        '2) Definitions (term: short definition)\n'
        '3) Five‑mark Answers (3 concise paragraphs students can write in exams)\n'
        'Return strict JSON with keys: keyPoints[], definitions[], fiveMarks[].'
    )
    user = 'Summarize this for BTech study notes. Return JSON only.\nText:\n' + chunk
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{'role':'system','content':system}, {'role':'user','content':user}],
        temperature=0.2,
        response_format={'type':'json_object'},
    )
    try:
        data = json.loads(resp.choices[0].message.content)
    except Exception:
        data = {'keyPoints':[], 'definitions':[], 'fiveMarks':[]}
    return data

def merge_parts(parts: List[dict]) -> dict:
    kp, defs, fm = [], [], []
    for p in parts:
        kp.extend(p.get('keyPoints', []))
        defs.extend(p.get('definitions', []))
        fm.extend(p.get('fiveMarks', []))
    def dedupe(seq):
        seen=set(); out=[]
        for x in seq:
            k = json.dumps(x, sort_keys=True) if isinstance(x, dict) else str(x)
            if k not in seen and x:
                seen.add(k); out.append(x)
        return out
    kp = dedupe(kp)[:12]
    defs = dedupe(defs)[:12]
    fm = dedupe(fm)[:3]
    return {'keyPoints': kp, 'definitions': defs, 'fiveMarks': fm}

@app.post('/process/{file_id}', response_model=ProcessResponse)
def process(file_id: str):
    pdf_path = os.path.join(UPLOAD_DIR, f'{file_id}.pdf')
    if not os.path.exists(pdf_path):
        raise HTTPException(status_code=404, detail='File not found')
    full_text = extract_text_from_pdf(pdf_path)
    if not full_text.strip():
        raise HTTPException(status_code=400, detail='Could not extract text')
    client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
    chunks = chunk_text(full_text, 6000)
    parts = []
    if not client:
        parts.append({
            'keyPoints': ['Sample key point 1', 'Sample key point 2'],
            'definitions': [{'Term':'Definition sample'}],
            'fiveMarks': ['Sample five‑mark answer paragraph.']
        })
    else:
        for ch in chunks:
            parts.append(call_openai_summarize(client, ch))
    summary = merge_parts(parts)
    with open(os.path.join(SUMMARY_DIR, f'{file_id}.json'), 'w') as f:
        json.dump(summary, f, indent=2)
    return ProcessResponse(status='ok')

@app.get('/summary/{file_id}', response_model=SummaryResponse)
def summary(file_id: str):
    sp = os.path.join(SUMMARY_DIR, f'{file_id}.json')
    if not os.path.exists(sp):
        raise HTTPException(status_code=404, detail='Summary not ready')
    with open(sp) as f:
        data = json.load(f)
    return data

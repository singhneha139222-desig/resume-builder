"""
Resume Builder - FastAPI backend
- CRUD for resumes (MongoDB)
- HTML/CSS resume templates rendered via Jinja2
- PDF export via WeasyPrint (HTML -> PDF)
"""
from fastapi import FastAPI, APIRouter, HTTPException
from fastapi.responses import Response
from dotenv import load_dotenv
from contextlib import asynccontextmanager
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Literal
from pathlib import Path
from datetime import datetime, timezone
from jinja2 import Environment, FileSystemLoader, select_autoescape
import os
import uuid
import logging
import subprocess
import tempfile

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Jinja env for PDF templates
TEMPLATES_DIR = ROOT_DIR / "templates"
jinja_env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(["html", "xml"]),
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    client.close()

# App
app = FastAPI(title="Resume Builder API", lifespan=lifespan)
api_router = APIRouter(prefix="/api")

# ------------- Models -------------
TemplateName = Literal["classic", "architect", "editorial"]

class Personal(BaseModel):
    model_config = ConfigDict(extra="ignore")
    fullName: str = ""
    title: str = ""
    email: str = ""
    phone: str = ""
    location: str = ""
    website: str = ""
    summary: str = ""

class Education(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    school: str = ""
    degree: str = ""
    field: str = ""
    startDate: str = ""
    endDate: str = ""
    location: str = ""
    details: str = ""

class Experience(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    company: str = ""
    role: str = ""
    startDate: str = ""
    endDate: str = ""
    location: str = ""
    bullets: List[str] = Field(default_factory=list)

class Project(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    link: str = ""
    tech: str = ""
    description: str = ""
    bullets: List[str] = Field(default_factory=list)

class SkillGroup(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    category: str = ""
    items: List[str] = Field(default_factory=list)

class Certification(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""
    issuer: str = ""
    date: str = ""
    link: str = ""

class ResumeBase(BaseModel):
    model_config = ConfigDict(extra="ignore")
    name: str = "Untitled Resume"
    template: TemplateName = "classic"
    personal: Personal = Field(default_factory=Personal)
    education: List[Education] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    skills: List[SkillGroup] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)

class Resume(ResumeBase):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    createdAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updatedAt: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ResumeSummary(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str
    name: str
    template: TemplateName
    updatedAt: datetime

class PDFRequest(ResumeBase):
    pass

# ------------- Helpers -------------
def _serialize(doc: dict) -> dict:
    for k in ("createdAt", "updatedAt"):
        v = doc.get(k)
        if isinstance(v, datetime):
            doc[k] = v.isoformat()
    return doc

def _deserialize(doc: dict) -> dict:
    for k in ("createdAt", "updatedAt"):
        v = doc.get(k)
        if isinstance(v, str):
            try:
                doc[k] = datetime.fromisoformat(v)
            except ValueError:
                pass
    return doc

def _render_html(resume: dict) -> str:
    template_name = resume.get("template", "classic")
    tpl_file = f"{template_name}.html"
    if not (TEMPLATES_DIR / tpl_file).exists():
        tpl_file = "classic.html"
    template = jinja_env.get_template(tpl_file)
    return template.render(r=resume)

def _generate_pdf(html_str: str) -> bytes:
    # Use Edge browser to generate PDF on Windows (No GTK+ required)
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    
    if os.path.exists(edge_path):
        with tempfile.TemporaryDirectory() as tmpdir:
            input_path = Path(tmpdir) / "input.html"
            output_path = Path(tmpdir) / "output.pdf"
            input_path.write_text(html_str, encoding="utf-8")
            
            cmd = [
                edge_path,
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                f"--print-to-pdf={output_path}",
                str(input_path)
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            return output_path.read_bytes()
    else:
        # Fallback to WeasyPrint for Linux/Mac/Vercel
        try:
            from weasyprint import HTML
            return HTML(string=html_str).write_pdf()
        except Exception as e:
            logger.error(f"WeasyPrint fallback failed: {e}")
            raise RuntimeError(f"PDF generation failed: No suitable PDF engine found. Details: {e}")

# ------------- Routes -------------
@api_router.get("/")
async def root():
    return {"message": "Resume Builder API", "version": "1.0.0"}

@api_router.get("/templates")
async def list_templates():
    return [
        {"id": "classic", "name": "The Classic", "description": "ATS-optimized, single column. High legibility."},
        {"id": "architect", "name": "The Architect", "description": "Modern sidebar layout, structured."},
        {"id": "editorial", "name": "The Editorial", "description": "Magazine-style with terracotta accents."},
    ]

@api_router.post("/resumes", response_model=Resume)
async def create_resume(payload: ResumeBase):
    resume = Resume(**payload.model_dump())
    doc = _serialize(resume.model_dump())
    await db.resumes.insert_one(doc)
    return resume

@api_router.get("/resumes", response_model=List[ResumeSummary])
async def list_resumes():
    items = await db.resumes.find(
        {},
        {"_id": 0, "id": 1, "name": 1, "template": 1, "updatedAt": 1},
    ).sort("updatedAt", -1).to_list(500)
    for it in items:
        if isinstance(it.get("updatedAt"), str):
            try:
                it["updatedAt"] = datetime.fromisoformat(it["updatedAt"])
            except ValueError:
                pass
    return items

@api_router.get("/resumes/{resume_id}", response_model=Resume)
async def get_resume(resume_id: str):
    doc = await db.resumes.find_one({"id": resume_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")
    return _deserialize(doc)

@api_router.put("/resumes/{resume_id}", response_model=Resume)
async def update_resume(resume_id: str, payload: ResumeBase):
    existing = await db.resumes.find_one({"id": resume_id}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Resume not found")
    updated = {**existing, **payload.model_dump()}
    updated["id"] = resume_id
    updated["updatedAt"] = datetime.now(timezone.utc)
    if "createdAt" not in updated or not updated["createdAt"]:
        updated["createdAt"] = datetime.now(timezone.utc)
    doc = _serialize({**updated})
    await db.resumes.replace_one({"id": resume_id}, doc)
    return _deserialize(updated)

@api_router.delete("/resumes/{resume_id}")
async def delete_resume(resume_id: str):
    res = await db.resumes.delete_one({"id": resume_id})
    if res.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Resume not found")
    return {"ok": True}

@api_router.post("/export-pdf")
async def export_pdf(payload: PDFRequest):
    data = payload.model_dump()
    html_str = _render_html(data)
    try:
        pdf_bytes = _generate_pdf(html_str)
        safe_name = (data.get("personal", {}).get("fullName") or data.get("name") or "resume").strip().replace(" ", "_") or "resume"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.pdf"'},
        )
    except Exception as e:
        logger.error(f"PDF Export failed: {e}")
        raise HTTPException(status_code=500, detail=f"PDF export failed: {e}")

@api_router.get("/resumes/{resume_id}/pdf")
async def export_saved_pdf(resume_id: str):
    doc = await db.resumes.find_one({"id": resume_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")
    html_str = _render_html(doc)
    try:
        pdf_bytes = _generate_pdf(html_str)
        safe_name = (doc.get("personal", {}).get("fullName") or doc.get("name") or "resume").strip().replace(" ", "_") or "resume"
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}.pdf"'},
        )
    except Exception as e:
        logger.error(f"PDF Export failed: {e}")
        raise HTTPException(status_code=500, detail=f"PDF export failed: {e}")

app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=False,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)

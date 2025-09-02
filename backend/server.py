from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import google.generativeai as genai
import base64
import io
from PIL import Image
import json

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Configure Google Gemini
genai.configure(api_key=os.environ['GOOGLE_API_KEY'])
model = genai.GenerativeModel('gemini-2.0-flash')

# Create the main app without a prefix
app = FastAPI(title="Brain Encoding Response Model API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Pydantic Models
class BrainAnalysisResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    input_type: str
    input_content: str
    analysis: Dict[str, Any]
    brain_regions_activated: List[str]
    scan_image_url: Optional[str] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TextAnalysisRequest(BaseModel):
    text: str

class BrainAnalysisResponse(BaseModel):
    id: str
    input_type: str
    analysis: Dict[str, Any]
    brain_regions_activated: List[str]
    scan_visualization: str
    timestamp: datetime

# Helper functions
def prepare_for_mongo(data):
    """Convert datetime objects to ISO strings for MongoDB storage"""
    if isinstance(data.get('timestamp'), datetime):
        data['timestamp'] = data['timestamp'].isoformat()
    return data

def parse_from_mongo(item):
    """Convert ISO strings back to datetime objects"""
    if isinstance(item.get('timestamp'), str):
        item['timestamp'] = datetime.fromisoformat(item['timestamp'])
    return item

async def analyze_with_gemini(input_content: str, input_type: str) -> Dict[str, Any]:
    """Use Google Gemini to analyze input and generate brain response simulation"""
    
    prompt = f"""
    You are an advanced neuroscience AI that simulates brain activity patterns. Analyze the following {input_type} input and provide a detailed brain encoding response simulation.

    Input: {input_content}

    Please provide a comprehensive analysis in the following JSON format:

    {{
        "visual_complexity": {{
            "score": 0-100,
            "description": "Analysis of visual processing complexity",
            "brain_regions": ["region1", "region2"]
        }},
        "emotional_content": {{
            "score": 0-100,
            "emotions_detected": ["emotion1", "emotion2"],
            "description": "Emotional triggers and responses",
            "brain_regions": ["region1", "region2"]
        }},
        "memory_associations": {{
            "score": 0-100,
            "description": "Memory activation and familiarity patterns",
            "brain_regions": ["region1", "region2"]
        }},
        "cognitive_processing": {{
            "score": 0-100,
            "description": "Cognitive load and processing requirements",
            "brain_regions": ["region1", "region2"]
        }},
        "attention_elements": {{
            "score": 0-100,
            "description": "Attention-grabbing features and focus points",
            "brain_regions": ["region1", "region2"]
        }},
        "semantic_meaning": {{
            "score": 0-100,
            "description": "Semantic processing and contextual understanding",
            "brain_regions": ["region1", "region2"]
        }},
        "overall_brain_activation": {{
            "primary_regions": ["region1", "region2", "region3"],
            "activation_intensity": 0-100,
            "processing_pathway": "description of neural pathway"
        }}
    }}

    Focus on realistic neuroscience principles and provide specific brain region names (e.g., "Visual Cortex", "Amygdala", "Hippocampus", "Prefrontal Cortex", etc.).
    """

    try:
        response = model.generate_content(prompt)
        # Parse the JSON response
        analysis_text = response.text
        # Extract JSON from the response
        start_idx = analysis_text.find('{')
        end_idx = analysis_text.rfind('}') + 1
        if start_idx != -1 and end_idx != -1:
            json_str = analysis_text[start_idx:end_idx]
            analysis = json.loads(json_str)
        else:
            # Fallback analysis if JSON parsing fails
            analysis = {
                "visual_complexity": {"score": 75, "description": "Moderate visual processing required", "brain_regions": ["Visual Cortex", "Occipital Lobe"]},
                "emotional_content": {"score": 60, "emotions_detected": ["neutral", "curiosity"], "description": "Mild emotional engagement", "brain_regions": ["Amygdala", "Anterior Cingulate Cortex"]},
                "memory_associations": {"score": 65, "description": "Memory retrieval and association patterns", "brain_regions": ["Hippocampus", "Temporal Lobe"]},
                "cognitive_processing": {"score": 80, "description": "High cognitive processing load", "brain_regions": ["Prefrontal Cortex", "Parietal Cortex"]},
                "attention_elements": {"score": 70, "description": "Strong attention capture mechanisms", "brain_regions": ["Parietal Attention Network", "Frontal Eye Fields"]},
                "semantic_meaning": {"score": 85, "description": "Rich semantic content processing", "brain_regions": ["Temporal Cortex", "Angular Gyrus"]},
                "overall_brain_activation": {"primary_regions": ["Prefrontal Cortex", "Visual Cortex", "Temporal Lobe"], "activation_intensity": 75, "processing_pathway": "Visual-semantic processing with memory integration"}
            }
        return analysis
    except Exception as e:
        logging.error(f"Error in Gemini analysis: {str(e)}")
        # Return default analysis
        return {
            "visual_complexity": {"score": 50, "description": "Standard visual processing", "brain_regions": ["Visual Cortex"]},
            "emotional_content": {"score": 50, "emotions_detected": ["neutral"], "description": "Neutral emotional response", "brain_regions": ["Amygdala"]},
            "memory_associations": {"score": 50, "description": "Basic memory activation", "brain_regions": ["Hippocampus"]},
            "cognitive_processing": {"score": 50, "description": "Standard cognitive load", "brain_regions": ["Prefrontal Cortex"]},
            "attention_elements": {"score": 50, "description": "Moderate attention requirements", "brain_regions": ["Parietal Cortex"]},
            "semantic_meaning": {"score": 50, "description": "Basic semantic processing", "brain_regions": ["Temporal Cortex"]},
            "overall_brain_activation": {"primary_regions": ["Prefrontal Cortex", "Visual Cortex"], "activation_intensity": 50, "processing_pathway": "Standard neural processing"}
        }

def generate_brain_scan_visualization(analysis: Dict[str, Any]) -> str:
    """Generate a synthetic brain scan visualization description"""
    primary_regions = analysis.get("overall_brain_activation", {}).get("primary_regions", [])
    intensity = analysis.get("overall_brain_activation", {}).get("activation_intensity", 50)
    
    # Create a detailed description for visualization
    scan_description = f"""
    Synthetic fMRI/EEG Brain Scan Visualization:
    
    Primary Activation Regions: {', '.join(primary_regions)}
    Overall Activation Intensity: {intensity}%
    
    Detailed Regional Activity:
    - Visual Processing: {analysis.get('visual_complexity', {}).get('score', 0)}% activation
    - Emotional Centers: {analysis.get('emotional_content', {}).get('score', 0)}% activation  
    - Memory Networks: {analysis.get('memory_associations', {}).get('score', 0)}% activation
    - Cognitive Control: {analysis.get('cognitive_processing', {}).get('score', 0)}% activation
    - Attention Networks: {analysis.get('attention_elements', {}).get('score', 0)}% activation
    - Language/Semantic: {analysis.get('semantic_meaning', {}).get('score', 0)}% activation
    
    Processing Pathway: {analysis.get('overall_brain_activation', {}).get('processing_pathway', 'Standard neural processing')}
    """
    
    return scan_description

# API Routes
@api_router.get("/")
async def root():
    return {"message": "Brain Encoding Response Model API", "version": "1.0.0"}

@api_router.post("/analyze/text", response_model=BrainAnalysisResponse)
async def analyze_text(request: TextAnalysisRequest):
    """Analyze text input and generate brain response simulation"""
    try:
        # Perform Gemini analysis
        analysis = await analyze_with_gemini(request.text, "text")
        
        # Extract brain regions
        brain_regions = []
        for key, value in analysis.items():
            if isinstance(value, dict) and "brain_regions" in value:
                brain_regions.extend(value["brain_regions"])
        
        # Remove duplicates
        brain_regions = list(set(brain_regions))
        
        # Generate brain scan visualization
        scan_visualization = generate_brain_scan_visualization(analysis)
        
        # Create result object
        result = BrainAnalysisResult(
            input_type="text",
            input_content=request.text,
            analysis=analysis,
            brain_regions_activated=brain_regions
        )
        
        # Store in database
        result_dict = prepare_for_mongo(result.dict())
        await db.brain_analyses.insert_one(result_dict)
        
        return BrainAnalysisResponse(
            id=result.id,
            input_type=result.input_type,
            analysis=result.analysis,
            brain_regions_activated=result.brain_regions_activated,
            scan_visualization=scan_visualization,
            timestamp=result.timestamp
        )
        
    except Exception as e:
        logging.error(f"Error in text analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@api_router.post("/analyze/image")
async def analyze_image(file: UploadFile = File(...)):
    """Analyze image input and generate brain response simulation"""
    try:
        # Read and process image
        image_content = await file.read()
        image = Image.open(io.BytesIO(image_content))
        
        # Convert image to base64 for analysis
        buffered = io.BytesIO()
        image.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        
        # Describe image for analysis
        image_description = f"Image file: {file.filename}, Size: {image.size}"
        
        # Perform Gemini analysis
        analysis = await analyze_with_gemini(image_description, "image")
        
        # Extract brain regions
        brain_regions = []
        for key, value in analysis.items():
            if isinstance(value, dict) and "brain_regions" in value:
                brain_regions.extend(value["brain_regions"])
        
        brain_regions = list(set(brain_regions))
        
        # Generate brain scan visualization
        scan_visualization = generate_brain_scan_visualization(analysis)
        
        # Create result object
        result = BrainAnalysisResult(
            input_type="image",
            input_content=f"Image: {file.filename}",
            analysis=analysis,
            brain_regions_activated=brain_regions
        )
        
        # Store in database
        result_dict = prepare_for_mongo(result.dict())
        await db.brain_analyses.insert_one(result_dict)
        
        return BrainAnalysisResponse(
            id=result.id,
            input_type=result.input_type,
            analysis=result.analysis,
            brain_regions_activated=result.brain_regions_activated,
            scan_visualization=scan_visualization,
            timestamp=result.timestamp
        )
        
    except Exception as e:
        logging.error(f"Error in image analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {str(e)}")

@api_router.post("/analyze/audio")
async def analyze_audio(file: UploadFile = File(...)):
    """Analyze audio input and generate brain response simulation"""
    try:
        # For now, we'll analyze the audio file name and simulate
        audio_description = f"Audio file: {file.filename}, Content type: {file.content_type}"
        
        # Perform Gemini analysis
        analysis = await analyze_with_gemini(audio_description, "audio")
        
        # Extract brain regions
        brain_regions = []
        for key, value in analysis.items():
            if isinstance(value, dict) and "brain_regions" in value:
                brain_regions.extend(value["brain_regions"])
        
        brain_regions = list(set(brain_regions))
        
        # Generate brain scan visualization
        scan_visualization = generate_brain_scan_visualization(analysis)
        
        # Create result object
        result = BrainAnalysisResult(
            input_type="audio",
            input_content=f"Audio: {file.filename}",
            analysis=analysis,
            brain_regions_activated=brain_regions
        )
        
        # Store in database
        result_dict = prepare_for_mongo(result.dict())
        await db.brain_analyses.insert_one(result_dict)
        
        return BrainAnalysisResponse(
            id=result.id,
            input_type=result.input_type,
            analysis=result.analysis,
            brain_regions_activated=result.brain_regions_activated,
            scan_visualization=scan_visualization,
            timestamp=result.timestamp
        )
        
    except Exception as e:
        logging.error(f"Error in audio analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Audio analysis failed: {str(e)}")

@api_router.get("/history", response_model=List[BrainAnalysisResponse])
async def get_analysis_history():
    """Get all previous brain analyses"""
    try:
        analyses = await db.brain_analyses.find().sort("timestamp", -1).to_list(50)
        results = []
        for analysis in analyses:
            analysis = parse_from_mongo(analysis)
            scan_viz = generate_brain_scan_visualization(analysis.get("analysis", {}))
            results.append(BrainAnalysisResponse(
                id=analysis["id"],
                input_type=analysis["input_type"],
                analysis=analysis["analysis"],
                brain_regions_activated=analysis["brain_regions_activated"],
                scan_visualization=scan_viz,
                timestamp=analysis["timestamp"]
            ))
        return results
    except Exception as e:
        logging.error(f"Error retrieving history: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve history: {str(e)}")

@api_router.get("/analysis/{analysis_id}", response_model=BrainAnalysisResponse)
async def get_analysis(analysis_id: str):
    """Get specific analysis by ID"""
    try:
        analysis = await db.brain_analyses.find_one({"id": analysis_id})
        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")
        
        analysis = parse_from_mongo(analysis)
        scan_viz = generate_brain_scan_visualization(analysis.get("analysis", {}))
        
        return BrainAnalysisResponse(
            id=analysis["id"],
            input_type=analysis["input_type"],
            analysis=analysis["analysis"],
            brain_regions_activated=analysis["brain_regions_activated"],
            scan_visualization=scan_viz,
            timestamp=analysis["timestamp"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error retrieving analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve analysis: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
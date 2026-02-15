from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
import logging
from ai_providers import get_ai_provider
from config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="ContentForge API",
    description="AI-Powered Content Generation Service",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Models
class ContentRequest(BaseModel):
    content_type: str = Field(..., description="Type of content to generate")
    topic: str = Field(..., min_length=1, description="Main topic or subject")
    tone: str = Field(default="professional", description="Writing tone")
    audience: Optional[str] = Field(None, description="Target audience")
    keywords: Optional[str] = Field(None, description="SEO keywords")
    details: Optional[str] = Field(None, description="Additional requirements")
    word_count: Optional[int] = Field(None, ge=50, le=5000, description="Target word count")

class ContentResponse(BaseModel):
    content: str
    word_count: int
    char_count: int
    content_type: str
    generated_at: str
    metadata: dict

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str

class UsageStats(BaseModel):
    total_requests: int
    avg_response_time: float
    content_types_generated: dict

# In-memory storage (replace with database in production)
usage_stats = {
    "total_requests": 0,
    "response_times": [],
    "content_types": {}
}

# Initialize AI provider (supports Gemini, Anthropic, OpenAI)
def get_ai_client():
    """Get the configured AI provider client."""
    try:
        provider_name = settings.AI_PROVIDER if hasattr(settings, 'AI_PROVIDER') else None
        return get_ai_provider(provider_name)
    except Exception as e:
        logger.error(f"Failed to initialize AI provider: {str(e)}")
        raise ValueError(f"AI provider initialization failed: {str(e)}")

# Content generation prompts
CONTENT_PROMPTS = {
    "blog": """Write a comprehensive, SEO-optimized blog post about {topic}.

Tone: {tone}
Target Audience: {audience}
{keywords_text}
{details_text}
{word_count_text}

Structure:
1. Engaging introduction with a hook
2. Clear sections with descriptive subheadings
3. Actionable insights and examples
4. Strong conclusion with call-to-action

Make it informative, engaging, and valuable to readers.""",

    "social": """Create 3 engaging social media posts about {topic}.

Tone: {tone}
Target Audience: {audience}
{details_text}

For each post:
- Write compelling copy (under 280 characters for versatility)
- Include relevant hashtags (3-5 per post)
- Add emoji where appropriate
- Create variations for different platforms

Format each post clearly with labels (Post 1, Post 2, Post 3).""",

    "product": """Write compelling product descriptions for {topic}.

Tone: {tone}
Target Audience: {audience}
{details_text}

Include:
- Attention-grabbing headline
- Key features (bullet points)
- Benefits and value proposition
- Social proof elements
- Clear call-to-action
- SEO-friendly content

Focus on benefits over features. Create desire and urgency.""",

    "email": """Create a complete email marketing campaign for {topic}.

Tone: {tone}
Target Audience: {audience}
{details_text}

Include:
1. Subject line (compelling, under 50 characters)
2. Preview text (engaging, 40-100 characters)
3. Email body with:
   - Personal greeting
   - Value proposition
   - Main content
   - Social proof or testimonial
   - Clear CTA button text
   - P.S. line

Make it conversion-focused and mobile-friendly.""",

    "landing": """Write conversion-optimized landing page copy for {topic}.

Tone: {tone}
Target Audience: {audience}
{details_text}

Structure:
1. Hero Section:
   - Powerful headline
   - Compelling subheadline
   - Primary CTA

2. Benefits Section:
   - 3-5 key benefits
   - Short descriptions

3. Features Section:
   - Detailed features
   - How it works

4. Social Proof:
   - Testimonial placeholder text
   - Trust indicators

5. Final CTA Section:
   - Urgency-driven copy
   - Strong call-to-action

Focus on conversion and clarity.""",

    "ad": """Create 5 high-converting ad copy variations for {topic}.

Tone: {tone}
Target Audience: {audience}
{details_text}

For each variation:
- Headline (under 30 characters)
- Description (under 90 characters)
- Call-to-action

Focus on:
- Benefits over features
- Urgency and scarcity
- Clear value proposition
- Action-oriented language

Make each variation distinct in approach.""",

    "script": """Write an engaging video script for {topic}.

Tone: {tone}
Target Audience: {audience}
{details_text}
{word_count_text}

Include:
1. Hook (first 5 seconds)
2. Introduction
3. Main content (with scene descriptions)
4. Call-to-action
5. Outro

Add [visual cues] and timing suggestions.""",

    "newsletter": """Create a compelling newsletter about {topic}.

Tone: {tone}
Target Audience: {audience}
{details_text}

Include:
1. Catchy subject line
2. Personal greeting
3. Main story/update
4. 2-3 additional news items
5. Resource recommendations
6. Clear call-to-action
7. Sign-off

Make it valuable and engaging."""
}

def build_prompt(request: ContentRequest) -> str:
    """Build the prompt based on content type and parameters."""
    template = CONTENT_PROMPTS.get(request.content_type, CONTENT_PROMPTS["blog"])
    
    keywords_text = f"Keywords to include: {request.keywords}" if request.keywords else ""
    details_text = f"Additional requirements: {request.details}" if request.details else ""
    word_count_text = f"Target word count: approximately {request.word_count} words" if request.word_count else ""
    audience_text = request.audience if request.audience else "general audience"
    
    return template.format(
        topic=request.topic,
        tone=request.tone,
        audience=audience_text,
        keywords_text=keywords_text,
        details_text=details_text,
        word_count_text=word_count_text
    )

@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Detailed health check."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }

@app.post("/api/v1/generate", response_model=ContentResponse)
async def generate_content(request: ContentRequest):
    """Generate AI-powered content."""
    try:
        start_time = datetime.utcnow()
        
        # Build prompt
        prompt = build_prompt(request)
        
        # Generate content using configured AI provider
        ai_client = get_ai_client()
        max_tokens = settings.MAX_TOKENS if hasattr(settings, 'MAX_TOKENS') else 4096
        
        content = ai_client.generate_content(prompt, max_tokens=max_tokens)
        
        # Calculate metrics
        word_count = len(content.split())
        char_count = len(content)
        
        # Update stats
        end_time = datetime.utcnow()
        response_time = (end_time - start_time).total_seconds()
        
        usage_stats["total_requests"] += 1
        usage_stats["response_times"].append(response_time)
        usage_stats["content_types"][request.content_type] = \
            usage_stats["content_types"].get(request.content_type, 0) + 1
        
        # Get provider name for metadata
        provider_name = getattr(settings, 'AI_PROVIDER', 'auto')
        if provider_name == 'auto':
            # Detect provider from client type
            client_type = str(type(ai_client).__name__).lower()
            if 'gemini' in client_type:
                provider_name = 'gemini'
            elif 'anthropic' in client_type:
                provider_name = 'anthropic'
            elif 'openai' in client_type:
                provider_name = 'openai'
            else:
                provider_name = 'unknown'
        
        logger.info(f"Generated {request.content_type} content: {word_count} words in {response_time:.2f}s using {provider_name}")
        
        return ContentResponse(
            content=content,
            word_count=word_count,
            char_count=char_count,
            content_type=request.content_type,
            generated_at=datetime.utcnow().isoformat(),
            metadata={
                "tone": request.tone,
                "audience": request.audience,
                "response_time": response_time,
                "provider": provider_name
            }
        )
        
    except ValueError as e:
        logger.error(f"Configuration error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Configuration error: {str(e)}"
        )
    except Exception as e:
        logger.error(f"AI service error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"AI service error: {str(e)}"
        )

@app.get("/api/v1/stats", response_model=UsageStats)
async def get_stats():
    """Get usage statistics."""
    avg_response_time = (
        sum(usage_stats["response_times"]) / len(usage_stats["response_times"])
        if usage_stats["response_times"] else 0
    )
    
    return UsageStats(
        total_requests=usage_stats["total_requests"],
        avg_response_time=round(avg_response_time, 2),
        content_types_generated=usage_stats["content_types"]
    )

@app.get("/api/v1/content-types")
async def get_content_types():
    """Get available content types and their descriptions."""
    return {
        "content_types": [
            {
                "id": "blog",
                "name": "Blog Post",
                "description": "SEO-optimized long-form content",
                "typical_length": "1000-1500 words",
                "price_range": "$150-500"
            },
            {
                "id": "social",
                "name": "Social Media",
                "description": "Engaging posts for social platforms",
                "typical_length": "Multiple variations",
                "price_range": "$50-200"
            },
            {
                "id": "product",
                "name": "Product Description",
                "description": "Persuasive product copy",
                "typical_length": "200-400 words",
                "price_range": "$30-150"
            },
            {
                "id": "email",
                "name": "Email Campaign",
                "description": "Complete email marketing copy",
                "typical_length": "300-600 words",
                "price_range": "$100-400"
            },
            {
                "id": "landing",
                "name": "Landing Page",
                "description": "Conversion-focused page copy",
                "typical_length": "500-800 words",
                "price_range": "$200-600"
            },
            {
                "id": "ad",
                "name": "Ad Copy",
                "description": "High-converting ad variations",
                "typical_length": "Multiple short variations",
                "price_range": "$75-250"
            },
            {
                "id": "script",
                "name": "Video Script",
                "description": "Engaging video content script",
                "typical_length": "500-1000 words",
                "price_range": "$150-400"
            },
            {
                "id": "newsletter",
                "name": "Newsletter",
                "description": "Engaging email newsletter",
                "typical_length": "400-700 words",
                "price_range": "$100-350"
            }
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

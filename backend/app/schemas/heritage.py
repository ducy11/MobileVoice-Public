"""
MobileVoice Backend - Heritage & Cai Luong Schemas
"""
from typing import Dict, List, Optional
from pydantic import BaseModel


class HeritageSiteBasic(BaseModel):
    id: str
    name: str
    province: str
    type: str
    description: str
    cai_luong_connection: str = ""


class HeritageSiteDetail(HeritageSiteBasic):
    district: str = ""
    coordinates: Optional[Dict] = None
    historical_significance: str = ""
    visitor_info: Optional[Dict] = None
    related_artists: List[str] = []
    related_pieces: List[str] = []
    sources: List[str] = []


class ArtistBasic(BaseModel):
    id: str
    name: str
    birth_year: Optional[int] = None
    death_year: Optional[int] = None
    gender: str = ""
    province_of_origin: str = ""
    biography: str = ""


class ArtistDetail(ArtistBasic):
    notable_works: List[str] = []
    related_sites: List[str] = []
    sources: List[str] = []


class CaiLuongPieceBasic(BaseModel):
    id: str
    title: str
    composer_id: Optional[str] = None
    year: Optional[int] = None
    description: str = ""
    cultural_significance: str = ""


class CaiLuongArtForm(BaseModel):
    id: str
    name: str
    origin: str
    key_characteristics: List[str] = []
    instruments: List[Dict] = []
    sources: List[str] = []


class KnowledgeSearchResponse(BaseModel):
    sites: List[HeritageSiteBasic] = []
    artists: List[ArtistBasic] = []
    pieces: List[CaiLuongPieceBasic] = []
    query: str = ""

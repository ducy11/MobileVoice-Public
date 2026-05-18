"""
MobileVoice Backend - Heritage & Cai Luong API Endpoints
Provides access to the knowledge base for heritage sites, artists, and Cai Luong art.
"""
from typing import List, Optional

from fastapi import APIRouter, HTTPException, Query

from app.core.logging import logger
from app.schemas.heritage import (
    HeritageSiteBasic,
    HeritageSiteDetail,
    ArtistBasic,
    ArtistDetail,
    CaiLuongPieceBasic,
    CaiLuongArtForm,
    KnowledgeSearchResponse,
)
from app.services.knowledge_service import knowledge_service

router = APIRouter(prefix="/heritage", tags=["heritage"])


@router.get(
    "/sites",
    response_model=List[HeritageSiteBasic],
    summary="List Heritage Sites",
    description="List all heritage sites, optionally filtered by province",
)
async def list_heritage_sites(
    province: Optional[str] = Query(None, description="Filter by province name"),
    mode: str = Query("normal", description="Response mode: normal or simple"),
):
    sites = knowledge_service.list_sites(province=province)
    use_simple = mode == "simple"
    return [
        HeritageSiteBasic(
            id=s["id"],
            name=s["name"],
            province=s.get("province", ""),
            type=s.get("type", ""),
            description=s.get("description_simple" if use_simple else "description", ""),
            cai_luong_connection=s.get("cai_luong_connection", ""),
        )
        for s in sites
    ]


@router.get(
    "/sites/{site_id}",
    response_model=HeritageSiteDetail,
    summary="Get Heritage Site Detail",
)
async def get_heritage_site(
    site_id: str,
    mode: str = Query("normal", description="Response mode: normal or simple"),
):
    site = knowledge_service.get_site_by_id(site_id)
    if not site:
        raise HTTPException(status_code=404, detail=f"Heritage site '{site_id}' not found")

    use_simple = mode == "simple"
    return HeritageSiteDetail(
        id=site["id"],
        name=site["name"],
        province=site.get("province", ""),
        district=site.get("district", ""),
        type=site.get("type", ""),
        description=site.get("description_simple" if use_simple else "description", ""),
        cai_luong_connection=site.get("cai_luong_connection", ""),
        coordinates=site.get("coordinates"),
        historical_significance=site.get("historical_significance", ""),
        visitor_info=site.get("visitor_info"),
        related_artists=site.get("related_artists", []),
        related_pieces=site.get("related_pieces", []),
        sources=site.get("sources", []),
    )


@router.get(
    "/artists",
    response_model=List[ArtistBasic],
    summary="List Cai Luong Artists",
)
async def list_artists(
    mode: str = Query("normal", description="Response mode: normal or simple"),
):
    artists = knowledge_service.list_artists()
    use_simple = mode == "simple"
    return [
        ArtistBasic(
            id=a["id"],
            name=a["name"],
            birth_year=a.get("birth_year"),
            death_year=a.get("death_year"),
            gender=a.get("gender", ""),
            province_of_origin=a.get("province_of_origin", ""),
            biography=a.get("biography_simple" if use_simple else "biography", ""),
        )
        for a in artists
    ]


@router.get(
    "/artists/{artist_id}",
    response_model=ArtistDetail,
    summary="Get Artist Detail",
)
async def get_artist(
    artist_id: str,
    mode: str = Query("normal", description="Response mode: normal or simple"),
):
    artist = knowledge_service.get_artist_by_id(artist_id)
    if not artist:
        raise HTTPException(status_code=404, detail=f"Artist '{artist_id}' not found")

    use_simple = mode == "simple"
    return ArtistDetail(
        id=artist["id"],
        name=artist["name"],
        birth_year=artist.get("birth_year"),
        death_year=artist.get("death_year"),
        gender=artist.get("gender", ""),
        province_of_origin=artist.get("province_of_origin", ""),
        biography=artist.get("biography_simple" if use_simple else "biography", ""),
        notable_works=artist.get("notable_works", []),
        related_sites=artist.get("related_sites", []),
        sources=artist.get("sources", []),
    )


@router.get(
    "/pieces",
    response_model=List[CaiLuongPieceBasic],
    summary="List Cai Luong Pieces",
)
async def list_pieces(
    mode: str = Query("normal", description="Response mode: normal or simple"),
):
    pieces = knowledge_service.list_pieces()
    use_simple = mode == "simple"
    return [
        CaiLuongPieceBasic(
            id=p["id"],
            title=p["title"],
            composer_id=p.get("composer_id"),
            year=p.get("year"),
            description=p.get("description_simple" if use_simple else "description", ""),
            cultural_significance=p.get("cultural_significance", ""),
        )
        for p in pieces
    ]


@router.get(
    "/art-form",
    response_model=CaiLuongArtForm,
    summary="Get Cai Luong Art Form Info",
)
async def get_art_form(
    mode: str = Query("normal", description="Response mode: normal or simple"),
):
    art = knowledge_service.get_art_form()
    if not art:
        raise HTTPException(status_code=404, detail="Art form data not loaded")

    use_simple = mode == "simple"
    return CaiLuongArtForm(
        id=art["id"],
        name=art["name"],
        origin=art.get("origin_simple" if use_simple else "origin", ""),
        key_characteristics=art.get("key_characteristics", []),
        instruments=art.get("instruments", []),
        sources=art.get("sources", []),
    )


@router.get(
    "/search",
    response_model=KnowledgeSearchResponse,
    summary="Search Knowledge Base",
    description="Search heritage sites, artists, and Cai Luong pieces",
)
async def search_knowledge(
    q: str = Query(..., min_length=1, description="Search query"),
    mode: str = Query("normal", description="Response mode: normal or simple"),
):
    result = knowledge_service.search(q, top_k=5)
    use_simple = mode == "simple"

    sites = [
        HeritageSiteBasic(
            id=s["id"],
            name=s["name"],
            province=s.get("province", ""),
            type=s.get("type", ""),
            description=s.get("description_simple" if use_simple else "description", ""),
            cai_luong_connection=s.get("cai_luong_connection", ""),
        )
        for s in result.sites
    ]

    artists = [
        ArtistBasic(
            id=a["id"],
            name=a["name"],
            birth_year=a.get("birth_year"),
            death_year=a.get("death_year"),
            gender=a.get("gender", ""),
            province_of_origin=a.get("province_of_origin", ""),
            biography=a.get("biography_simple" if use_simple else "biography", ""),
        )
        for a in result.artists
    ]

    pieces = [
        CaiLuongPieceBasic(
            id=p["id"],
            title=p["title"],
            composer_id=p.get("composer_id"),
            year=p.get("year"),
            description=p.get("description_simple" if use_simple else "description", ""),
            cultural_significance=p.get("cultural_significance", ""),
        )
        for p in result.pieces
    ]

    return KnowledgeSearchResponse(sites=sites, artists=artists, pieces=pieces, query=q)


@router.get(
    "/provinces",
    response_model=List[str],
    summary="List Provinces",
    description="List all Western Vietnam provinces with heritage sites",
)
async def list_provinces():
    return knowledge_service.list_provinces()

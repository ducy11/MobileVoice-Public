"""
MobileVoice Backend - Knowledge Service
Provides RAG-like knowledge retrieval for Cai Luong and heritage site data.
"""
import json
import re
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, field

from app.core.logging import logger
from app.core.config import settings


@dataclass
class KnowledgeContext:
    context_text: str = ""
    sources: List[Dict] = field(default_factory=list)
    matched_ids: List[str] = field(default_factory=list)
    matched_count: int = 0


@dataclass
class KnowledgeSearchResult:
    sites: List[dict] = field(default_factory=list)
    artists: List[dict] = field(default_factory=list)
    pieces: List[dict] = field(default_factory=list)
    terminology: List[dict] = field(default_factory=list)
    query: str = ""


class KnowledgeService:
    """Loads and queries structured knowledge about Cai Luong and heritage sites."""

    def __init__(self):
        self._sites: List[dict] = []
        self._art_form: dict = {}
        self._artists: List[dict] = []
        self._pieces: List[dict] = []
        self._terminology: List[dict] = []
        self._bias_guidelines: dict = {}
        self._kg_database: dict = {"nodes": {}, "edges": []}
        self._loaded = False

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    @property
    def stats(self) -> dict:
        return {
            "sites": len(self._sites),
            "artists": len(self._artists),
            "pieces": len(self._pieces),
            "terminology": len(self._terminology),
        }

    def load(self):
        data_dir = Path(settings.KNOWLEDGE_DATA_DIR)

        sites_file = data_dir / "heritage_sites.json"
        if sites_file.exists():
            with open(sites_file, "r", encoding="utf-8") as f:
                self._sites = json.load(f)
            logger.info(f"Loaded {len(self._sites)} heritage sites")

        cai_luong_file = data_dir / "cai_luong.json"
        if cai_luong_file.exists():
            with open(cai_luong_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._art_form = data.get("art_form", {})
            self._artists = data.get("artists", [])
            self._pieces = data.get("pieces", [])
            self._terminology = data.get("terminology", [])
            logger.info(
                f"Loaded Cai Luong data: {len(self._artists)} artists, "
                f"{len(self._pieces)} pieces, {len(self._terminology)} terms"
            )

        bias_file = data_dir / "bias_guidelines.json"
        if bias_file.exists():
            with open(bias_file, "r", encoding="utf-8") as f:
                self._bias_guidelines = json.load(f)
            logger.info("Loaded bias guidelines")

        graph_file = data_dir / "heritage_graph.json"
        if graph_file.exists():
            with open(graph_file, "r", encoding="utf-8") as f:
                self._kg_database = json.load(f)
            logger.info(f"Loaded Graph Data: {len(self._kg_database.get('nodes', {}))} nodes, {len(self._kg_database.get('edges', []))} edges")

        self._loaded = True

    @staticmethod
    def _normalize(text: str) -> str:
        text = text.lower().strip()
        nfkd = unicodedata.normalize("NFKD", text)
        return "".join(c for c in nfkd if not unicodedata.combining(c))

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return [w for w in re.split(r"\s+", text.strip().lower()) if len(w) > 1]

    def _score_entry(self, entry: dict, keywords: List[str], normalized_keywords: List[str]) -> float:
        score = 0.0
        name = entry.get("name", entry.get("title", entry.get("term", ""))).lower()
        name_norm = self._normalize(name)
        tags = [t.lower() for t in entry.get("tags", [])]
        aliases = [a.lower() for a in entry.get("name_aliases", [])]
        description = entry.get("description", "").lower()
        cai_luong_conn = entry.get("cai_luong_connection", "").lower()

        for kw, kw_norm in zip(keywords, normalized_keywords):
            if kw in name or kw_norm in name_norm:
                score += 3.0
            for alias in aliases:
                if kw in alias or kw_norm in self._normalize(alias):
                    score += 2.5
                    break
            if kw in tags or kw_norm in [self._normalize(t) for t in tags]:
                score += 2.0
            if kw in cai_luong_conn:
                score += 1.5
            if kw in description:
                score += 1.0

        return score

    def search(self, query: str, top_k: int = 3) -> KnowledgeSearchResult:
        if not self._loaded:
            return KnowledgeSearchResult(query=query)
        
        kg_sites = []
        kg_artists = []
        kg_pieces = []
        kg_terms = []

        nodes = self._kg_database.get("nodes", {})
        edges = self._kg_database.get("edges", [])

        detected_entity = None
        normalized_query = self._normalize(query)

        for node_key in nodes.keys():
            normalized_node_key = self._normalize(node_key)
            if normalized_node_key in normalized_query:
                detected_entity = node_key
                break
        
        if detected_entity:
            node_info = nodes[detected_entity]
            entity_type = node_info["type"]

            def build_entry(e_id, e_info, is_neighbor=False, context_mgs=""):
                raw_info = e_info.get("info", "")
                current_type = e_info["type"]
                is_term = current_type in {"Thuật ngữ", "Thể loại", "Nhạc cụ"}

                return {
                    "id": e_id,
                    "name": e_id.title() if e_info["type"] != "Tác phẩm" else None,
                    "title": e_id.title() if e_info["type"] == "Tác phẩm" else None,
                    "term": e_id.title() if is_term else None,
                    "description": raw_info,
                    "description_simple": raw_info,
                    "biography": raw_info if current_type == "Nhân vật" else None,
                    "biography_simple": raw_info if current_type == "Nhân vật" else None,
                    "definition": raw_info if is_term else None,
                    "definition_simple": raw_info if is_term else None,
                    "cai_luong_connection": context_mgs if is_neighbor else "Primary entity extracted from Local Knowledge Graph.",
                    "visitor_info": {"opening_hours": "07:30 - 17:00", "ticket_price": "Free (Demo Site)"},
                    "sources": ["heritage_graph.json"]
                }
            
            primary_entry = build_entry(detected_entity, node_info)
            if entity_type == "Địa danh": kg_sites.append(primary_entry)
            elif entity_type == "Nhân vật": kg_artists.append(primary_entry)
            elif entity_type == "Tác phẩm": kg_pieces.append(primary_entry)
            elif entity_type in {"Thuật ngữ", "Thể loại", "Nhạc cụ"}: kg_terms.append(primary_entry)

            for edge in edges:
                if edge["source"] == detected_entity:
                    target_id = edge["target"]
                    if target_id in nodes:
                        t_info = nodes[target_id]
                        t_type = t_info["type"]
                        relation_msg = f"Relation: {edge['text']} {target_id.title()}"

                        neighbor_entry = build_entry(target_id, t_info, is_neighbor=True, context_mgs=relation_msg)

                        if t_type == "Địa danh" and not any(x["id"] == target_id for x in kg_sites): kg_sites.append(neighbor_entry)
                        elif t_type == "Nhân vật" and not any(x["id"] == target_id for x in kg_artists): kg_artists.append(neighbor_entry)
                        elif t_type == "Tác phẩm" and not any(x["id"] == target_id for x in kg_pieces): kg_pieces.append(neighbor_entry)
                        elif t_type in {"Thuật ngữ", "Thể loại", "Nhạc cụ"} and not any(x["id"] == target_id for x in kg_terms): kg_terms.append(neighbor_entry)

            return KnowledgeSearchResult(
                sites=kg_sites,
                artists=kg_artists,
                pieces=kg_pieces,
                terminology=kg_terms,
                query=query
            )         

        keywords = self._tokenize(query)
        normalized_keywords = [self._normalize(kw) for kw in keywords]

        if not keywords:
            return KnowledgeSearchResult(query=query)

        scored_sites = [(s, self._score_entry(s, keywords, normalized_keywords)) for s in self._sites]
        scored_artists = [(a, self._score_entry(a, keywords, normalized_keywords)) for a in self._artists]
        scored_pieces = [(p, self._score_entry(p, keywords, normalized_keywords)) for p in self._pieces]
        scored_terms = []
        for t in self._terminology:
            score = 0.0
            term_lower = t["term"].lower()
            term_norm = self._normalize(term_lower)
            definition = t.get("definition", "").lower()
            for kw, kw_norm in zip(keywords, normalized_keywords):
                if kw in term_lower or kw_norm in term_norm:
                    score += 3.0
                if kw in definition:
                    score += 1.0
            scored_terms.append((t, score))

        top_sites = [s for s, sc in sorted(scored_sites, key=lambda x: x[1], reverse=True)[:top_k] if sc > 0]
        top_artists = [a for a, sc in sorted(scored_artists, key=lambda x: x[1], reverse=True)[:top_k] if sc > 0]
        top_pieces = [p for p, sc in sorted(scored_pieces, key=lambda x: x[1], reverse=True)[:top_k] if sc > 0]
        top_terms = [t for t, sc in sorted(scored_terms, key=lambda x: x[1], reverse=True)[:top_k] if sc > 0]

        return KnowledgeSearchResult(
            sites=top_sites,
            artists=top_artists,
            pieces=top_pieces,
            terminology=top_terms,
            query=query,
        )

    def get_context_for_prompt(self, query: str, mode: str = "normal") -> KnowledgeContext:
        result = self.search(query, top_k=3)
        use_simple = mode == "simple"
        lines = []
        sources = []
        matched_ids = []

        if self._art_form and any(
            kw in query.lower() for kw in ["cải lương", "cai luong", "nghệ thuật", "nghe thuat"]
        ):
            desc = self._art_form.get("origin_simple" if use_simple else "origin", "")
            if desc:
                lines.append(f"[Cải lương] {desc}")
                for s in self._art_form.get("sources", []):
                    sources.append({"source_name": s, "entity_type": "art_form", "entity_id": "cai-luong"})
                matched_ids.append("cai-luong")

        for site in result.sites:
            desc_key = "description_simple" if use_simple else "description"
            desc = site.get(desc_key, site.get("description", ""))
            conn = site.get("cai_luong_connection", "")
            lines.append(f"[Di tích: {site['name']}] {desc}")
            if conn:
                lines.append(f"  Liên quan cải lương: {conn}")
            visitor = site.get("visitor_info", {})
            if visitor:
                lines.append(f"  Giờ mở cửa: {visitor.get('opening_hours', 'N/A')}, Giá vé: {visitor.get('ticket_price', 'N/A')}")
            for s in site.get("sources", []):
                sources.append({"source_name": s, "entity_type": "site", "entity_id": site["id"]})
            matched_ids.append(site["id"])

        for artist in result.artists:
            bio_key = "biography_simple" if use_simple else "biography"
            bio = artist.get(bio_key, artist.get("biography", ""))
            lines.append(f"[Nghệ sĩ: {artist['name']}] {bio}")
            for s in artist.get("sources", []):
                sources.append({"source_name": s, "entity_type": "artist", "entity_id": artist["id"]})
            matched_ids.append(artist["id"])

        for piece in result.pieces:
            desc_key = "description_simple" if use_simple else "description"
            desc = piece.get(desc_key, piece.get("description", ""))
            lines.append(f"[Tác phẩm: {piece['title']}] {desc}")
            for s in piece.get("sources", []):
                sources.append({"source_name": s, "entity_type": "piece", "entity_id": piece["id"]})
            matched_ids.append(piece["id"])

        for term in result.terminology:
            def_key = "definition_simple" if use_simple else "definition"
            defn = term.get(def_key, term.get("definition", ""))
            lines.append(f"[Thuật ngữ: {term['term']}] {defn}")
            for s in term.get("sources", []):
                sources.append({"source_name": s, "entity_type": "terminology", "entity_id": term["term"]})
            matched_ids.append(term["term"])

        return KnowledgeContext(
            context_text="\n".join(lines),
            sources=sources,
            matched_ids=matched_ids,
            matched_count=len(matched_ids),
        )

    def get_site_by_id(self, site_id: str) -> Optional[dict]:
        for site in self._sites:
            if site["id"] == site_id:
                return site
        return None

    def get_artist_by_id(self, artist_id: str) -> Optional[dict]:
        for artist in self._artists:
            if artist["id"] == artist_id:
                return artist
        return None

    def get_piece_by_id(self, piece_id: str) -> Optional[dict]:
        for piece in self._pieces:
            if piece["id"] == piece_id:
                return piece
        return None

    def list_sites(self, province: Optional[str] = None) -> List[dict]:
        if province:
            province_lower = province.lower()
            return [s for s in self._sites if s.get("province", "").lower() == province_lower]
        return list(self._sites)

    def list_artists(self) -> List[dict]:
        return list(self._artists)

    def list_pieces(self) -> List[dict]:
        return list(self._pieces)

    def list_provinces(self) -> List[str]:
        return sorted(set(s.get("province", "") for s in self._sites if s.get("province")))

    def get_art_form(self) -> dict:
        return self._art_form

    def get_bias_guidelines(self) -> dict:
        return self._bias_guidelines
    
    def get_graph_nodes(self) -> List[str]:
        return list(self._kg_database.get("nodes", {}).keys())
    
    def query_graph(self, entity: str) -> str:
        entity = entity.strip().lower()
        nodes = self._kg_database.get("nodes", {})
        edges = self._kg_database.get("edges", [])

        if entity not in nodes:
            return f"[ERROR] Entity '{entity}'  not found in Knowledge Graph."

        node_info = nodes[entity]
        output = f"[FOUND] Entity: {entity.upper()} ({node_info['type']})\n"
        output += f"[INFO] Description: {node_info['info']}\n"
        output += f"[GRAPH LINKS] Connected relationships:\n"

        relations = [edge for edge in edges if edge["source"] == entity]
        if relations:
            for edge in relations:
                output += f" -> {entity.title()} --[{edge['relation']}]--> {edge['target'].title()} ({edge['text']} {edge['target'].title()})\n"
        else:
            output += "   (This node has no outgoing relationships configured)"
        return output
    

knowledge_service = KnowledgeService()

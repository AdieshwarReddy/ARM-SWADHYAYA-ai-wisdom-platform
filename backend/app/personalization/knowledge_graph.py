"""Evidence-grounded Wisdom Knowledge Graph connecting works, stories, verses, characters, themes, and concepts."""

from __future__ import annotations

import html
import math
from dataclasses import dataclass, field
from typing import Any

from backend.app.validation.corpus_validator import VerifiedCorpus

_CONCEPT_RULES: list[tuple[str, str, tuple[str, ...]]] = [
    ("concept:nishkama_karma", "Nishkama Karma", ("karma_dharma", "nishkama", "phaleṣu", "phaleshu", "karma yoga")),
    ("concept:samatva", "Samatva (Equanimity)", ("samatva", "samadarśinaḥ", "equanimity", "balance")),
    ("concept:anirveda", "Anirveda (Perseverance)", ("anirveda", "अनिर्वेद", "utsāha", "utthāna", "utthana")),
    ("concept:abhyasa_vairagya", "Abhyasa & Vairagya", ("abhyāsa", "vairāgya", "abhyasa", "restless mind")),
    ("concept:dharma_satya", "Dharma & Satya", ("satya", "truth", "dharmo rakṣati", "dharma", "purushartha")),
    ("concept:ahimsa_kshama", "Ahimsa & Kshama", ("ahiṁsā", "ahimsa", "kṣamā", "kshama", "forgiving", "anudvega")),
    ("concept:abhayam_amanitvam", "Abhayam & Amanitvam", ("abhayaṁ", "amānitvam", "fearlessness", "humility")),
    ("concept:vimarsha", "Vimarsha (Reflective Action)", ("vimṛśya", "vimarsha", "aviveka", "paripraśnena", "deliberate")),
    ("concept:triguna", "Sattva, Rajas & Tamas", ("sattvaṁ rajas tama", "triguna", "gunas")),
    ("concept:bhakti_seva", "Bhakti & Seva", ("patraṁ puṣpaṁ", "bhakti", "yoga-kṣemaṁ", "seva", "paryupāsate")),
]

_NODE_COLORS: dict[str, str] = {
    "scripture": "#102A43",
    "story": "#D97706",
    "verse": "#B4832C",
    "character": "#1E4E79",
    "theme": "#336B5E",
    "concept": "#7C3AED",
}


@dataclass(frozen=True)
class KnowledgeNode:
    """Typed node in the ADHI TATTVA Wisdom Knowledge Graph."""

    node_id: str
    label: str
    node_type: str
    work: str | None = None
    category: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "label": self.label,
            "node_type": self.node_type,
            "work": self.work,
            "category": self.category,
        }


@dataclass(frozen=True)
class KnowledgeEdge:
    """Directed typed relationship between two KnowledgeNodes."""

    source: str
    target: str
    relation: str

    def to_dict(self) -> dict[str, str]:
        return {"source": self.source, "target": self.target, "relation": self.relation}


@dataclass
class WisdomKnowledgeGraph:
    """In-memory verified Knowledge Graph built deterministically from VerifiedCorpus."""

    nodes: dict[str, KnowledgeNode] = field(default_factory=dict)
    edges: list[KnowledgeEdge] = field(default_factory=list)
    _edge_keys: set[tuple[str, str, str]] = field(default_factory=set, repr=False)

    def add_node(self, node: KnowledgeNode) -> None:
        if node.node_id not in self.nodes:
            self.nodes[node.node_id] = node

    def add_edge(self, source: str, target: str, relation: str) -> None:
        if source not in self.nodes or target not in self.nodes:
            return
        key = (source, target, relation)
        if key not in self._edge_keys:
            self._edge_keys.add(key)
            self.edges.append(KnowledgeEdge(source=source, target=target, relation=relation))

    def summary(self) -> dict[str, Any]:
        counts: dict[str, int] = {}
        for n in self.nodes.values():
            counts[n.node_type] = counts.get(n.node_type, 0) + 1
        rel_counts: dict[str, int] = {}
        for e in self.edges:
            rel_counts[e.relation] = rel_counts.get(e.relation, 0) + 1
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_counts": counts,
            "relation_counts": rel_counts,
        }

    def neighborhood(self, node_id: str, max_edges: int = 40) -> dict[str, Any]:
        """Return 1-hop incoming and outgoing connected subgraph for node_id."""
        if node_id not in self.nodes:
            return {"center": None, "nodes": [], "edges": []}
        matched = [
            e for e in self.edges if e.source == node_id or e.target == node_id
        ][:max(1, max_edges)]
        neighbor_ids = {node_id}
        for e in matched:
            neighbor_ids.add(e.source)
            neighbor_ids.add(e.target)
        nodes = [self.nodes[nid].to_dict() for nid in sorted(neighbor_ids)]
        return {
            "center": self.nodes[node_id].to_dict(),
            "nodes": nodes,
            "edges": [e.to_dict() for e in matched],
        }

    def cross_work_bridges(self, theme_id: str) -> list[dict[str, str]]:
        """Return distinct scripture works connected through a shared life theme."""
        t_node = f"theme:{theme_id}" if not theme_id.startswith("theme:") else theme_id
        if t_node not in self.nodes:
            return []
        bridges: list[dict[str, str]] = []
        for e in self.edges:
            if e.target == t_node and e.relation == "addresses_theme":
                src = self.nodes.get(e.source)
                if src is not None:
                    bridges.append(
                        {
                            "node_id": src.node_id,
                            "label": src.label,
                            "node_type": src.node_type,
                            "work": src.work or "",
                        }
                    )
        return bridges


def _extract_concepts(blob: str) -> list[tuple[str, str]]:
    lowered = blob.lower()
    matched: list[tuple[str, str]] = []
    for cid, label, markers in _CONCEPT_RULES:
        if any(m in lowered for m in markers):
            matched.append((cid, label))
    return matched


def build_knowledge_graph(corpus: VerifiedCorpus) -> WisdomKnowledgeGraph:
    """Construct the Knowledge Graph exclusively from validated corpus records."""
    kg = WisdomKnowledgeGraph()

    for v in corpus.verses:
        work_id = f"work:{v.work.lower().replace(' ', '_')}"
        kg.add_node(
            KnowledgeNode(
                node_id=work_id,
                label=v.work,
                node_type="scripture",
                work=v.work,
                category=v.work_category,
            )
        )
        v_id = f"verse:{v.verse_id}"
        kg.add_node(
            KnowledgeNode(
                node_id=v_id,
                label=v.canonical_ref,
                node_type="verse",
                work=v.work,
                category=v.work_category,
            )
        )
        kg.add_edge(work_id, v_id, "contains_verse")

        for th in v.themes:
            t_id = f"theme:{th}"
            kg.add_node(KnowledgeNode(node_id=t_id, label=th.replace("_", " ").title(), node_type="theme"))
            kg.add_edge(v_id, t_id, "addresses_theme")

        v_blob = " ".join(
            [
                v.sanskrit_devanagari,
                v.transliteration_iast,
                v.translations.en_public_domain,
                v.philosophical_context.en,
                " ".join(v.themes),
            ]
        )
        for cid, clabel in _extract_concepts(v_blob):
            kg.add_node(KnowledgeNode(node_id=cid, label=clabel, node_type="concept"))
            kg.add_edge(v_id, cid, "teaches_concept")

    # Link speakers to characters created in stories
    story_chars = {c for s in corpus.stories for c in s.characters}
    for ch in sorted(story_chars):
        kg.add_node(KnowledgeNode(node_id=f"char:{ch.lower()}", label=ch, node_type="character"))

    for v in corpus.verses:
        if not v.speaker:
            continue
        sp_lower = v.speaker.lower()
        for ch in story_chars:
            if ch.lower() in sp_lower:
                kg.add_edge(f"verse:{v.verse_id}", f"char:{ch.lower()}", "spoken_by")

    for s in corpus.stories:
        work_id = f"work:{s.source_work.lower().replace(' ', '_')}"
        kg.add_node(KnowledgeNode(node_id=work_id, label=s.source_work, node_type="scripture", work=s.source_work))

        s_id = f"story:{s.story_id}"
        kg.add_node(KnowledgeNode(node_id=s_id, label=s.title.en, node_type="story", work=s.source_work))
        kg.add_edge(work_id, s_id, "contains_story")

        for vid in s.supporting_verse_ids:
            v_node_id = f"verse:{vid}"
            if v_node_id in kg.nodes:
                kg.add_edge(s_id, v_node_id, "cites_verse")

        for ch in s.characters:
            c_id = f"char:{ch.lower()}"
            kg.add_node(KnowledgeNode(node_id=c_id, label=ch, node_type="character"))
            kg.add_edge(s_id, c_id, "features_character")

        for th in s.themes:
            t_id = f"theme:{th}"
            kg.add_node(KnowledgeNode(node_id=t_id, label=th.replace("_", " ").title(), node_type="theme"))
            kg.add_edge(s_id, t_id, "addresses_theme")

        s_blob = " ".join(
            [
                s.title.en,
                s.summary.en,
                s.traditional_interpretation.en,
                " ".join(s.themes),
            ]
        )
        for cid, clabel in _extract_concepts(s_blob):
            kg.add_node(KnowledgeNode(node_id=cid, label=clabel, node_type="concept"))
            kg.add_edge(s_id, cid, "teaches_concept")

    return kg


def _truncate_label(text: str, limit: int = 24) -> str:
    return text if len(text) <= limit else text[: limit - 1] + "…"


def render_knowledge_graph_svg(subgraph: dict[str, Any], dark_mode: bool = False) -> str:
    """Render a deterministic, XSS-safe radial SVG HTML panel for a graph neighborhood."""
    center = subgraph.get("center")
    nodes = subgraph.get("nodes", [])
    edges = subgraph.get("edges", [])
    if not center or not nodes:
        return "<p>No graph nodes selected.</p>"

    bg = "#0F1E30" if dark_mode else "#FBF8F1"
    fg = "#F6F3EC" if dark_mode else "#102A43"
    edge_stroke = "#64748B" if dark_mode else "#94A3B8"
    border = "#D4AF37"

    width, height = 760, 420
    cx, cy = width // 2, height // 2
    others = [n for n in nodes if n["node_id"] != center["node_id"]][:18]
    positions: dict[str, tuple[float, float]] = {center["node_id"]: (float(cx), float(cy))}
    count = max(1, len(others))
    rx, ry = 270.0, 155.0
    for idx, node in enumerate(others):
        angle = (2.0 * math.pi * idx) / count - math.pi / 2.0
        positions[node["node_id"]] = (cx + rx * math.cos(angle), cy + ry * math.sin(angle))

    svg_parts: list[str] = [
        f'<div style="background:{bg};border:1px solid {border};border-radius:12px;padding:10px;overflow-x:auto;">',
        f'<svg viewBox="0 0 {width} {height}" width="100%" style="max-width:{width}px;height:auto;font-family:sans-serif;">',
    ]
    for e in edges:
        if e["source"] in positions and e["target"] in positions:
            x1, y1 = positions[e["source"]]
            x2, y2 = positions[e["target"]]
            mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
            rel = html.escape(e["relation"].replace("_", " "))
            svg_parts.append(
                f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{edge_stroke}" stroke-width="1.4" stroke-opacity="0.75" />'
            )
            svg_parts.append(
                f'<text x="{mx:.1f}" y="{my - 4:.1f}" fill="{edge_stroke}" font-size="9" '
                f'text-anchor="middle">{rel}</text>'
            )

    for node in [center, *others]:
        nid = node["node_id"]
        x, y = positions[nid]
        is_center = nid == center["node_id"]
        color = _NODE_COLORS.get(node["node_type"], "#334E68")
        radius = 24 if is_center else 15
        stroke_w = 3 if is_center else 1.5
        lbl = html.escape(_truncate_label(node["label"], 28 if is_center else 22))
        ntype = html.escape(node["node_type"].upper())
        svg_parts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" fill="{color}" '
            f'stroke="{border}" stroke-width="{stroke_w}" />'
        )
        svg_parts.append(
            f'<text x="{x:.1f}" y="{y + radius + 13:.1f}" fill="{fg}" '
            f'font-size="{11 if is_center else 10}" font-weight="{"700" if is_center else "500"}" '
            f'text-anchor="middle">{lbl}</text>'
        )
        if is_center:
            svg_parts.append(
                f'<text x="{x:.1f}" y="{y + 4:.1f}" fill="#FFFFFF" font-size="8" '
                f'font-weight="700" text-anchor="middle">{ntype}</text>'
            )

    svg_parts.append("</svg></div>")
    return "".join(svg_parts)


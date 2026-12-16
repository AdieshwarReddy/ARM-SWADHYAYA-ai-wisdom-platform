import React, { useEffect, useState } from "react";
import { Network } from "lucide-react";
import { api } from "../api";

export const KnowledgeGraphView: React.FC = () => {
  const [nodeType, setNodeType] = useState("all");
  const [data, setData] = useState<{
    summary: { total_nodes: number; total_edges: number; node_counts: Record<string, number> };
    nodes: { node_id: string; node_type: string; label: string }[];
    edges: { source: string; relation: string; target: string }[];
  } | null>(null);

  useEffect(() => {
    void api.getGraph(nodeType, 45).then(setData).catch(() => {});
  }, [nodeType]);

  if (!data) {
    return <p className="text-sm text-navy/70 dark:text-ivory/70">Loading knowledge graph...</p>;
  }

  const centerNodes = data.nodes.slice(0, 12);
  const cx = 240;
  const cy = 170;
  const radius = 125;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 text-sm font-semibold text-navy dark:text-ivory">
          <Network className="h-4 w-4 text-gold" />
          <span>
            {data.summary.total_nodes} Verified Nodes • {data.summary.total_edges} Relationships
          </span>
        </div>
        <select
          aria-label="Filter node type"
          value={nodeType}
          onChange={(e) => setNodeType(e.target.value)}
          className="rounded-lg border border-gold/40 bg-ivory px-3 py-1.5 text-xs font-medium text-navy dark:bg-navy dark:text-ivory"
        >
          <option value="all">All Node Types</option>
          <option value="character">Characters</option>
          <option value="theme">Life Themes</option>
          <option value="concept">Concepts</option>
          <option value="story">Stories</option>
          <option value="verse">Verses</option>
        </select>
      </div>

      {/* Lightweight Responsive SVG Graph */}
      <div className="overflow-x-auto rounded-xl border border-gold/35 bg-ivory p-2 dark:bg-navy">
        <svg viewBox="0 0 480 340" className="mx-auto h-64 w-full max-w-lg">
          <circle cx={cx} cy={cy} r="28" fill="#101A29" stroke="#C6A064" strokeWidth="2.5" />
          <text x={cx} y={cy + 4} textAnchor="middle" fill="#FAF5E9" fontSize="10" fontWeight="700">
            TATTVA KG
          </text>
          {centerNodes.map((node, idx) => {
            const angle = (2 * Math.PI * idx) / Math.max(centerNodes.length, 1);
            const nx = cx + radius * Math.cos(angle);
            const ny = cy + radius * Math.sin(angle);
            return (
              <g key={node.node_id}>
                <line x1={cx} y1={cy} x2={nx} y2={ny} stroke="#C6A064" strokeOpacity="0.45" />
                <circle cx={nx} cy={ny} r="14" fill="#D68B42" stroke="#FAF5E9" strokeWidth="1.5" />
                <text
                  x={nx}
                  y={ny + 24}
                  textAnchor="middle"
                  fill="currentColor"
                  className="text-navy dark:text-ivory"
                  fontSize="8.5"
                >
                  {node.label.slice(0, 18)}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
        {data.edges.slice(0, 12).map((edge, idx) => (
          <div
            key={`${edge.source}-${edge.target}-${idx}`}
            className="rounded-lg border border-gold/25 bg-ivory-soft/50 px-3 py-2 text-xs text-navy dark:bg-navy-light dark:text-ivory"
          >
            <span className="font-semibold">{edge.source}</span>{" "}
            <span className="text-saffron">—[{edge.relation}]→</span>{" "}
            <span>{edge.target}</span>
          </div>
        ))}
      </div>
    </div>
  );
};

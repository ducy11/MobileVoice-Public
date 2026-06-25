import React, { useMemo } from 'react';
import { View, Text, StyleSheet } from 'react-native';
import Svg, { G, Line, Text as SvgText, Defs, Marker, Path } from 'react-native-svg';

// Cơ sở dữ liệu đồ thị cục bộ (Thu nhỏ để ánh xạ với Pipeline)
const graphDatabase = {
  "dạ cổ hoài lang": {
    nodes: [
      { id: '1', label: 'Dạ Cổ Hoài Lang', type: 'piece', x: 150, y: 150 },
      { id: '2', label: 'Cao Văn Lầu', type: 'artist', x: 150, y: 40 },
      { id: '3', label: 'Bạc Liêu', type: 'site', x: 40, y: 220 },
      { id: '4', label: 'Nghệ thuật Cải Lương', type: 'terminology', x: 260, y: 220 },
    ],
    edges: [
      { source: '2', target: '1', label: 'Sáng tác (1919)' },
      { source: '1', target: '3', label: 'Khởi nguồn' },
      { source: '1', target: '4', label: 'Tiền thân' },
    ]
  },
  "bến nhà rồng": {
    nodes: [
      { id: '1', label: 'Bến Nhà Rồng', type: 'site', x: 150, y: 100 },
      { id: '2', label: 'Sông Sài Gòn', type: 'site', x: 150, y: 250 },
    ],
    edges: [
      { source: '1', target: '2', label: 'Tọa lạc tại' }
    ]
  }
};

const colors = {
  site: '#FF6B6B',
  piece: '#4FACFE',
  artist: '#00E676',
  terminology: '#E0C3FC',
};

interface KnowledgeGraphProps {
  activeKeywords?: string[];
}

export default function KnowledgeGraph({ activeKeywords = [] }: KnowledgeGraphProps) {
  const { nodes, edges } = useMemo(() => {
    let matchedKey = Object.keys(graphDatabase).find(key => 
      activeKeywords.some(kw => kw.toLowerCase().includes(key))
    );
    
    if (!matchedKey) {
      return {
        nodes: [{ id: '0', label: 'Đang lắng nghe di sản...', type: 'terminology', x: 150, y: 150 }],
        edges: []
      };
    }
    return graphDatabase[matchedKey as keyof typeof graphDatabase];
  }, [activeKeywords]);

  const nodeMap = useMemo(() => {
    const map: Record<string, any> = {};
    nodes.forEach(node => { map[node.id] = node; });
    return map;
  }, [nodes]);

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Mạng Lưới Tri Thức Di Sản</Text>
      
      <View style={styles.graphWrapper}>
        <Svg style={StyleSheet.absoluteFill} width="100%" height="100%">
          <Defs>
            <Marker id="arrow" viewBox="0 0 10 10" refX="22" refY="5" markerWidth="6" markerHeight="6" orient="auto">
              <Path d="M 0 0 L 10 5 L 0 10 z" fill="rgba(255,255,255,0.4)" />
            </Marker>
          </Defs>
          
          {edges.map((edge, index) => {
            const sourceNode = nodeMap[edge.source];
            const targetNode = nodeMap[edge.target];
            if (!sourceNode || !targetNode) return null;

            return (
              <G key={`edge-${index}`}>
                <Line
                  x1={sourceNode.x} y1={sourceNode.y}
                  x2={targetNode.x} y2={targetNode.y}
                  stroke="rgba(108, 92, 231, 0.6)" strokeWidth="2" markerEnd="url(#arrow)"
                />
                <SvgText
                  x={(sourceNode.x + targetNode.x) / 2} y={(sourceNode.y + targetNode.y) / 2 - 8}
                  fill="rgba(255,255,255,0.8)" fontSize="10" fontWeight="bold" textAnchor="middle"
                >
                  {edge.label}
                </SvgText>
              </G>
            );
          })}
        </Svg>

        {nodes.map((node) => (
          <View
            key={node.id}
            style={[
              styles.node,
              {
                left: node.x - 55, top: node.y - 25,
                borderColor: colors[node.type as keyof typeof colors] || '#FFF',
                shadowColor: colors[node.type as keyof typeof colors] || '#FFF',
              },
            ]}
          >
            <Text style={styles.nodeText} numberOfLines={2}>{node.label}</Text>
          </View>
        ))}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    backgroundColor: 'rgba(255, 255, 255, 0.03)', borderRadius: 16, padding: 12, borderWidth: 1,
    borderColor: 'rgba(108, 92, 231, 0.15)', width: '100%', maxWidth: 350, alignSelf: 'center', marginVertical: 8
  },
  title: { fontSize: 13, fontWeight: '700', color: '#A29BFE', marginBottom: 8, textAlign: 'center' },
  graphWrapper: { width: '100%', height: 300, backgroundColor: '#070714', borderRadius: 12, position: 'relative', overflow: 'hidden' },
  node: { position: 'absolute', width: 110, height: 50, backgroundColor: '#12122C', borderWidth: 1.5, borderRadius: 8, justifyContent: 'center', alignItems: 'center', padding: 4 },
  nodeText: { color: '#FFFFFF', fontSize: 11, fontWeight: '600', textAlign: 'center' },
});
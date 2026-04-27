#!/usr/bin/env python3
"""
🚀 GRAPHIFY AUTO - Self-Contained Knowledge Graph Generator
============================================================
One-file solution to analyze any codebase with zero setup.

Usage: python graphify_auto.py

Features:
- Auto-installs graphify if missing
- Runs complete graph analysis pipeline
- Generates interactive HTML visualization
- Cleans up temporary files automatically
- Opens results in browser when done

Author: Presenz Team
"""

import sys
import subprocess
import json
import os
import webbrowser
from pathlib import Path


class GraphifyAuto:
    """Self-contained graphify pipeline with auto-installation"""
    
    def __init__(self):
        self.temp_files = []
        self.output_dir = Path('graphify-out')
        
    def print_header(self):
        """Print welcome banner"""
        print("\n" + "=" * 70)
        print("🚀 GRAPHIFY AUTO - Knowledge Graph Generator")
        print("=" * 70)
        print("Self-contained pipeline with auto-installation\n")
    
    def check_and_install_graphify(self):
        """Check if graphify is installed, install if missing"""
        print("[1/7] Checking graphify installation...")
        
        try:
            import graphify
            print("  ✓ graphify is already installed")
            return True
        except ImportError:
            print("  ⚠ graphify not found - installing now...")
            print("  ⏳ This may take a minute...")
            
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", "graphifyy", "-q"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                print("  ✓ graphify installed successfully!")
                return True
            except subprocess.CalledProcessError as e:
                print(f"  ❌ Failed to install graphify: {e}")
                print("\n  Please install manually: pip install graphifyy")
                return False
    
    def detect_files(self):
        """Detect and analyze project files"""
        print("\n[2/7] Detecting project files...")
        
        from graphify.detect import detect
        
        result = detect(Path('.'))
        
        print(f"  ✓ Found {result['total_files']} files (~{result['total_words']:,} words)")
        print(f"    • Code:   {len(result['files'].get('code', []))} files")
        print(f"    • Docs:   {len(result['files'].get('document', []))} files")
        print(f"    • Images: {len(result['files'].get('image', []))} files")
        
        if result['total_files'] == 0:
            print("\n  ❌ No supported files found in current directory")
            return None
            
        return result
    
    def extract_ast(self, detection_result):
        """Extract code structure using AST"""
        print("\n[3/7] Extracting code structure (AST)...")
        
        from graphify.extract import collect_files, extract
        
        code_files = []
        for f in detection_result.get('files', {}).get('code', []):
            if Path(f).is_dir():
                code_files.extend(collect_files(Path(f)))
            else:
                code_files.append(Path(f))
        
        if code_files:
            print(f"  ⏳ Processing {len(code_files)} code files...")
            ast_result = extract(code_files)
            print(f"  ✓ Extracted {len(ast_result['nodes'])} nodes, {len(ast_result['edges'])} edges")
            return ast_result
        else:
            print("  ⚠ No code files found - skipping AST extraction")
            return {'nodes': [], 'edges': [], 'input_tokens': 0, 'output_tokens': 0}
    
    def build_graph(self, ast_result):
        """Build knowledge graph from extraction results"""
        print("\n[4/7] Building knowledge graph...")
        
        from graphify.build import build_from_json
        
        extraction = {
            'nodes': ast_result['nodes'],
            'edges': ast_result['edges'],
            'hyperedges': [],
            'input_tokens': 0,
            'output_tokens': 0
        }
        
        G = build_from_json(extraction)
        
        if G.number_of_nodes() == 0:
            print("  ❌ Graph is empty - no nodes extracted")
            return None, extraction
        
        print(f"  ✓ Graph built: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
        return G, extraction
    
    def cluster_communities(self, G):
        """Detect communities in the graph"""
        print("\n[5/7] Detecting communities...")
        
        from graphify.cluster import cluster, score_all
        
        communities = cluster(G)
        cohesion = score_all(G, communities)
        
        print(f"  ✓ Found {len(communities)} communities")
        
        return communities, cohesion
    
    def analyze_graph(self, G, communities):
        """Analyze graph and generate insights"""
        print("\n[6/7] Analyzing graph structure...")
        
        from graphify.analyze import god_nodes, surprising_connections, suggest_questions
        
        gods = god_nodes(G)
        surprises = surprising_connections(G, communities)
        
        # Auto-label communities
        labels = {}
        for cid, nodes in communities.items():
            top_nodes = sorted(nodes, key=lambda n: G.degree(n), reverse=True)[:3]
            top_labels = [G.nodes[n].get('label', n).split('_')[-1] for n in top_nodes]
            labels[cid] = ' & '.join(top_labels[:2])
        
        questions = suggest_questions(G, communities, labels)
        
        print(f"  ✓ Analysis complete")
        print(f"    • God nodes: {len(gods)}")
        print(f"    • Surprising connections: {len(surprises)}")
        
        return gods, surprises, labels, questions
    
    def generate_outputs(self, G, communities, cohesion, labels, gods, surprises, 
                        questions, detection_result, extraction):
        """Generate all output files"""
        print("\n[7/7] Generating outputs...")
        
        from graphify.report import generate
        from graphify.export import to_json, to_html
        from graphify.detect import save_manifest
        
        # Create output directory
        self.output_dir.mkdir(exist_ok=True)
        
        # Generate report
        tokens = {'input': 0, 'output': 0}
        report = generate(G, communities, cohesion, labels, gods, surprises, 
                         detection_result, tokens, '.', suggested_questions=questions)
        
        report_path = self.output_dir / 'GRAPH_REPORT.md'
        report_path.write_text(report, encoding='utf-8')
        print(f"  ✓ GRAPH_REPORT.md")
        
        # Generate JSON
        json_path = str(self.output_dir / 'graph.json')
        to_json(G, communities, json_path)
        print(f"  ✓ graph.json")
        
        # Generate HTML visualization
        html_path = None
        if G.number_of_nodes() <= 5000:
            html_path = str(self.output_dir / 'graph.html')
            to_html(G, communities, html_path, community_labels=labels)
            print(f"  ✓ graph.html (interactive visualization)")
        else:
            print(f"  ⚠ Graph too large ({G.number_of_nodes()} nodes) - skipping HTML")
        
        # Save manifest
        save_manifest(detection_result['files'])
        
        return html_path
    
    def print_findings(self, G, gods, surprises, questions):
        """Print key findings to console"""
        print("\n" + "=" * 70)
        print("📊 KEY FINDINGS")
        print("=" * 70)
        
        # God Nodes
        print("\n🎯 God Nodes (Most Connected):")
        for i, node_data in enumerate(gods[:5], 1):
            if isinstance(node_data, dict):
                label = node_data.get('label', 'Unknown')
                degree = node_data.get('degree', 0)
                print(f"  {i}. {label} ({degree} connections)")
            elif isinstance(node_data, tuple) and len(node_data) == 2:
                node_id, degree = node_data
                label = G.nodes[node_id].get('label', node_id)
                print(f"  {i}. {label} ({degree} connections)")
            else:
                print(f"  {i}. {node_data}")
        
        # Surprising Connections
        if surprises:
            print("\n🔗 Surprising Connections:")
            for item in surprises[:3]:
                try:
                    if isinstance(item, dict):
                        src = item.get('source', '')
                        tgt = item.get('target', '')
                        src_label = G.nodes.get(src, {}).get('label', src)
                        tgt_label = G.nodes.get(tgt, {}).get('label', tgt)
                        print(f"  • {src_label} ↔ {tgt_label}")
                    elif isinstance(item, (list, tuple)) and len(item) >= 2:
                        src, tgt = item[0], item[1]
                        src_label = G.nodes.get(src, {}).get('label', src)
                        tgt_label = G.nodes.get(tgt, {}).get('label', tgt)
                        print(f"  • {src_label} ↔ {tgt_label}")
                except Exception:
                    continue
        
        # Suggested Questions
        if questions:
            print("\n💡 Suggested Questions:")
            for q in questions[:3]:
                print(f"  • {q}")
    
    def cleanup(self):
        """Remove temporary files"""
        temp_patterns = [
            '.graphify_detect.json',
            '.graphify_ast.json',
            '.graphify_python',
            '.graphify_detect_run.py',
            '.graphify_ast_extract.py',
            '.graphify_semantic.json',
            '.graphify_cached.json',
            '.graphify_uncached.txt'
        ]
        
        cleaned = 0
        for pattern in temp_patterns:
            path = Path(pattern)
            if path.exists():
                try:
                    path.unlink()
                    cleaned += 1
                except Exception:
                    pass
        
        if cleaned > 0:
            print(f"\n🧹 Cleaned up {cleaned} temporary file(s)")
    
    def open_in_browser(self, html_path):
        """Open HTML visualization in default browser"""
        if html_path and Path(html_path).exists():
            try:
                webbrowser.open(f'file://{Path(html_path).absolute()}')
                print(f"\n🌐 Opening visualization in browser...")
            except Exception as e:
                print(f"\n⚠ Could not auto-open browser: {e}")
                print(f"   Please open manually: {Path(html_path).absolute()}")
    
    def run(self):
        """Run the complete graphify pipeline"""
        try:
            self.print_header()
            
            # Step 1: Check/install graphify
            if not self.check_and_install_graphify():
                return 1
            
            # Step 2: Detect files
            detection_result = self.detect_files()
            if not detection_result:
                return 1
            
            # Step 3: Extract AST
            ast_result = self.extract_ast(detection_result)
            
            # Step 4: Build graph
            G, extraction = self.build_graph(ast_result)
            if G is None:
                return 1
            
            # Step 5: Cluster communities
            communities, cohesion = self.cluster_communities(G)
            
            # Step 6: Analyze
            gods, surprises, labels, questions = self.analyze_graph(G, communities)
            
            # Step 7: Generate outputs
            html_path = self.generate_outputs(
                G, communities, cohesion, labels, gods, surprises,
                questions, detection_result, extraction
            )
            
            # Print findings
            self.print_findings(G, gods, surprises, questions)
            
            # Success message
            print("\n" + "=" * 70)
            print("✅ GRAPHIFY COMPLETE!")
            print("=" * 70)
            print(f"\n📁 Outputs saved to: {self.output_dir.absolute()}")
            print("\n📄 Files generated:")
            print("  • graph.html - Interactive visualization")
            print("  • GRAPH_REPORT.md - Detailed analysis report")
            print("  • graph.json - Raw graph data")
            
            # Cleanup
            self.cleanup()
            
            # Open browser
            if html_path:
                self.open_in_browser(html_path)
            
            print("\n💡 Next steps:")
            print("  • Explore the interactive graph in your browser")
            print("  • Read GRAPH_REPORT.md for detailed insights")
            print("  • Query: python -m graphify query \"<your question>\"")
            print()
            
            return 0
            
        except KeyboardInterrupt:
            print("\n\n⚠ Interrupted by user")
            self.cleanup()
            return 130
        except Exception as e:
            print(f"\n❌ Error: {e}")
            import traceback
            traceback.print_exc()
            self.cleanup()
            return 1


def main():
    """Entry point"""
    pipeline = GraphifyAuto()
    return pipeline.run()


if __name__ == "__main__":
    sys.exit(main())

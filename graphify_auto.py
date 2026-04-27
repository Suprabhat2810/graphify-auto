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
import argparse
from pathlib import Path
from collections import defaultdict


class GraphifyAuto:
    """Self-contained graphify pipeline with auto-installation"""
    
    DEPTH_LEVELS = {
        'quick': {
            'name': 'Quick Analysis',
            'description': 'Fast overview - basic structure only',
            'show_all_gods': False,
            'show_isolated': False,
            'show_bridges': False,
            'show_leaves': False,
            'detailed_communities': False,
            'dependency_analysis': False,
            'max_findings': 5
        },
        'standard': {
            'name': 'Standard Analysis',
            'description': 'Balanced - key insights and metrics',
            'show_all_gods': False,
            'show_isolated': True,
            'show_bridges': True,
            'show_leaves': False,
            'detailed_communities': True,
            'dependency_analysis': False,
            'max_findings': 10
        },
        'deep': {
            'name': 'Deep Analysis',
            'description': 'Comprehensive - all nodes and connections',
            'show_all_gods': True,
            'show_isolated': True,
            'show_bridges': True,
            'show_leaves': True,
            'detailed_communities': True,
            'dependency_analysis': True,
            'max_findings': 20
        },
        'full': {
            'name': 'Full Analysis',
            'description': 'Complete - every detail, loophole detection',
            'show_all_gods': True,
            'show_isolated': True,
            'show_bridges': True,
            'show_leaves': True,
            'detailed_communities': True,
            'dependency_analysis': True,
            'max_findings': None  # Show all
        }
    }
    
    def __init__(self, depth='standard'):
        self.temp_files = []
        self.output_dir = Path('graphify-out')
        self.depth = depth
        self.config = self.DEPTH_LEVELS.get(depth, self.DEPTH_LEVELS['standard'])
        
    def print_header(self):
        """Print welcome banner"""
        print("\n" + "=" * 70)
        print("🚀 GRAPHIFY AUTO - Knowledge Graph Generator")
        print("=" * 70)
        print("Self-contained pipeline with auto-installation")
        print(f"Analysis Depth: {self.config['name']} - {self.config['description']}\n")
    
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
    
    def analyze_all_nodes(self, G):
        """Comprehensive node analysis for deep/full modes"""
        print("\n[6.1/7] Performing comprehensive node analysis...")
        
        all_nodes = []
        isolated_nodes = []
        bridge_nodes = []
        leaf_nodes = []
        
        # Calculate betweenness centrality for bridge detection
        try:
            import networkx as nx
            betweenness = nx.betweenness_centrality(G)
        except:
            betweenness = {}
        
        for node_id in G.nodes():
            degree = G.degree(node_id)
            node_data = G.nodes[node_id]
            label = node_data.get('label', node_id)
            node_type = node_data.get('type', 'unknown')
            
            node_info = {
                'id': node_id,
                'label': label,
                'type': node_type,
                'degree': degree,
                'betweenness': betweenness.get(node_id, 0)
            }
            
            all_nodes.append(node_info)
            
            # Categorize nodes
            if degree <= 1:
                isolated_nodes.append(node_info)
            if degree == 1:
                leaf_nodes.append(node_info)
            if betweenness.get(node_id, 0) > 0.01:  # High betweenness = bridge
                bridge_nodes.append(node_info)
        
        # Sort by degree
        all_nodes.sort(key=lambda x: x['degree'], reverse=True)
        isolated_nodes.sort(key=lambda x: x['degree'])
        bridge_nodes.sort(key=lambda x: x['betweenness'], reverse=True)
        
        print(f"  ✓ Analyzed {len(all_nodes)} nodes")
        print(f"    • Isolated/weak: {len(isolated_nodes)}")
        print(f"    • Bridge nodes: {len(bridge_nodes)}")
        print(f"    • Leaf nodes: {len(leaf_nodes)}")
        
        return {
            'all': all_nodes,
            'isolated': isolated_nodes,
            'bridges': bridge_nodes,
            'leaves': leaf_nodes
        }
    
    def analyze_dependencies(self, G):
        """Analyze dependency chains and circular dependencies"""
        print("\n[6.2/7] Analyzing dependencies and chains...")
        
        dependency_chains = []
        circular_deps = []
        
        try:
            import networkx as nx
            
            # Find cycles (circular dependencies)
            try:
                cycles = list(nx.simple_cycles(G))
                for cycle in cycles[:10]:  # Limit to first 10
                    if len(cycle) >= 2:
                        cycle_labels = [G.nodes[n].get('label', n) for n in cycle]
                        circular_deps.append(cycle_labels)
            except:
                pass
            
            # Find longest paths (dependency chains)
            try:
                # Sample some paths
                nodes = list(G.nodes())[:20]  # Sample first 20 nodes
                for source in nodes:
                    for target in nodes:
                        if source != target:
                            try:
                                paths = list(nx.all_simple_paths(G, source, target, cutoff=5))
                                for path in paths[:3]:  # Top 3 paths per pair
                                    if len(path) >= 3:
                                        path_labels = [G.nodes[n].get('label', n) for n in path]
                                        dependency_chains.append(path_labels)
                            except:
                                continue
            except:
                pass
                
        except Exception as e:
            print(f"  ⚠ Dependency analysis limited: {e}")
        
        # Sort by length
        dependency_chains.sort(key=len, reverse=True)
        
        print(f"  ✓ Found {len(circular_deps)} circular dependencies")
        print(f"  ✓ Found {len(dependency_chains)} dependency chains")
        
        return {
            'chains': dependency_chains[:20],  # Top 20 chains
            'circular': circular_deps
        }
    
    def analyze_modules(self, G, communities):
        """Analyze module-level structure"""
        print("\n[6.3/7] Analyzing module structure...")
        
        module_stats = {}
        
        for cid, nodes in communities.items():
            # Group by file/module
            files = defaultdict(list)
            for node_id in nodes:
                node_data = G.nodes[node_id]
                file_path = node_data.get('file', 'unknown')
                files[file_path].append(node_data.get('label', node_id))
            
            module_stats[cid] = {
                'size': len(nodes),
                'files': len(files),
                'functions': [G.nodes[n].get('label', n) for n in nodes]
            }
        
        print(f"  ✓ Analyzed {len(module_stats)} modules/communities")
        
        return module_stats
    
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
    
    def print_findings(self, G, gods, surprises, questions, node_analysis=None, 
                      dep_analysis=None, module_stats=None):
        """Print key findings to console based on depth configuration"""
        print("\n" + "=" * 70)
        print("📊 KEY FINDINGS")
        print("=" * 70)
        
        max_items = self.config['max_findings']
        
        # God Nodes
        god_count = len(gods) if self.config['show_all_gods'] else min(5, len(gods))
        print(f"\n🎯 God Nodes - Most Connected ({god_count} of {len(gods)} total):")
        
        for i, node_data in enumerate(gods[:god_count], 1):
            if isinstance(node_data, dict):
                label = node_data.get('label', 'Unknown')
                degree = node_data.get('degree', 0)
                node_type = node_data.get('type', '')
                type_str = f" [{node_type}]" if node_type and self.config['show_all_gods'] else ""
                print(f"  {i}. {label} ({degree} connections){type_str}")
            elif isinstance(node_data, tuple) and len(node_data) == 2:
                node_id, degree = node_data
                label = G.nodes[node_id].get('label', node_id)
                print(f"  {i}. {label} ({degree} connections)")
            else:
                print(f"  {i}. {node_data}")
        
        # Isolated Nodes (if enabled)
        if self.config['show_isolated'] and node_analysis:
            isolated = node_analysis['isolated']
            if isolated:
                print(f"\n⚠️  Isolated/Weak Nodes ({len(isolated)} total):")
                show_count = min(10, len(isolated)) if max_items else len(isolated)
                for node in isolated[:show_count]:
                    print(f"  • {node['label']} ({node['degree']} connection{'s' if node['degree'] != 1 else ''})")
                if len(isolated) > show_count:
                    print(f"  ... and {len(isolated) - show_count} more")
        
        # Bridge Nodes (if enabled)
        if self.config['show_bridges'] and node_analysis:
            bridges = node_analysis['bridges']
            if bridges:
                print(f"\n🌉 Bridge Nodes - Cross-Module Connectors ({len(bridges)} total):")
                show_count = min(10, len(bridges)) if max_items else len(bridges)
                for node in bridges[:show_count]:
                    print(f"  • {node['label']} (betweenness: {node['betweenness']:.3f})")
                if len(bridges) > show_count:
                    print(f"  ... and {len(bridges) - show_count} more")
        
        # Leaf Nodes (if enabled)
        if self.config['show_leaves'] and node_analysis:
            leaves = node_analysis['leaves']
            if leaves:
                print(f"\n🍃 Leaf Nodes - Endpoints ({len(leaves)} total):")
                show_count = min(10, len(leaves)) if max_items else len(leaves)
                for node in leaves[:show_count]:
                    print(f"  • {node['label']}")
                if len(leaves) > show_count:
                    print(f"  ... and {len(leaves) - show_count} more")
        
        # Surprising Connections
        if surprises:
            surprise_count = len(surprises) if max_items is None else min(max_items or 3, len(surprises))
            print(f"\n🔗 Surprising Connections ({surprise_count} of {len(surprises)} total):")
            for item in surprises[:surprise_count]:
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
        
        # Dependency Analysis (if enabled)
        if self.config['dependency_analysis'] and dep_analysis:
            # Circular Dependencies
            circular = dep_analysis['circular']
            if circular:
                print(f"\n🔄 Circular Dependencies Detected ({len(circular)} total):")
                show_count = min(5, len(circular)) if max_items else len(circular)
                for cycle in circular[:show_count]:
                    cycle_str = ' → '.join(cycle[:4])
                    if len(cycle) > 4:
                        cycle_str += f" ... ({len(cycle)} nodes)"
                    print(f"  • {cycle_str}")
            
            # Dependency Chains
            chains = dep_analysis['chains']
            if chains:
                print(f"\n⛓️  Longest Dependency Chains ({len(chains)} found):")
                show_count = min(5, len(chains)) if max_items else len(chains)
                for chain in chains[:show_count]:
                    chain_str = ' → '.join(chain[:5])
                    if len(chain) > 5:
                        chain_str += f" ... ({len(chain)} steps)"
                    print(f"  • {chain_str}")
        
        # Module Statistics (if detailed communities enabled)
        if self.config['detailed_communities'] and module_stats:
            print(f"\n📦 Module/Community Overview ({len(module_stats)} total):")
            # Show top 5 largest modules
            sorted_modules = sorted(module_stats.items(), key=lambda x: x[1]['size'], reverse=True)
            for cid, stats in sorted_modules[:5]:
                print(f"  • Community {cid}: {stats['size']} nodes, {stats['files']} files")
                if self.depth == 'full':
                    # Show all functions in full mode
                    for func in stats['functions'][:10]:
                        print(f"      - {func}")
                    if len(stats['functions']) > 10:
                        print(f"      ... and {len(stats['functions']) - 10} more")
        
        # Suggested Questions
        if questions:
            question_count = 3 if max_items else len(questions)
            print(f"\n💡 Suggested Questions:")
            for q in questions[:question_count]:
                if isinstance(q, dict):
                    print(f"  • {q.get('question', q)}")
                else:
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
            
            # Additional analysis based on depth
            node_analysis = None
            dep_analysis = None
            module_stats = None
            
            if self.depth in ['deep', 'full']:
                node_analysis = self.analyze_all_nodes(G)
            
            if self.config['dependency_analysis']:
                dep_analysis = self.analyze_dependencies(G)
            
            if self.config['detailed_communities']:
                module_stats = self.analyze_modules(G, communities)
            
            # Step 7: Generate outputs
            html_path = self.generate_outputs(
                G, communities, cohesion, labels, gods, surprises,
                questions, detection_result, extraction
            )
            
            # Print findings
            self.print_findings(G, gods, surprises, questions, 
                              node_analysis, dep_analysis, module_stats)
            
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
    parser = argparse.ArgumentParser(
        description='🚀 Graphify Auto - Self-Contained Knowledge Graph Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Analysis Depth Levels:
  quick     - Fast overview, basic structure only (5 top findings)
  standard  - Balanced analysis with key insights (10 top findings) [DEFAULT]
  deep      - Comprehensive analysis of all nodes and connections (20 top findings)
  full      - Complete analysis with every detail and loophole detection (unlimited)

Examples:
  python graphify_auto.py                    # Standard analysis
  python graphify_auto.py --depth quick      # Quick overview
  python graphify_auto.py --depth full       # Complete deep dive
  python graphify_auto.py -d deep            # Deep analysis (short form)
        '''
    )
    
    parser.add_argument(
        '--depth', '-d',
        choices=['quick', 'standard', 'deep', 'full'],
        default='standard',
        help='Analysis depth level (default: standard)'
    )
    
    args = parser.parse_args()
    
    pipeline = GraphifyAuto(depth=args.depth)
    return pipeline.run()


if __name__ == "__main__":
    sys.exit(main())

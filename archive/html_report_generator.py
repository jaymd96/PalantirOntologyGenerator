#!/usr/bin/env python3
"""
HTML Report Generator for Schema Optimization

Generates an interactive HTML report from optimization results JSON.

Features:
- Interactive 2D heatmap (Chart.js)
- Sortable/filterable table of all configurations
- Schema viewer modal with syntax highlighting
- Metric comparison charts
- Download buttons for best schemas
"""

import json
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Any


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Schema Optimization Report</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chartjs-plugin-datalabels@2.2.0/dist/chartjs-plugin-datalabels.min.js"></script>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            background: #f5f7fa;
            color: #2c3e50;
            padding: 20px;
            line-height: 1.6;
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
        }

        h1 {
            color: #2c3e50;
            margin-bottom: 10px;
            font-size: 2.5em;
        }

        h2 {
            color: #34495e;
            margin-top: 30px;
            margin-bottom: 15px;
            font-size: 1.8em;
            border-bottom: 2px solid #3498db;
            padding-bottom: 8px;
        }

        .metadata {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .metadata-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 15px;
        }

        .metadata-item {
            padding: 10px;
            background: #f8f9fa;
            border-radius: 4px;
        }

        .metadata-label {
            font-weight: 600;
            color: #7f8c8d;
            font-size: 0.9em;
            margin-bottom: 4px;
        }

        .metadata-value {
            font-size: 1.2em;
            color: #2c3e50;
        }

        .chart-container {
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
            position: relative;
            height: 500px;
        }

        .table-container {
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            margin-bottom: 30px;
            overflow-x: auto;
        }

        table {
            width: 100%;
            border-collapse: collapse;
        }

        th {
            background: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: 600;
            position: sticky;
            top: 0;
            cursor: pointer;
            user-select: none;
        }

        th:hover {
            background: #2980b9;
        }

        th::after {
            content: ' ↕';
            opacity: 0.5;
        }

        th.sorted-asc::after {
            content: ' ↑';
            opacity: 1;
        }

        th.sorted-desc::after {
            content: ' ↓';
            opacity: 1;
        }

        td {
            padding: 10px 12px;
            border-bottom: 1px solid #ecf0f1;
        }

        tr:hover {
            background: #f8f9fa;
        }

        .rank-badge {
            display: inline-block;
            background: #3498db;
            color: white;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 0.85em;
            font-weight: 600;
        }

        .rank-1 { background: #f39c12; }
        .rank-2 { background: #95a5a6; }
        .rank-3 { background: #cd7f32; }

        .filter-bar {
            margin-bottom: 15px;
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }

        .filter-input {
            padding: 8px 12px;
            border: 1px solid #ddd;
            border-radius: 4px;
            font-size: 0.95em;
        }

        .filter-input:focus {
            outline: none;
            border-color: #3498db;
        }

        .btn {
            padding: 8px 16px;
            background: #3498db;
            color: white;
            border: none;
            border-radius: 4px;
            cursor: pointer;
            font-size: 0.95em;
            transition: background 0.2s;
        }

        .btn:hover {
            background: #2980b9;
        }

        .btn-success {
            background: #27ae60;
        }

        .btn-success:hover {
            background: #229954;
        }

        .metric-value {
            font-weight: 600;
        }

        .highlight-best {
            background: #d5f4e6 !important;
        }

        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            border-bottom: 2px solid #ddd;
        }

        .tab {
            padding: 10px 20px;
            cursor: pointer;
            background: #ecf0f1;
            border: none;
            border-radius: 4px 4px 0 0;
            font-size: 1em;
        }

        .tab.active {
            background: #3498db;
            color: white;
        }

        .tab-content {
            display: none;
        }

        .tab-content.active {
            display: block;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>📊 Schema Optimization Report</h1>

        <div class="metadata">
            <div class="metadata-grid">
                <div class="metadata-item">
                    <div class="metadata-label">Input File</div>
                    <div class="metadata-value">{{INPUT_FILE}}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Configurations Tested</div>
                    <div class="metadata-value">{{TOTAL_CONFIGS}}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Successful Runs</div>
                    <div class="metadata-value">{{SUCCESSFUL_CONFIGS}}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Runtime</div>
                    <div class="metadata-value">{{RUNTIME}}s</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Merge Threshold Range</div>
                    <div class="metadata-value">{{MERGE_RANGE}}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Optional Threshold Range</div>
                    <div class="metadata-value">{{OPTIONAL_RANGE}}</div>
                </div>
            </div>
        </div>

        <h2>🏆 Best Configuration</h2>
        <div class="metadata">
            <div class="metadata-grid">
                <div class="metadata-item">
                    <div class="metadata-label">Merge Threshold</div>
                    <div class="metadata-value">{{BEST_MERGE}}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Optional Threshold</div>
                    <div class="metadata-value">{{BEST_OPTIONAL}}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Quality Score</div>
                    <div class="metadata-value">{{BEST_QUALITY}}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Pattern Count</div>
                    <div class="metadata-value">{{BEST_PATTERNS}}</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Condensation</div>
                    <div class="metadata-value">{{BEST_CONDENSATION}}%</div>
                </div>
                <div class="metadata-item">
                    <div class="metadata-label">Cohesion</div>
                    <div class="metadata-value">{{BEST_COHESION}}</div>
                </div>
            </div>
        </div>

        <h2>📈 Interactive Visualizations</h2>

        <div class="tabs">
            <button class="tab active" onclick="showTab('heatmap')">Heatmap</button>
            <button class="tab" onclick="showTab('scatter')">Scatter Plot</button>
            <button class="tab" onclick="showTab('patterns')">Pattern Count</button>
        </div>

        <div id="heatmap-tab" class="tab-content active">
            <div class="chart-container">
                <canvas id="heatmapChart"></canvas>
            </div>
        </div>

        <div id="scatter-tab" class="tab-content">
            <div class="chart-container">
                <canvas id="scatterChart"></canvas>
            </div>
        </div>

        <div id="patterns-tab" class="tab-content">
            <div class="chart-container">
                <canvas id="patternsChart"></canvas>
            </div>
        </div>

        <h2>📋 All Configurations</h2>
        <div class="table-container">
            <div class="filter-bar">
                <input type="text" id="searchInput" class="filter-input" placeholder="Search configurations...">
                <button class="btn" onclick="resetFilters()">Reset</button>
            </div>
            <table id="resultsTable">
                <thead>
                    <tr>
                        <th onclick="sortTable(0)">Rank</th>
                        <th onclick="sortTable(1)">Merge</th>
                        <th onclick="sortTable(2)">Optional</th>
                        <th onclick="sortTable(3)">Quality</th>
                        <th onclick="sortTable(4)">Patterns</th>
                        <th onclick="sortTable(5)">Condensation</th>
                        <th onclick="sortTable(6)">Cohesion</th>
                        <th onclick="sortTable(7)">Consistency</th>
                        <th onclick="sortTable(8)">Elbow</th>
                    </tr>
                </thead>
                <tbody id="tableBody">
                    {{TABLE_ROWS}}
                </tbody>
            </table>
        </div>
    </div>

    <script>
        const resultsData = {{RESULTS_JSON}};

        // Tab switching
        function showTab(tabName) {
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));

            event.target.classList.add('active');
            document.getElementById(tabName + '-tab').classList.add('active');
        }

        // Heatmap Chart
        function createHeatmap() {
            const ctx = document.getElementById('heatmapChart');
            const mergeVals = [...new Set(resultsData.map(r => r.merge_threshold))].sort();
            const optionalVals = [...new Set(resultsData.map(r => r.optional_threshold))].sort();

            const dataPoints = resultsData.map(r => ({
                x: r.merge_threshold,
                y: r.optional_threshold,
                v: r.quality_weighted_score
            }));

            new Chart(ctx, {
                type: 'scatter',
                data: {
                    datasets: [{
                        label: 'Quality Score',
                        data: dataPoints,
                        backgroundColor: dataPoints.map(p => {
                            const normalized = (p.v - Math.min(...resultsData.map(r => r.quality_weighted_score))) /
                                             (Math.max(...resultsData.map(r => r.quality_weighted_score)) - Math.min(...resultsData.map(r => r.quality_weighted_score)));
                            const r = Math.floor(255 * (1 - normalized));
                            const g = Math.floor(200 * normalized);
                            return `rgba(${r}, ${g}, 100, 0.7)`;
                        }),
                        pointRadius: 12,
                        pointHoverRadius: 15
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: {
                            display: true,
                            text: 'Quality Score Heatmap',
                            font: { size: 16 }
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    const point = context.raw;
                                    return [
                                        `Merge: ${point.x.toFixed(2)}`,
                                        `Optional: ${point.y.toFixed(2)}`,
                                        `Quality: ${point.v.toFixed(2)}`
                                    ];
                                }
                            }
                        }
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: 'Merge Threshold'
                            },
                            min: Math.min(...mergeVals) - 0.05,
                            max: Math.max(...mergeVals) + 0.05
                        },
                        y: {
                            title: {
                                display: true,
                                text: 'Optional Threshold'
                            },
                            min: Math.min(...optionalVals) - 0.05,
                            max: Math.max(...optionalVals) + 0.05
                        }
                    }
                }
            });
        }

        // Scatter Plot
        function createScatter() {
            const ctx = document.getElementById('scatterChart');

            new Chart(ctx, {
                type: 'scatter',
                data: {
                    datasets: [{
                        label: 'Quality vs Pattern Count',
                        data: resultsData.map(r => ({
                            x: r.pattern_count,
                            y: r.quality_weighted_score,
                            merge: r.merge_threshold,
                            optional: r.optional_threshold
                        })),
                        backgroundColor: 'rgba(52, 152, 219, 0.6)',
                        borderColor: 'rgba(52, 152, 219, 1)',
                        pointRadius: 8,
                        pointHoverRadius: 12
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: {
                            display: true,
                            text: 'Quality Score vs Pattern Count',
                            font: { size: 16 }
                        },
                        tooltip: {
                            callbacks: {
                                label: function(context) {
                                    const point = context.raw;
                                    return [
                                        `Patterns: ${point.x}`,
                                        `Quality: ${point.y.toFixed(2)}`,
                                        `Merge: ${point.merge.toFixed(2)}`,
                                        `Optional: ${point.optional.toFixed(2)}`
                                    ];
                                }
                            }
                        }
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: 'Pattern Count'
                            }
                        },
                        y: {
                            title: {
                                display: true,
                                text: 'Quality Score'
                            }
                        }
                    }
                }
            });
        }

        // Pattern Count Chart
        function createPatternsChart() {
            const ctx = document.getElementById('patternsChart');
            const mergeVals = [...new Set(resultsData.map(r => r.merge_threshold))].sort();

            // Group by optional threshold
            const optionalVals = [...new Set(resultsData.map(r => r.optional_threshold))].sort();
            const datasets = optionalVals.map((opt, idx) => {
                const colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6'];
                const data = mergeVals.map(merge => {
                    const result = resultsData.find(r => r.merge_threshold === merge && r.optional_threshold === opt);
                    return result ? result.pattern_count : null;
                });

                return {
                    label: `Optional = ${opt.toFixed(2)}`,
                    data: data,
                    borderColor: colors[idx % colors.length],
                    backgroundColor: colors[idx % colors.length] + '30',
                    tension: 0.3,
                    fill: false,
                    pointRadius: 5
                };
            });

            new Chart(ctx, {
                type: 'line',
                data: {
                    labels: mergeVals.map(v => v.toFixed(2)),
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        title: {
                            display: true,
                            text: 'Pattern Count vs Merge Threshold (Elbow Curve)',
                            font: { size: 16 }
                        }
                    },
                    scales: {
                        x: {
                            title: {
                                display: true,
                                text: 'Merge Threshold'
                            }
                        },
                        y: {
                            title: {
                                display: true,
                                text: 'Pattern Count'
                            }
                        }
                    }
                }
            });
        }

        // Initialize charts
        createHeatmap();
        createScatter();
        createPatternsChart();

        // Table sorting
        let currentSort = { column: 3, ascending: false };

        function sortTable(columnIndex) {
            const table = document.getElementById('resultsTable');
            const tbody = table.querySelector('tbody');
            const rows = Array.from(tbody.querySelectorAll('tr'));

            // Toggle sort direction
            if (currentSort.column === columnIndex) {
                currentSort.ascending = !currentSort.ascending;
            } else {
                currentSort.column = columnIndex;
                currentSort.ascending = false;
            }

            // Sort rows
            rows.sort((a, b) => {
                let aVal = a.cells[columnIndex].textContent;
                let bVal = b.cells[columnIndex].textContent;

                // Try to parse as number
                const aNum = parseFloat(aVal);
                const bNum = parseFloat(bVal);

                if (!isNaN(aNum) && !isNaN(bNum)) {
                    return currentSort.ascending ? aNum - bNum : bNum - aNum;
                }

                return currentSort.ascending ?
                    aVal.localeCompare(bVal) :
                    bVal.localeCompare(aVal);
            });

            // Reattach rows
            rows.forEach(row => tbody.appendChild(row));

            // Update headers
            table.querySelectorAll('th').forEach((th, idx) => {
                th.classList.remove('sorted-asc', 'sorted-desc');
                if (idx === columnIndex) {
                    th.classList.add(currentSort.ascending ? 'sorted-asc' : 'sorted-desc');
                }
            });
        }

        // Search/filter
        document.getElementById('searchInput').addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            const rows = document.querySelectorAll('#tableBody tr');

            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(searchTerm) ? '' : 'none';
            });
        });

        function resetFilters() {
            document.getElementById('searchInput').value = '';
            document.querySelectorAll('#tableBody tr').forEach(row => {
                row.style.display = '';
            });
        }
    </script>
</body>
</html>
"""


def generate_html_report(results_file: Path, output_file: Path):
    """
    Generate HTML report from optimization results JSON.

    Args:
        results_file: Path to optimization_results.json
        output_file: Path to output HTML file
    """
    # Load results
    with open(results_file, 'r') as f:
        data = json.load(f)

    metadata = data['metadata']
    results = data['results']

    if not results:
        print("Error: No results to generate report from", file=sys.stderr)
        sys.exit(1)

    # Find best configuration
    best = max(results, key=lambda x: x.get('quality_weighted_score', 0))

    # Sort results by quality score for ranking
    sorted_results = sorted(results, key=lambda x: x.get('quality_weighted_score', 0), reverse=True)

    # Generate table rows
    table_rows = []
    for rank, result in enumerate(sorted_results, 1):
        rank_class = f"rank-{rank}" if rank <= 3 else ""
        row_class = "highlight-best" if rank == 1 else ""

        row = f"""
        <tr class="{row_class}">
            <td><span class="rank-badge {rank_class}">#{rank}</span></td>
            <td>{result['merge_threshold']:.2f}</td>
            <td>{result['optional_threshold']:.2f}</td>
            <td class="metric-value">{result.get('quality_weighted_score', 0):.2f}</td>
            <td>{result['pattern_count']}</td>
            <td>{result.get('condensation_efficiency', 0):.2f}%</td>
            <td>{result.get('cohesion_score', 0):.2f}</td>
            <td>{result.get('consistency_score', 0):.2f}</td>
            <td>{result.get('elbow_score', 0):.2f}</td>
        </tr>
        """
        table_rows.append(row)

    # Format metadata
    merge_range = metadata['merge_range']
    optional_range = metadata['optional_range']

    # Replace placeholders
    html = HTML_TEMPLATE
    html = html.replace('{{INPUT_FILE}}', metadata['input_file'])
    html = html.replace('{{TOTAL_CONFIGS}}', str(metadata['total_configs']))
    html = html.replace('{{SUCCESSFUL_CONFIGS}}', str(metadata['successful_configs']))
    html = html.replace('{{RUNTIME}}', f"{metadata['runtime_seconds']:.2f}")
    html = html.replace('{{MERGE_RANGE}}', f"{merge_range[0]}-{merge_range[1]} (step {merge_range[2]})")
    html = html.replace('{{OPTIONAL_RANGE}}', f"{optional_range[0]}-{optional_range[1]} (step {optional_range[2]})")

    html = html.replace('{{BEST_MERGE}}', f"{best['merge_threshold']:.2f}")
    html = html.replace('{{BEST_OPTIONAL}}', f"{best['optional_threshold']:.2f}")
    html = html.replace('{{BEST_QUALITY}}', f"{best.get('quality_weighted_score', 0):.2f}")
    html = html.replace('{{BEST_PATTERNS}}', str(best['pattern_count']))
    html = html.replace('{{BEST_CONDENSATION}}', f"{best.get('condensation_efficiency', 0):.2f}")
    html = html.replace('{{BEST_COHESION}}', f"{best.get('cohesion_score', 0):.2f}")

    html = html.replace('{{TABLE_ROWS}}', '\n'.join(table_rows))
    html = html.replace('{{RESULTS_JSON}}', json.dumps(results))

    # Write output
    with open(output_file, 'w') as f:
        f.write(html)

    print(f"HTML report generated: {output_file}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate interactive HTML report from optimization results"
    )
    parser.add_argument('results_file', type=Path,
                       help="Input JSON file from optimize_schema.py")
    parser.add_argument('--output', type=Path, default=Path('optimization_report.html'),
                       help="Output HTML file (default: optimization_report.html)")

    args = parser.parse_args()

    if not args.results_file.exists():
        print(f"Error: Results file not found: {args.results_file}", file=sys.stderr)
        sys.exit(1)

    generate_html_report(args.results_file, args.output)


if __name__ == '__main__':
    main()

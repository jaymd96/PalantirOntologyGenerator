#!/usr/bin/env python3
"""
Schema Optimization Tool

Performs grid search over merge_threshold and optional_threshold parameters
to find optimal schema condensation configurations based on multiple quality metrics.

Uses 5 quality metrics:
1. Elbow Detection Score - Finds "zero acceleration" point
2. Semantic Cohesion Score - Measures field consistency
3. Field Type Consistency Score - Detects over-merging
4. Condensation Efficiency - Simple reduction ratio
5. Quality-Weighted Score - Composite metric

Output:
- ASCII visualizations (elbow curve, heatmap)
- JSON results file with all configurations
- Top recommendations by each metric
- Optional HTML interactive report
"""

import json
import sys
import subprocess
import argparse
from pathlib import Path
from typing import Dict, List, Tuple, Any
from collections import defaultdict
import time

# Import our metrics calculator
from optimization_metrics import MetricsCalculator, TypePattern


def generate_grid(
    merge_start: float = 0.5,
    merge_end: float = 0.95,
    merge_step: float = 0.05,
    optional_start: float = 0.7,
    optional_end: float = 0.95,
    optional_step: float = 0.05
) -> List[Tuple[float, float]]:
    """
    Generate grid of (merge_threshold, optional_threshold) combinations.

    Args:
        merge_start: Starting merge threshold
        merge_end: Ending merge threshold (inclusive)
        merge_step: Step size for merge threshold
        optional_start: Starting optional threshold
        optional_end: Ending optional threshold (inclusive)
        optional_step: Step size for optional threshold

    Returns:
        List of (merge, optional) tuples
    """
    configs = []
    merge_val = merge_start
    while merge_val <= merge_end + 0.001:  # Add small epsilon for float comparison
        optional_val = optional_start
        while optional_val <= optional_end + 0.001:
            configs.append((round(merge_val, 2), round(optional_val, 2)))
            optional_val += optional_step
        merge_val += merge_step
    return configs


def run_condense_schema(
    input_file: Path,
    merge_threshold: float,
    optional_threshold: float
) -> Dict[str, Any]:
    """
    Run condense_schema.py with specified parameters and return JSON output.

    Args:
        input_file: Path to input JSON file
        merge_threshold: Merge threshold parameter
        optional_threshold: Optional threshold parameter

    Returns:
        Parsed JSON output from condense_schema.py

    Raises:
        RuntimeError: If condense_schema.py fails
    """
    cmd = [
        'python3',
        'condense_schema.py',
        str(input_file),
        '--merge-threshold', str(merge_threshold),
        '--optional-threshold', str(optional_threshold),
        '--format', 'json',
        '--quiet'
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            timeout=120  # 2 minute timeout
        )
        return json.loads(result.stdout)
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"condense_schema.py failed: {e.stderr}")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse JSON output: {e}")
    except subprocess.TimeoutExpired:
        raise RuntimeError("condense_schema.py timed out after 2 minutes")


def create_type_patterns(patterns_data: List[Dict]) -> List[TypePattern]:
    """
    Convert JSON pattern data to TypePattern objects for metrics calculation.

    Args:
        patterns_data: List of pattern dicts from condense_schema JSON output

    Returns:
        List of TypePattern instances
    """
    type_patterns = []

    for pattern_dict in patterns_data:
        pattern = TypePattern(pattern_dict)
        type_patterns.append(pattern)

    return type_patterns


def print_progress_bar(current: int, total: int, width: int = 40):
    """Print a simple ASCII progress bar"""
    filled = int(width * current / total)
    bar = '█' * filled + '░' * (width - filled)
    percent = 100 * current / total
    print(f'\r[{bar}] {percent:.1f}% ({current}/{total})', end='', flush=True)


def ascii_elbow_curve(results: List[Dict], width: int = 60, height: int = 20) -> str:
    """
    Generate ASCII art elbow curve showing pattern count vs merge threshold.

    Groups by optional_threshold and shows multiple curves.
    """
    # Group by optional threshold
    by_optional = defaultdict(list)
    for result in results:
        opt = result['optional_threshold']
        by_optional[opt].append((result['merge_threshold'], result['pattern_count']))

    if not by_optional:
        return "No data for elbow curve"

    # Get data range
    all_merge_vals = [r['merge_threshold'] for r in results]
    all_pattern_counts = [r['pattern_count'] for r in results]

    min_merge = min(all_merge_vals)
    max_merge = max(all_merge_vals)
    min_patterns = min(all_pattern_counts)
    max_patterns = max(all_pattern_counts)

    # Handle edge case where all pattern counts are the same
    if max_patterns == min_patterns:
        return "\nElbow curve: All configurations have the same pattern count (" + str(min_patterns) + ")"

    if max_merge == min_merge:
        return "\nElbow curve: Only one merge threshold tested"

    # Build chart
    lines = []
    lines.append("\n" + "=" * (width + 20))
    lines.append("ELBOW CURVE: Pattern Count vs Merge Threshold")
    lines.append("=" * (width + 20))

    # Only show first 3 optional thresholds to avoid clutter
    optional_thresholds = sorted(by_optional.keys())[:3]
    symbols = ['●', '○', '◆']

    for i, opt_threshold in enumerate(optional_thresholds):
        points = sorted(by_optional[opt_threshold], key=lambda x: x[0])
        symbol = symbols[i % len(symbols)]

        # Create plot grid
        grid = [[' ' for _ in range(width)] for _ in range(height)]

        # Plot points
        for merge_val, pattern_count in points:
            # Normalize to grid coordinates
            x = int((merge_val - min_merge) / (max_merge - min_merge) * (width - 1))
            y = height - 1 - int((pattern_count - min_patterns) / (max_patterns - min_patterns) * (height - 1))

            if 0 <= x < width and 0 <= y < height:
                grid[y][x] = symbol

        # Draw connecting lines (simple)
        for j in range(len(points) - 1):
            x1 = int((points[j][0] - min_merge) / (max_merge - min_merge) * (width - 1))
            x2 = int((points[j+1][0] - min_merge) / (max_merge - min_merge) * (width - 1))
            y1 = height - 1 - int((points[j][1] - min_patterns) / (max_patterns - min_patterns) * (height - 1))
            y2 = height - 1 - int((points[j+1][1] - min_patterns) / (max_patterns - min_patterns) * (height - 1))

            # Draw horizontal line
            if y1 == y2 and 0 <= y1 < height:
                for x in range(min(x1, x2), max(x1, x2) + 1):
                    if 0 <= x < width and grid[y1][x] == ' ':
                        grid[y1][x] = '-'

        # Print grid with Y-axis labels
        lines.append(f"\nOptional Threshold = {opt_threshold} {symbol}")
        for row_idx, row in enumerate(grid):
            # Calculate y-axis value
            y_val = max_patterns - (row_idx / (height - 1)) * (max_patterns - min_patterns)
            y_label = f"{int(y_val):4d} │"
            lines.append(y_label + ''.join(row))

        # X-axis
        x_axis = "     └" + "─" * width
        lines.append(x_axis)
        x_labels = f"      {min_merge:.2f}" + " " * (width - 10) + f"{max_merge:.2f}"
        lines.append(x_labels)

    return '\n'.join(lines)


def ascii_heatmap(results: List[Dict], metric: str = 'quality_weighted_score',
                  width: int = 60, height: int = 20) -> str:
    """
    Generate ASCII heatmap showing metric scores across both parameters.

    Args:
        results: List of result dictionaries
        metric: Metric name to visualize
        width: Chart width
        height: Chart height

    Returns:
        ASCII heatmap string
    """
    # Group by (merge, optional)
    grid_data = {}
    merge_vals = sorted(set(r['merge_threshold'] for r in results))
    optional_vals = sorted(set(r['optional_threshold'] for r in results))

    for result in results:
        key = (result['merge_threshold'], result['optional_threshold'])
        grid_data[key] = result.get(metric, 0)

    # Find min/max for normalization
    all_scores = list(grid_data.values())
    min_score = min(all_scores) if all_scores else 0
    max_score = max(all_scores) if all_scores else 1

    # Gradient characters (dark to light)
    gradient = [' ', '░', '▒', '▓', '█']

    lines = []
    lines.append("\n" + "=" * (width + 20))
    lines.append(f"HEATMAP: {metric}")
    lines.append("=" * (width + 20))
    lines.append(f"Range: {min_score:.2f} - {max_score:.2f}")
    lines.append("")

    # Build heatmap grid
    for opt_val in reversed(optional_vals):  # Top to bottom
        row = f"{opt_val:.2f} │"
        for merge_val in merge_vals:  # Left to right
            score = grid_data.get((merge_val, opt_val), 0)
            # Normalize to gradient
            if max_score > min_score:
                normalized = (score - min_score) / (max_score - min_score)
            else:
                normalized = 0.5
            idx = int(normalized * (len(gradient) - 1))
            row += gradient[idx] * 2  # Double width for better visibility
        lines.append(row)

    # X-axis
    x_axis = "      └" + "─" * (len(merge_vals) * 2)
    lines.append(x_axis)

    # X-axis labels
    x_labels = "       "
    for merge_val in merge_vals:
        x_labels += f"{merge_val:.1f} "
    lines.append(x_labels)
    lines.append("\n      Merge Threshold →")
    lines.append("      ↑ Optional Threshold")

    # Legend
    lines.append("\nLegend:")
    for i, char in enumerate(gradient):
        score_at_level = min_score + (i / (len(gradient) - 1)) * (max_score - min_score)
        lines.append(f"  {char * 2} = {score_at_level:.2f}")

    return '\n'.join(lines)


def generate_summary(results: List[Dict], calculator: MetricsCalculator) -> str:
    """Generate text summary of optimization results"""
    lines = []
    lines.append("\n" + "=" * 80)
    lines.append("SCHEMA OPTIMIZATION SUMMARY")
    lines.append("=" * 80)

    lines.append(f"\nTotal configurations tested: {len(results)}")

    if not results:
        lines.append("No results to summarize.")
        return '\n'.join(lines)

    # Get rankings for each metric
    metrics = [
        ('quality_weighted_score', 'Quality-Weighted Score'),
        ('condensation_efficiency', 'Condensation Efficiency'),
        ('cohesion_score', 'Semantic Cohesion'),
        ('consistency_score', 'Field Type Consistency'),
        ('elbow_score', 'Elbow Detection Score')
    ]

    for metric_key, metric_name in metrics:
        lines.append(f"\n{'─' * 80}")
        lines.append(f"TOP 5 BY {metric_name.upper()}")
        lines.append('─' * 80)

        # Sort by metric (handle elbow_score specially)
        if metric_key == 'elbow_score':
            sorted_results = sorted(results, key=lambda x: x.get(metric_key, 0), reverse=True)
        else:
            sorted_results = sorted(results, key=lambda x: x.get(metric_key, 0), reverse=True)

        # Top 5
        for i, result in enumerate(sorted_results[:5], 1):
            merge = result['merge_threshold']
            optional = result['optional_threshold']
            score = result.get(metric_key, 0)
            patterns = result['pattern_count']

            lines.append(f"{i}. merge={merge:.2f}, optional={optional:.2f}")
            lines.append(f"   Score: {score:.2f} | Patterns: {patterns}")

    # Overall recommendation
    lines.append("\n" + "=" * 80)
    lines.append("RECOMMENDED CONFIGURATION")
    lines.append("=" * 80)

    # Find config with highest quality-weighted score
    best = max(results, key=lambda x: x.get('quality_weighted_score', 0))

    lines.append(f"\nBest overall: merge={best['merge_threshold']:.2f}, optional={best['optional_threshold']:.2f}")
    lines.append(f"  Quality Score: {best.get('quality_weighted_score', 0):.2f}")
    lines.append(f"  Pattern Count: {best['pattern_count']}")
    lines.append(f"  Condensation: {best.get('condensation_efficiency', 0):.2f}%")
    lines.append(f"  Cohesion: {best.get('cohesion_score', 0):.2f}")
    lines.append(f"  Consistency: {best.get('consistency_score', 0):.2f}")

    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Optimize schema condensation parameters via grid search"
    )
    parser.add_argument('input_file', type=Path, help="Input JSON file to analyze")
    parser.add_argument('--merge-start', type=float, default=0.5,
                       help="Starting merge threshold (default: 0.5)")
    parser.add_argument('--merge-end', type=float, default=0.95,
                       help="Ending merge threshold (default: 0.95)")
    parser.add_argument('--merge-step', type=float, default=0.05,
                       help="Merge threshold step size (default: 0.05)")
    parser.add_argument('--optional-start', type=float, default=0.7,
                       help="Starting optional threshold (default: 0.7)")
    parser.add_argument('--optional-end', type=float, default=0.95,
                       help="Ending optional threshold (default: 0.95)")
    parser.add_argument('--optional-step', type=float, default=0.05,
                       help="Optional threshold step size (default: 0.05)")
    parser.add_argument('--output', type=Path, default=Path('optimization_results.json'),
                       help="Output JSON file for results (default: optimization_results.json)")
    parser.add_argument('--no-visualizations', action='store_true',
                       help="Skip ASCII visualizations")

    args = parser.parse_args()

    # Validate input file
    if not args.input_file.exists():
        print(f"Error: Input file not found: {args.input_file}", file=sys.stderr)
        sys.exit(1)

    # Generate grid
    print("Generating parameter grid...")
    configs = generate_grid(
        args.merge_start, args.merge_end, args.merge_step,
        args.optional_start, args.optional_end, args.optional_step
    )

    print(f"Testing {len(configs)} configurations...")
    print(f"Parameters: merge [{args.merge_start}-{args.merge_end}], optional [{args.optional_start}-{args.optional_end}]")
    print()

    # Initialize metrics calculator
    calculator = MetricsCalculator()

    # Store results
    all_results = []

    # Process each configuration
    start_time = time.time()

    for i, (merge_threshold, optional_threshold) in enumerate(configs, 1):
        print_progress_bar(i - 1, len(configs))

        try:
            # Run condense_schema
            schema_output = run_condense_schema(
                args.input_file,
                merge_threshold,
                optional_threshold
            )

            # Extract data
            patterns_data = schema_output.get('patterns', [])
            total_occurrences = schema_output.get('total_occurrences', 0)
            pattern_count = schema_output.get('pattern_count', 0)

            # Create TypePattern objects
            type_patterns = create_type_patterns(patterns_data)

            # Calculate metrics
            metrics = calculator.calculate_all_metrics(
                type_patterns,
                total_occurrences,
                merge_threshold,
                optional_threshold
            )

            # Store for elbow calculation
            calculator.add_result(metrics)

            # Store result
            all_results.append(metrics)

        except Exception as e:
            print(f"\nWarning: Config merge={merge_threshold}, optional={optional_threshold} failed: {e}")
            continue

    # Complete progress bar
    print_progress_bar(len(configs), len(configs))
    print("\n")

    # Calculate elbow scores
    print("Calculating elbow scores...")
    elbow_scores = calculator.calculate_elbow_scores()

    # Add elbow scores to results
    for result in all_results:
        config_key = f"m{result['merge_threshold']:.1f}_o{result['optional_threshold']:.1f}"
        result['elbow_score'] = elbow_scores.get(config_key, 0)

    # Save results to JSON
    output_data = {
        'metadata': {
            'input_file': str(args.input_file),
            'total_configs': len(configs),
            'successful_configs': len(all_results),
            'merge_range': [args.merge_start, args.merge_end, args.merge_step],
            'optional_range': [args.optional_start, args.optional_end, args.optional_step],
            'runtime_seconds': time.time() - start_time
        },
        'results': all_results
    }

    with open(args.output, 'w') as f:
        json.dump(output_data, f, indent=2)

    print(f"Results saved to {args.output}")

    # Generate visualizations
    if not args.no_visualizations:
        print(ascii_elbow_curve(all_results))
        print(ascii_heatmap(all_results, 'quality_weighted_score'))

    # Generate summary
    print(generate_summary(all_results, calculator))

    # Print timing
    elapsed = time.time() - start_time
    print(f"\nTotal runtime: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)")
    if all_results:
        print(f"Average per config: {elapsed/len(all_results):.2f} seconds")


if __name__ == '__main__':
    main()

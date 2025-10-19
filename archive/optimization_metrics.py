#!/usr/bin/env python3
"""
Optimization Metrics Module

Calculates quality metrics for schema condensation configurations:
1. Elbow Detection Score - Finds optimal point using curvature analysis
2. Semantic Cohesion Score - Measures field consistency within patterns
3. Field Type Consistency Score - Penalizes Union types and generic types
4. Condensation Efficiency - Simple reduction ratio
5. Quality-Weighted Score - Composite metric balancing all factors
"""

from typing import Dict, List, Tuple, Set, Any
from collections import Counter
import math


class TypePattern:
    """Represents a pattern with its field statistics"""

    def __init__(self, data: Dict):
        self.pattern_id = data.get('pattern_id', '')
        self.generated_name = data.get('generated_name', '')
        self.occurrences_count = data.get('occurrences_count', 0)
        self.all_fields = set(data.get('all_fields', []))
        self.field_counts = Counter(data.get('field_counts', {}))
        self.field_types = {k: set(v) for k, v in data.get('field_types', {}).items()}

    def get_field_presence_ratio(self, field: str) -> float:
        """Get ratio of occurrences where field appears"""
        if not self.occurrences_count:
            return 0.0
        return self.field_counts.get(field, 0) / self.occurrences_count

    def get_optional_field_ratio(self, optional_threshold: float = 0.8) -> float:
        """Get ratio of fields that are optional"""
        if not self.all_fields:
            return 0.0

        optional_count = sum(
            1 for field in self.all_fields
            if self.get_field_presence_ratio(field) < optional_threshold
        )
        return optional_count / len(self.all_fields)


def calculate_elbow_score(all_results: List[Dict]) -> Dict[str, float]:
    """
    Calculate elbow scores using curvature analysis.

    Finds the point where the second derivative (acceleration) is maximum,
    indicating the "elbow" where pattern count levels off.

    Args:
        all_results: List of dicts with keys: merge_threshold, optional_threshold, pattern_count

    Returns:
        Dict mapping config keys to elbow scores (0-100)
    """
    scores = {}

    # Group by optional_threshold (analyze elbow for each optional value)
    by_optional = {}
    for result in all_results:
        opt = result['optional_threshold']
        if opt not in by_optional:
            by_optional[opt] = []
        by_optional[opt].append((result['merge_threshold'], result['pattern_count']))

    # Calculate elbow for each optional threshold group
    for opt_threshold, points in by_optional.items():
        # Sort by merge threshold
        points_sorted = sorted(points, key=lambda x: x[0])

        if len(points_sorted) < 3:
            # Not enough points for second derivative
            continue

        # Calculate second derivative (acceleration)
        second_derivatives = []
        for i in range(1, len(points_sorted) - 1):
            x_prev, y_prev = points_sorted[i - 1]
            x_curr, y_curr = points_sorted[i]
            x_next, y_next = points_sorted[i + 1]

            # First derivatives (velocity)
            d1_left = (y_curr - y_prev) / (x_curr - x_prev) if x_curr != x_prev else 0
            d1_right = (y_next - y_curr) / (x_next - x_curr) if x_next != x_curr else 0

            # Second derivative (acceleration)
            d2 = (d1_right - d1_left) / ((x_next - x_prev) / 2)
            second_derivatives.append((x_curr, abs(d2)))

        if not second_derivatives:
            continue

        # Find maximum curvature (elbow point)
        max_curvature = max(d2 for _, d2 in second_derivatives)

        if max_curvature == 0:
            continue

        # Score each point based on distance from elbow
        for merge_threshold, pattern_count in points_sorted:
            # Find this point's curvature
            curvature = 0
            for x, d2 in second_derivatives:
                if abs(x - merge_threshold) < 0.01:  # Close enough
                    curvature = d2
                    break

            # Score: higher curvature = better (closer to elbow)
            score = (curvature / max_curvature) * 100 if max_curvature > 0 else 0

            config_key = f"m{merge_threshold:.1f}_o{opt_threshold:.1f}"
            scores[config_key] = score

    return scores


def calculate_semantic_cohesion(pattern: TypePattern, optional_threshold: float = 0.8) -> float:
    """
    Calculate semantic cohesion score for a pattern.

    Measures how consistently fields appear together:
    - Penalizes high optional field ratio (indicates disparate objects merged)
    - Penalizes high variance in field presence
    - Rewards consistent field groupings

    Args:
        pattern: TypePattern instance
        optional_threshold: Threshold for considering fields optional

    Returns:
        Score from 0-100, higher is better
    """
    if not pattern.all_fields or pattern.occurrences_count == 0:
        return 0.0

    score = 100.0

    # Penalty for high optional ratio
    optional_ratio = pattern.get_optional_field_ratio(optional_threshold)
    if optional_ratio > 0.3:  # >30% optional is suspicious
        score -= (optional_ratio - 0.3) * 100  # Heavy penalty

    # Penalty for high variance in field presence
    presence_ratios = [
        pattern.get_field_presence_ratio(field)
        for field in pattern.all_fields
    ]

    if presence_ratios:
        # Calculate variance
        mean_presence = sum(presence_ratios) / len(presence_ratios)
        variance = sum((r - mean_presence) ** 2 for r in presence_ratios) / len(presence_ratios)

        # High variance = inconsistent field grouping
        if variance > 0.2:
            score -= variance * 100

    # Bonus for large patterns with consistent fields
    if len(pattern.all_fields) > 10 and optional_ratio < 0.1:
        score += 10

    return max(0.0, min(100.0, score))


def calculate_type_consistency(pattern: TypePattern) -> float:
    """
    Calculate field type consistency score.

    Penalizes:
    - Union types (sign of merging incompatible types)
    - Complex Unions (>3 types)
    - Generic types (dict, Any)

    Rewards:
    - Simple primitive types (str, int, float, bool)
    - Consistent single types

    Args:
        pattern: TypePattern instance

    Returns:
        Score from 0-100, higher is better
    """
    if not pattern.field_types:
        return 0.0

    score = 100.0
    penalties = 0
    rewards = 0

    for field_name, types in pattern.field_types.items():
        num_types = len(types)

        # Penalty for Union types
        if num_types > 1:
            penalties += 5 * (num_types - 1)  # -5 per extra type

        # Heavy penalty for complex Unions (>3 types = definitely over-merged)
        if num_types > 3:
            penalties += 20

        # Penalty for generic types
        generic_types = {'dict', 'Any', '<object>', 'object'}
        if types & generic_types:
            penalties += 5

        # Reward for simple primitives
        primitive_types = {'str', 'int', 'float', 'bool', 'null'}
        if types <= primitive_types:  # Subset of primitives
            rewards += 2

    # Normalize by number of fields
    if len(pattern.field_types) > 0:
        avg_penalty = penalties / len(pattern.field_types)
        avg_reward = rewards / len(pattern.field_types)
        score = score - avg_penalty + avg_reward

    return max(0.0, min(100.0, score))


def calculate_condensation_efficiency(pattern_count: int, total_occurrences: int) -> float:
    """
    Calculate condensation efficiency as a simple reduction ratio.

    Args:
        pattern_count: Number of unique patterns
        total_occurrences: Total number of object occurrences

    Returns:
        Percentage reduction (0-100)
    """
    if total_occurrences == 0:
        return 0.0

    reduction = (total_occurrences - pattern_count) / total_occurrences
    return reduction * 100


def calculate_quality_weighted_score(
    condensation: float,
    cohesion: float,
    consistency: float
) -> float:
    """
    Calculate composite quality score balancing all factors.

    Formula: (condensation × cohesion × consistency) / 10000

    This creates a score from 0-100 that balances:
    - High condensation (fewer patterns)
    - High cohesion (consistent field grouping)
    - High consistency (clean types)

    Args:
        condensation: Condensation efficiency (0-100)
        cohesion: Semantic cohesion score (0-100)
        consistency: Type consistency score (0-100)

    Returns:
        Composite score (0-100)
    """
    # Multiply all three and normalize to 0-100 range
    raw_score = condensation * cohesion * consistency
    normalized = raw_score / 10000  # Max possible is 100*100*100 = 1,000,000

    return min(100.0, normalized)


class MetricsCalculator:
    """Main class for calculating all optimization metrics"""

    def __init__(self):
        self.all_results = []  # Store for elbow calculation

    def add_result(self, result: Dict):
        """Add a configuration result for global metrics like elbow"""
        self.all_results.append(result)

    def calculate_all_metrics(
        self,
        patterns: List[TypePattern],
        total_occurrences: int,
        merge_threshold: float,
        optional_threshold: float
    ) -> Dict[str, float]:
        """
        Calculate all metrics for a single configuration.

        Args:
            patterns: List of TypePattern instances
            total_occurrences: Total object occurrences in original JSON
            merge_threshold: Merge threshold used
            optional_threshold: Optional threshold used

        Returns:
            Dict with all metric scores
        """
        pattern_count = len(patterns)

        # Calculate per-pattern metrics and average
        cohesion_scores = [
            calculate_semantic_cohesion(p, optional_threshold)
            for p in patterns
        ]
        avg_cohesion = sum(cohesion_scores) / len(cohesion_scores) if cohesion_scores else 0

        consistency_scores = [
            calculate_type_consistency(p)
            for p in patterns
        ]
        avg_consistency = sum(consistency_scores) / len(consistency_scores) if consistency_scores else 0

        # Calculate global metrics
        condensation = calculate_condensation_efficiency(pattern_count, total_occurrences)

        quality_weighted = calculate_quality_weighted_score(
            condensation,
            avg_cohesion,
            avg_consistency
        )

        return {
            'cohesion_score': round(avg_cohesion, 2),
            'consistency_score': round(avg_consistency, 2),
            'condensation_efficiency': round(condensation, 2),
            'quality_weighted_score': round(quality_weighted, 2),
            'pattern_count': pattern_count,
            'total_occurrences': total_occurrences,
            'merge_threshold': merge_threshold,
            'optional_threshold': optional_threshold
        }

    def calculate_elbow_scores(self) -> Dict[str, float]:
        """
        Calculate elbow scores for all stored results.

        Must be called after all configurations have been added via add_result().

        Returns:
            Dict mapping config keys to elbow scores
        """
        return calculate_elbow_score(self.all_results)

    def get_rankings(self, metric: str = 'quality_weighted_score') -> List[Tuple[str, float]]:
        """
        Get configurations ranked by a specific metric.

        Args:
            metric: Metric name to rank by

        Returns:
            List of (config_key, score) tuples, sorted best to worst
        """
        rankings = []
        for result in self.all_results:
            config_key = f"m{result['merge_threshold']:.1f}_o{result['optional_threshold']:.1f}"
            score = result.get(metric, 0)
            rankings.append((config_key, score))

        # Sort descending (higher is better for all our metrics)
        rankings.sort(key=lambda x: x[1], reverse=True)
        return rankings


# Helper functions for testing
def create_test_pattern(fields_dict: Dict[str, Set[str]], occurrences: int) -> TypePattern:
    """Create a test TypePattern for unit testing"""
    data = {
        'pattern_id': 'test',
        'generated_name': 'TestPattern',
        'occurrences_count': occurrences,
        'all_fields': list(fields_dict.keys()),
        'field_counts': {field: occurrences for field in fields_dict.keys()},
        'field_types': {field: list(types) for field, types in fields_dict.items()}
    }
    return TypePattern(data)


if __name__ == '__main__':
    # Simple test
    print("Testing optimization metrics...")

    # Test pattern 1: Clean, consistent types
    pattern1 = create_test_pattern({
        'name': {'str'},
        'age': {'int'},
        'email': {'str'}
    }, occurrences=10)

    print(f"Pattern 1 (clean):")
    print(f"  Cohesion: {calculate_semantic_cohesion(pattern1):.2f}")
    print(f"  Consistency: {calculate_type_consistency(pattern1):.2f}")

    # Test pattern 2: Union types (over-merged)
    pattern2 = create_test_pattern({
        'value': {'str', 'int', 'float', 'dict'},
        'data': {'dict', 'list'},
        'count': {'int', 'str'}
    }, occurrences=10)

    print(f"\nPattern 2 (Union hell):")
    print(f"  Cohesion: {calculate_semantic_cohesion(pattern2):.2f}")
    print(f"  Consistency: {calculate_type_consistency(pattern2):.2f}")

    # Test condensation
    efficiency = calculate_condensation_efficiency(pattern_count=189, total_occurrences=2787)
    print(f"\nCondensation efficiency: {efficiency:.2f}%")

    print("\n✓ Metrics module working!")

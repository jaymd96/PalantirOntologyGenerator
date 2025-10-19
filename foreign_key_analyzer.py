#!/usr/bin/env python3
"""
Foreign Key Inference Engine

Analyzes Foundry dataset schemas to intelligently infer foreign key relationships
between tables using multiple heuristic strategies.
"""

import re
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum


class ConfidenceLevel(Enum):
    """Confidence levels for inferred relationships"""
    VERY_HIGH = "very_high"  # 90%+ - RID pattern match, explicit metadata
    HIGH = "high"             # 70-90% - Strong naming convention
    MEDIUM = "medium"         # 50-70% - Table name match
    LOW = "low"               # 30-50% - Weak pattern
    VERY_LOW = "very_low"     # <30% - Ambiguous


@dataclass
class Column:
    """Represents a dataset column"""
    name: str
    type: str
    nullable: bool = True
    description: Optional[str] = None


@dataclass
class Dataset:
    """Represents a Foundry dataset"""
    name: str
    rid: str
    columns: List[Column]
    path: Optional[str] = None


@dataclass
class InferredRelationship:
    """Represents an inferred foreign key relationship"""
    source_dataset: str
    source_dataset_rid: str
    source_column: str
    target_dataset: str
    target_dataset_rid: Optional[str]
    relationship_type: str  # 'many_to_one', 'one_to_many', 'one_to_one'
    confidence: ConfidenceLevel
    inference_strategy: str
    notes: Optional[str] = None


class ForeignKeyAnalyzer:
    """
    Analyzes datasets to infer foreign key relationships.

    Uses multiple strategies:
    1. RID pattern matching
    2. Naming convention analysis (_id, _rid, _key suffixes)
    3. Table name matching
    4. Type analysis
    5. Schema metadata (if available)
    """

    def __init__(self):
        # Common foreign key suffixes
        self.fk_suffixes = ['_id', '_rid', '_key', '_fk', '_ref']

        # Build pattern regex
        self.suffix_pattern = re.compile(r'(.+?)(' + '|'.join(re.escape(s) for s in self.fk_suffixes) + r')$')

        # RID pattern for Foundry resources
        self.rid_pattern = re.compile(
            r'^ri\.([\w-]+)\.main\.([\w-]+)\.[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
        )

    def analyze_folder(self, datasets: List[Dataset]) -> List[InferredRelationship]:
        """
        Analyze all datasets in a folder and infer relationships.

        Args:
            datasets: List of Dataset objects

        Returns:
            List of inferred relationships
        """
        relationships = []

        # Build dataset lookup by name (normalized)
        dataset_by_name = {}
        for ds in datasets:
            # Store both exact and normalized versions
            dataset_by_name[ds.name] = ds
            dataset_by_name[self._normalize_name(ds.name)] = ds

            # Also store singular version
            singular = self._to_singular(ds.name)
            if singular != ds.name:
                dataset_by_name[singular] = ds
                dataset_by_name[self._normalize_name(singular)] = ds

        # Analyze each dataset
        for source_ds in datasets:
            for column in source_ds.columns:
                # Strategy 1: RID pattern matching (VERY_HIGH confidence)
                rid_relationships = self._infer_from_rid_pattern(
                    source_ds, column, datasets
                )
                relationships.extend(rid_relationships)

                # Strategy 2: Naming convention with suffix (HIGH confidence)
                suffix_relationships = self._infer_from_suffix(
                    source_ds, column, dataset_by_name
                )
                relationships.extend(suffix_relationships)

                # Strategy 3: Exact table name match (MEDIUM confidence)
                name_relationships = self._infer_from_table_name(
                    source_ds, column, dataset_by_name
                )
                relationships.extend(name_relationships)

        # Remove duplicates (same source/target/column)
        relationships = self._deduplicate_relationships(relationships)

        return relationships

    def _infer_from_rid_pattern(
        self,
        source_ds: Dataset,
        column: Column,
        all_datasets: List[Dataset]
    ) -> List[InferredRelationship]:
        """
        Detect relationships from RID-typed columns.

        Very high confidence when column type suggests RID or name contains 'rid'.
        """
        relationships = []

        # Check if column is likely an RID
        is_rid_type = (
            'rid' in column.type.lower() or
            'resource' in column.type.lower() or
            'string' in column.type.lower()  # RIDs are stored as strings
        )

        has_rid_name = (
            'rid' in column.name.lower() or
            '_ref' in column.name.lower()
        )

        if is_rid_type and has_rid_name:
            # Try to extract object type from column name
            # Examples: object_type_rid, dataset_rid, user_rid
            target_name = None

            # Remove common suffixes
            clean_name = column.name
            for suffix in ['_rid', '_ref', '_resource_id']:
                if clean_name.endswith(suffix):
                    clean_name = clean_name[:-len(suffix)]
                    break

            # Try to match to a dataset
            for ds in all_datasets:
                if self._normalize_name(ds.name) == self._normalize_name(clean_name):
                    target_name = ds.name
                    break

                # Try singular form
                if self._normalize_name(self._to_singular(ds.name)) == self._normalize_name(clean_name):
                    target_name = ds.name
                    break

            if target_name:
                relationships.append(InferredRelationship(
                    source_dataset=source_ds.name,
                    source_dataset_rid=source_ds.rid,
                    source_column=column.name,
                    target_dataset=target_name,
                    target_dataset_rid=next((ds.rid for ds in all_datasets if ds.name == target_name), None),
                    relationship_type='many_to_one',
                    confidence=ConfidenceLevel.VERY_HIGH,
                    inference_strategy='rid_pattern',
                    notes=f"Column '{column.name}' appears to be a RID reference to {target_name}"
                ))

        return relationships

    def _infer_from_suffix(
        self,
        source_ds: Dataset,
        column: Column,
        dataset_by_name: Dict[str, Dataset]
    ) -> List[InferredRelationship]:
        """
        Infer relationships from naming conventions with suffixes.

        Examples: customer_id, user_rid, product_key
        """
        relationships = []

        # Check if column name matches pattern
        match = self.suffix_pattern.match(column.name)
        if not match:
            return relationships

        base_name = match.group(1)  # e.g., 'customer' from 'customer_id'
        suffix = match.group(2)     # e.g., '_id'

        # Normalize and look up
        normalized_base = self._normalize_name(base_name)

        # Try to find matching dataset
        target_ds = None

        # Try exact match
        if normalized_base in dataset_by_name:
            target_ds = dataset_by_name[normalized_base]
        # Try pluralized version
        elif self._to_plural(normalized_base) in dataset_by_name:
            target_ds = dataset_by_name[self._to_plural(normalized_base)]
        # Try PascalCase version
        elif self._to_pascal_case(normalized_base) in dataset_by_name:
            target_ds = dataset_by_name[self._to_pascal_case(normalized_base)]

        if target_ds and target_ds.name != source_ds.name:  # Don't self-reference
            relationships.append(InferredRelationship(
                source_dataset=source_ds.name,
                source_dataset_rid=source_ds.rid,
                source_column=column.name,
                target_dataset=target_ds.name,
                target_dataset_rid=target_ds.rid,
                relationship_type='many_to_one',
                confidence=ConfidenceLevel.HIGH,
                inference_strategy='naming_suffix',
                notes=f"Column '{column.name}' follows foreign key naming pattern ({base_name} + {suffix})"
            ))

        return relationships

    def _infer_from_table_name(
        self,
        source_ds: Dataset,
        column: Column,
        dataset_by_name: Dict[str, Dataset]
    ) -> List[InferredRelationship]:
        """
        Infer relationships when column name matches a table name.

        Example: 'supplier' column in 'parts' table → Supplier table
        """
        relationships = []

        # Normalize column name
        normalized_col = self._normalize_name(column.name)

        # Check if it matches a dataset name
        if normalized_col in dataset_by_name:
            target_ds = dataset_by_name[normalized_col]

            # Don't self-reference
            if target_ds.name != source_ds.name:
                relationships.append(InferredRelationship(
                    source_dataset=source_ds.name,
                    source_dataset_rid=source_ds.rid,
                    source_column=column.name,
                    target_dataset=target_ds.name,
                    target_dataset_rid=target_ds.rid,
                    relationship_type='many_to_one',
                    confidence=ConfidenceLevel.MEDIUM,
                    inference_strategy='table_name_match',
                    notes=f"Column '{column.name}' matches table name '{target_ds.name}'"
                ))

        return relationships

    def _deduplicate_relationships(
        self,
        relationships: List[InferredRelationship]
    ) -> List[InferredRelationship]:
        """
        Remove duplicate relationships, keeping the highest confidence.
        """
        # Group by (source_dataset, source_column, target_dataset)
        seen = {}

        for rel in relationships:
            key = (rel.source_dataset, rel.source_column, rel.target_dataset)

            if key not in seen:
                seen[key] = rel
            else:
                # Keep the higher confidence one
                existing = seen[key]
                confidence_order = [
                    ConfidenceLevel.VERY_HIGH,
                    ConfidenceLevel.HIGH,
                    ConfidenceLevel.MEDIUM,
                    ConfidenceLevel.LOW,
                    ConfidenceLevel.VERY_LOW
                ]

                if confidence_order.index(rel.confidence) < confidence_order.index(existing.confidence):
                    seen[key] = rel

        return list(seen.values())

    def _normalize_name(self, name: str) -> str:
        """Normalize a name for comparison (lowercase, underscores)"""
        # Convert PascalCase/camelCase to snake_case
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        s2 = re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1)
        return s2.lower().replace('-', '_')

    def _to_singular(self, name: str) -> str:
        """Convert plural table name to singular (simple heuristic)"""
        if name.endswith('ies'):
            return name[:-3] + 'y'
        elif name.endswith('ses'):
            return name[:-2]
        elif name.endswith('s') and len(name) > 1:
            return name[:-1]
        return name

    def _to_plural(self, name: str) -> str:
        """Convert singular to plural (simple heuristic)"""
        if name.endswith('y'):
            return name[:-1] + 'ies'
        elif name.endswith('s') or name.endswith('x') or name.endswith('z'):
            return name + 'es'
        else:
            return name + 's'

    def _to_pascal_case(self, name: str) -> str:
        """Convert snake_case to PascalCase"""
        parts = name.split('_')
        return ''.join(p.capitalize() for p in parts)

    def generate_relationship_report(self, relationships: List[InferredRelationship]) -> str:
        """
        Generate a human-readable report of inferred relationships.
        """
        if not relationships:
            return "No relationships detected."

        # Group by confidence level
        by_confidence = {}
        for rel in relationships:
            level = rel.confidence.value
            if level not in by_confidence:
                by_confidence[level] = []
            by_confidence[level].append(rel)

        report = []
        report.append("=" * 80)
        report.append("INFERRED FOREIGN KEY RELATIONSHIPS")
        report.append("=" * 80)
        report.append(f"\nTotal relationships detected: {len(relationships)}\n")

        # Report by confidence level
        confidence_order = ['very_high', 'high', 'medium', 'low', 'very_low']

        for conf_level in confidence_order:
            if conf_level not in by_confidence:
                continue

            rels = by_confidence[conf_level]
            conf_display = conf_level.upper().replace('_', ' ')

            report.append(f"\n{conf_display} CONFIDENCE ({len(rels)} relationships)")
            report.append("-" * 80)

            for rel in rels:
                report.append(f"\n  {rel.source_dataset}.{rel.source_column}")
                report.append(f"    → {rel.target_dataset}")
                report.append(f"    Type: {rel.relationship_type}")
                report.append(f"    Strategy: {rel.inference_strategy}")
                if rel.notes:
                    report.append(f"    Notes: {rel.notes}")

        report.append("\n" + "=" * 80)

        return "\n".join(report)

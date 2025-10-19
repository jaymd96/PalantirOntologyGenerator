#!/usr/bin/env python3
"""
CSV Schema Analyzer
Analyzes CSV files and infers Foundry schema types and ontology properties.

Extends foreign_key_analyzer.py with:
- Column type detection (CSV → Foundry types)
- Primary key inference
- Foreign key detection
- Ontology property generation
"""

import pandas as pd
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime


class CSVSchemaAnalyzer:
    """Analyzes CSV files and generates Foundry schemas."""

    # Mapping pandas dtypes to Foundry types
    PANDAS_TO_FOUNDRY_TYPE = {
        'int64': 'LONG',
        'int32': 'INTEGER',
        'float64': 'DOUBLE',
        'float32': 'FLOAT',
        'bool': 'BOOLEAN',
        'object': 'STRING',  # Default for text
        'datetime64[ns]': 'TIMESTAMP',
        'datetime64': 'TIMESTAMP',
    }

    # Mapping Foundry types to Ontology property types
    FOUNDRY_TO_ONTOLOGY_TYPE = {
        'STRING': 'STRING',
        'INTEGER': 'INTEGER',
        'LONG': 'LONG',
        'DOUBLE': 'DOUBLE',
        'FLOAT': 'FLOAT',
        'BOOLEAN': 'BOOLEAN',
        'TIMESTAMP': 'TIMESTAMP',
        'DATE': 'DATE',
    }

    def __init__(self, csv_file: str, sample_size: int = 1000):
        """Initialize analyzer.

        Args:
            csv_file: Path to CSV file
            sample_size: Number of rows to sample for type inference
        """
        self.csv_file = Path(csv_file)
        self.sample_size = sample_size
        self.df = None
        self.schema = None

    def analyze(self) -> Dict[str, Any]:
        """Analyze CSV and generate schema information.

        Returns:
            Dict with schema info, primary key suggestions, and statistics
        """
        # Read CSV
        self.df = pd.read_csv(self.csv_file, nrows=self.sample_size)

        # Generate schema
        columns = []
        for col_name, dtype in self.df.dtypes.items():
            foundry_type = self._infer_foundry_type(col_name, self.df[col_name])
            ontology_type = self.FOUNDRY_TO_ONTOLOGY_TYPE.get(foundry_type, 'STRING')

            columns.append({
                'name': col_name,
                'foundry_type': foundry_type,
                'ontology_type': ontology_type,
                'nullable': self.df[col_name].isnull().any(),
                'unique_values': int(self.df[col_name].nunique()),
                'sample_values': self._get_sample_values(col_name)
            })

        # Infer primary key
        primary_key = self._infer_primary_key(columns)

        # Detect potential foreign keys
        foreign_keys = self._detect_foreign_keys(columns)

        # Get statistics
        total_rows = len(self.df)

        self.schema = {
            'dataset_name': self.csv_file.stem,
            'csv_file': str(self.csv_file),
            'columns': columns,
            'primary_key': primary_key,
            'foreign_keys': foreign_keys,
            'total_rows': total_rows,
            'sample_size': min(total_rows, self.sample_size)
        }

        return self.schema

    def _infer_foundry_type(self, col_name: str, series: pd.Series) -> str:
        """Infer Foundry type from pandas series.

        Args:
            col_name: Column name (used for heuristics)
            series: Pandas series

        Returns:
            Foundry type string
        """
        # Check pandas dtype first
        dtype_str = str(series.dtype)
        foundry_type = self.PANDAS_TO_FOUNDRY_TYPE.get(dtype_str, 'STRING')

        # Apply heuristics for STRING columns
        if foundry_type == 'STRING':
            col_lower = col_name.lower()

            # Check for date columns
            if any(x in col_lower for x in ['date', 'time', 'timestamp', 'created', 'updated']):
                if self._looks_like_date(series):
                    return 'TIMESTAMP'

            # Check for RID columns
            if 'rid' in col_lower or col_lower.endswith('_id'):
                return 'STRING'

            # Check for boolean columns
            if self._looks_like_boolean(series):
                return 'BOOLEAN'

            # Check if it's actually numeric
            if self._looks_like_numeric(series):
                if self._looks_like_integer(series):
                    return 'LONG'
                else:
                    return 'DOUBLE'

        return foundry_type

    def _looks_like_date(self, series: pd.Series) -> bool:
        """Check if string series looks like dates."""
        sample = series.dropna().head(10)
        if len(sample) == 0:
            return False

        date_patterns = [
            r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
            r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
            r'\d{4}/\d{2}/\d{2}',  # YYYY/MM/DD
        ]

        for value in sample:
            str_value = str(value)
            if not any(re.search(pattern, str_value) for pattern in date_patterns):
                return False

        return True

    def _looks_like_boolean(self, series: pd.Series) -> bool:
        """Check if string series looks like booleans."""
        unique_values = set(series.dropna().str.lower().unique())
        boolean_sets = [
            {'true', 'false'},
            {'yes', 'no'},
            {'y', 'n'},
            {'1', '0'},
            {'t', 'f'},
        ]
        return unique_values.issubset(set.union(*boolean_sets))

    def _looks_like_numeric(self, series: pd.Series) -> bool:
        """Check if string series contains numeric values."""
        try:
            pd.to_numeric(series.dropna(), errors='raise')
            return True
        except (ValueError, TypeError):
            return False

    def _looks_like_integer(self, series: pd.Series) -> bool:
        """Check if numeric series contains only integers."""
        try:
            numeric = pd.to_numeric(series.dropna(), errors='coerce')
            return (numeric == numeric.astype(int)).all()
        except (ValueError, TypeError):
            return False

    def _get_sample_values(self, col_name: str, limit: int = 5) -> List[Any]:
        """Get sample values from a column."""
        sample = self.df[col_name].dropna().head(limit).tolist()
        # Convert to strings for JSON serialization
        return [str(v) for v in sample]

    def _infer_primary_key(self, columns: List[Dict]) -> Optional[Dict[str, Any]]:
        """Infer primary key from columns.

        Returns:
            Dict with primary key info or None
        """
        candidates = []

        for col in columns:
            col_name_lower = col['name'].lower()
            unique_ratio = col['unique_values'] / len(self.df) if len(self.df) > 0 else 0

            confidence = 0
            reasons = []

            # High confidence: column named 'id' or ends with '_id'
            if col_name_lower == 'id' or col_name_lower.endswith('_id'):
                confidence += 50
                reasons.append(f"Column name '{col['name']}' suggests primary key")

            # Medium confidence: column named after table + '_id'
            dataset_name = self.csv_file.stem.lower()
            if col_name_lower == f"{dataset_name}_id":
                confidence += 30
                reasons.append(f"Matches dataset name pattern")

            # Check uniqueness
            if unique_ratio > 0.99:
                confidence += 30
                reasons.append(f"High uniqueness ({unique_ratio:.1%})")
            elif unique_ratio > 0.95:
                confidence += 20
                reasons.append(f"Good uniqueness ({unique_ratio:.1%})")

            # Check for nulls
            if not col['nullable']:
                confidence += 10
                reasons.append("No null values")

            if confidence > 0:
                candidates.append({
                    'column': col['name'],
                    'confidence': confidence,
                    'reasons': reasons,
                    'type': col['foundry_type']
                })

        if candidates:
            # Return highest confidence candidate
            best = max(candidates, key=lambda x: x['confidence'])
            return best

        return None

    def _detect_foreign_keys(self, columns: List[Dict]) -> List[Dict[str, Any]]:
        """Detect potential foreign keys.

        Returns:
            List of foreign key suggestions
        """
        foreign_keys = []

        for col in columns:
            col_name = col['name']
            col_lower = col_name.lower()

            confidence = None
            target_dataset = None
            reasons = []

            # Pattern 1: RID suffix (VERY_HIGH)
            if col_lower.endswith('_rid'):
                confidence = 'VERY_HIGH'
                target_dataset = col_lower.replace('_rid', '')
                reasons.append(f"RID naming pattern")

            # Pattern 2: _id suffix (HIGH)
            elif col_lower.endswith('_id') and col_lower != 'id':
                confidence = 'HIGH'
                target_dataset = col_lower.replace('_id', '')
                reasons.append(f"ID naming pattern")

            # Pattern 3: _key suffix (HIGH)
            elif col_lower.endswith('_key'):
                confidence = 'HIGH'
                target_dataset = col_lower.replace('_key', '')
                reasons.append(f"KEY naming pattern")

            # Pattern 4: _fk suffix (MEDIUM)
            elif col_lower.endswith('_fk'):
                confidence = 'MEDIUM'
                target_dataset = col_lower.replace('_fk', '')
                reasons.append(f"FK naming pattern")

            if confidence:
                # Convert target to PascalCase
                target_dataset_pascal = self._to_pascal_case(target_dataset)

                foreign_keys.append({
                    'column': col_name,
                    'target_dataset': target_dataset_pascal,
                    'confidence': confidence,
                    'reasons': reasons,
                    'type': col['foundry_type']
                })

        return foreign_keys

    def _to_pascal_case(self, snake_str: str) -> str:
        """Convert snake_case to PascalCase."""
        components = snake_str.split('_')
        return ''.join(x.capitalize() for x in components)

    def get_ontology_properties(self) -> List[Dict[str, Any]]:
        """Generate ontology property definitions from schema.

        Returns:
            List of property definitions ready for ontology
        """
        if not self.schema:
            self.analyze()

        properties = []

        for col in self.schema['columns']:
            prop = {
                'name': col['name'],
                'display_name': self._humanize_column_name(col['name']),
                'type': col['ontology_type'],
                'searchable': self._should_be_searchable(col),
                'sortable': self._should_be_sortable(col),
                'source_column': col['name']
            }
            properties.append(prop)

        return properties

    def _humanize_column_name(self, col_name: str) -> str:
        """Convert column name to human-readable display name."""
        # Replace underscores with spaces
        name = col_name.replace('_', ' ')
        # Capitalize first letter of each word
        name = ' '.join(word.capitalize() for word in name.split())
        return name

    def _should_be_searchable(self, col: Dict) -> bool:
        """Determine if column should be searchable."""
        # String columns with reasonable uniqueness
        if col['ontology_type'] == 'STRING':
            return True
        # Primary key columns
        if col['name'].lower().endswith('_id') or col['name'].lower() == 'id':
            return True
        return False

    def _should_be_sortable(self, col: Dict) -> bool:
        """Determine if column should be sortable."""
        # Numeric and date columns
        if col['ontology_type'] in ['INTEGER', 'LONG', 'DOUBLE', 'FLOAT', 'TIMESTAMP', 'DATE']:
            return True
        return False

    def get_summary(self) -> str:
        """Get human-readable summary of analysis."""
        if not self.schema:
            self.analyze()

        lines = []
        lines.append(f"📊 CSV Analysis: {self.schema['dataset_name']}")
        lines.append("=" * 60)
        lines.append(f"File: {self.schema['csv_file']}")
        lines.append(f"Rows: {self.schema['total_rows']:,} (sampled {self.schema['sample_size']:,})")
        lines.append(f"Columns: {len(self.schema['columns'])}")
        lines.append("")

        # Primary key
        if self.schema['primary_key']:
            pk = self.schema['primary_key']
            lines.append(f"Primary Key: {pk['column']} (confidence: {pk['confidence']})")
            for reason in pk['reasons']:
                lines.append(f"  - {reason}")
        else:
            lines.append("Primary Key: Not detected")
        lines.append("")

        # Foreign keys
        if self.schema['foreign_keys']:
            lines.append(f"Foreign Keys ({len(self.schema['foreign_keys'])}):")
            for fk in self.schema['foreign_keys']:
                lines.append(f"  {fk['column']} → {fk['target_dataset']} [{fk['confidence']}]")
        else:
            lines.append("Foreign Keys: None detected")
        lines.append("")

        # Columns
        lines.append("Columns:")
        for col in self.schema['columns']:
            nullable = " (nullable)" if col['nullable'] else ""
            lines.append(f"  {col['name']}: {col['foundry_type']}{nullable}")
            lines.append(f"    Unique values: {col['unique_values']:,}")

        return "\n".join(lines)


# CLI for testing
if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python csv_schema_analyzer.py <csv_file>")
        sys.exit(1)

    analyzer = CSVSchemaAnalyzer(sys.argv[1])
    analyzer.analyze()
    print(analyzer.get_summary())

    print("\n" + "=" * 60)
    print("Ontology Properties:")
    print("=" * 60)
    for prop in analyzer.get_ontology_properties():
        print(f"{prop['name']}: {prop['type']} (searchable={prop['searchable']}, sortable={prop['sortable']})")

#!/usr/bin/env python3
"""
Palantir Ontology Validator

Validates ontology JSON files for structural correctness and common issues.

Usage:
    python3 ontology_validator.py your_ontology.json
"""

import json
import sys
import re
from pathlib import Path
from typing import Dict, List, Any, Tuple
from collections import defaultdict


class ValidationError:
    """Represents a validation error"""

    def __init__(self, severity: str, location: str, message: str):
        self.severity = severity  # ERROR, WARNING, INFO
        self.location = location
        self.message = message

    def __str__(self):
        symbol = "✗" if self.severity == "ERROR" else "⚠" if self.severity == "WARNING" else "ℹ"
        return f"  {symbol} [{self.severity}] {self.location}: {self.message}"


class OntologyValidator:
    """Validates Palantir ontology JSON files"""

    def __init__(self):
        self.errors: List[ValidationError] = []
        self.object_type_rids = set()
        self.object_type_ids = set()
        self.object_type_api_names = set()
        self.property_rids = set()
        self.relation_rids = set()
        self.action_rids = set()

    def error(self, location: str, message: str):
        """Add error"""
        self.errors.append(ValidationError("ERROR", location, message))

    def warning(self, location: str, message: str):
        """Add warning"""
        self.errors.append(ValidationError("WARNING", location, message))

    def info(self, location: str, message: str):
        """Add info"""
        self.errors.append(ValidationError("INFO", location, message))

    def validate(self, ontology: Dict) -> Tuple[bool, List[ValidationError]]:
        """
        Validate ontology JSON.

        Returns:
            (is_valid, errors_list)
        """
        self.errors = []

        # Root structure
        self._validate_root_structure(ontology)

        # Object types
        if "objectTypes" in ontology:
            for idx, obj_type in enumerate(ontology["objectTypes"]):
                self._validate_object_type(obj_type, f"objectTypes[{idx}]")

        # Relations
        if "relations" in ontology:
            for idx, relation in enumerate(ontology["relations"]):
                self._validate_relation(relation, f"relations[{idx}]")

        # Action types
        if "actionTypes" in ontology:
            for idx, action in enumerate(ontology["actionTypes"]):
                self._validate_action_type(action, f"actionTypes[{idx}]")

        # Type groups
        if "typeGroups" in ontology:
            for idx, group in enumerate(ontology["typeGroups"]):
                self._validate_type_group(group, f"typeGroups[{idx}]")

        # Check for duplicate RIDs
        self._check_duplicates()

        # Summary
        has_errors = any(e.severity == "ERROR" for e in self.errors)
        return not has_errors, self.errors

    def _validate_root_structure(self, ontology: Dict):
        """Validate root level structure"""
        required_fields = ["version", "objectTypes", "relations"]

        for field in required_fields:
            if field not in ontology:
                self.error("root", f"Missing required field: '{field}'")

        if "version" in ontology:
            if ontology["version"] != 2:
                self.error("root.version", f"Version should be 2, got {ontology['version']}")

        # Check types
        array_fields = ["objectTypes", "relations", "actionTypes", "interfaces", "sharedProperties", "typeGroups"]
        for field in array_fields:
            if field in ontology and not isinstance(ontology[field], list):
                self.error(f"root.{field}", f"Should be an array, got {type(ontology[field])}")

    def _validate_object_type(self, obj_type: Dict, path: str):
        """Validate object type"""
        required = ["id", "rid", "apiName", "status", "primaryKeys", "properties", "displayMetadata"]

        for field in required:
            if field not in obj_type:
                self.error(f"{path}", f"Missing required field: '{field}'")
                return

        # Validate RID format
        rid = obj_type.get("rid", "")
        if not self._is_valid_rid(rid, "object-type"):
            self.error(f"{path}.rid", f"Invalid RID format: {rid}")
        else:
            if rid in self.object_type_rids:
                self.error(f"{path}.rid", f"Duplicate RID: {rid}")
            self.object_type_rids.add(rid)

        # Validate ID format (should be dotted lowercase)
        obj_id = obj_type.get("id", "")
        if not re.match(r'^[a-z0-9._-]+$', obj_id):
            self.warning(f"{path}.id", f"ID should be lowercase with dots: {obj_id}")

        if obj_id in self.object_type_ids:
            self.error(f"{path}.id", f"Duplicate object type ID: {obj_id}")
        self.object_type_ids.add(obj_id)

        # Validate API name (should be PascalCase)
        api_name = obj_type.get("apiName", "")
        if not re.match(r'^[A-Z][a-zA-Z0-9]*$', api_name):
            self.warning(f"{path}.apiName", f"API name should be PascalCase: {api_name}")

        if api_name in self.object_type_api_names:
            self.error(f"{path}.apiName", f"Duplicate API name: {api_name}")
        self.object_type_api_names.add(api_name)

        # Validate primary keys
        primary_keys = obj_type.get("primaryKeys", [])
        if not isinstance(primary_keys, list) or len(primary_keys) == 0:
            self.error(f"{path}.primaryKeys", "Must have at least one primary key")

        # Validate properties
        properties = obj_type.get("properties", [])
        if not isinstance(properties, list):
            self.error(f"{path}.properties", "Properties must be an array")
        else:
            property_ids = set()
            for idx, prop in enumerate(properties):
                self._validate_property(prop, f"{path}.properties[{idx}]", property_ids)

            # Check primary keys exist in properties
            prop_id_list = {p.get("id") for p in properties}
            for pk in primary_keys:
                if pk not in prop_id_list:
                    self.error(f"{path}.primaryKeys", f"Primary key '{pk}' not found in properties")

        # Validate display metadata
        display = obj_type.get("displayMetadata", {})
        if "displayName" not in display:
            self.error(f"{path}.displayMetadata", "Missing displayName")
        if "pluralDisplayName" not in display:
            self.warning(f"{path}.displayMetadata", "Missing pluralDisplayName")
        if "visibility" not in display:
            self.error(f"{path}.displayMetadata", "Missing visibility")

        # Validate status
        status = obj_type.get("status", {})
        if "type" not in status:
            self.error(f"{path}.status", "Missing status type")
        elif status["type"] not in ["experimental", "editable", "example"]:
            self.warning(f"{path}.status.type", f"Unexpected status type: {status['type']}")

    def _validate_property(self, prop: Dict, path: str, property_ids: set):
        """Validate property"""
        required = ["rid", "id", "apiName", "displayMetadata", "baseType", "type", "status"]

        for field in required:
            if field not in prop:
                self.error(f"{path}", f"Missing required field: '{field}'")
                return

        # Validate RID
        rid = prop.get("rid", "")
        if not self._is_valid_rid(rid, "property"):
            self.error(f"{path}.rid", f"Invalid RID format: {rid}")
        else:
            if rid in self.property_rids:
                self.error(f"{path}.rid", f"Duplicate property RID: {rid}")
            self.property_rids.add(rid)

        # Validate property ID (should be snake_case)
        prop_id = prop.get("id", "")
        if not re.match(r'^[a-z0-9_]+$', prop_id):
            self.warning(f"{path}.id", f"Property ID should be snake_case: {prop_id}")

        if prop_id in property_ids:
            self.error(f"{path}.id", f"Duplicate property ID within object: {prop_id}")
        property_ids.add(prop_id)

        # Validate API name (should be camelCase)
        api_name = prop.get("apiName", "")
        if not re.match(r'^[a-z][a-zA-Z0-9]*$', api_name):
            self.warning(f"{path}.apiName", f"API name should be camelCase: {api_name}")

        # Validate base type
        base_type = prop.get("baseType", {})
        if "type" not in base_type:
            self.error(f"{path}.baseType", "Missing base type")
        else:
            valid_types = [
                "STRING", "INTEGER", "DOUBLE", "BOOLEAN", "TIMESTAMP", "GEOPOINT",
                "LONG", "FLOAT", "DATE", "TIME_DEPENDENT", "GEOHASH", "GEOSHAPE", "ARRAY"
            ]
            if base_type["type"] not in valid_types:
                self.warning(f"{path}.baseType.type", f"Unexpected base type: {base_type['type']}")

        # Validate property type
        prop_type = prop.get("type", "")
        if prop_type not in ["singular", "array"]:
            self.error(f"{path}.type", f"Property type must be 'singular' or 'array', got: {prop_type}")

        # Validate display metadata
        display = prop.get("displayMetadata", {})
        if "displayName" not in display:
            self.error(f"{path}.displayMetadata", "Missing displayName")
        if "visibility" not in display:
            self.error(f"{path}.displayMetadata", "Missing visibility")

    def _validate_relation(self, relation: Dict, path: str):
        """Validate relationship"""
        required = ["id", "rid", "status", "definition"]

        for field in required:
            if field not in relation:
                self.error(f"{path}", f"Missing required field: '{field}'")
                return

        # Validate RID
        rid = relation.get("rid", "")
        if not self._is_valid_rid(rid, "relation"):
            self.error(f"{path}.rid", f"Invalid RID format: {rid}")
        else:
            if rid in self.relation_rids:
                self.error(f"{path}.rid", f"Duplicate relation RID: {rid}")
            self.relation_rids.add(rid)

        # Validate definition
        definition = relation.get("definition", {})
        if "type" not in definition:
            self.error(f"{path}.definition", "Missing definition type")
        elif definition["type"] == "oneToMany":
            one_to_many = definition.get("oneToMany", {})

            # Check metadata
            if "oneToManyLinkMetadata" not in one_to_many:
                self.error(f"{path}.definition.oneToMany", "Missing oneToManyLinkMetadata")
            if "manyToOneLinkMetadata" not in one_to_many:
                self.error(f"{path}.definition.oneToMany", "Missing manyToOneLinkMetadata")

            # Check type RIDs
            one_type = one_to_many.get("oneType", "")
            many_type = one_to_many.get("manyType", "")

            # Empty RIDs may be populated by Foundry on import - warn instead of error
            if not one_type:
                self.warning(f"{path}.definition.oneToMany.oneType", "Empty oneType RID (may be populated on import)")
            elif not self._is_valid_rid(one_type, "object-type"):
                self.error(f"{path}.definition.oneToMany.oneType", f"Invalid object type RID: {one_type}")
            elif one_type not in self.object_type_rids:
                self.warning(f"{path}.definition.oneToMany.oneType", f"Referenced object type not found: {one_type}")

            if not many_type:
                self.warning(f"{path}.definition.oneToMany.manyType", "Empty manyType RID (may be populated on import)")
            elif not self._is_valid_rid(many_type, "object-type"):
                self.error(f"{path}.definition.oneToMany.manyType", f"Invalid object type RID: {many_type}")
            elif many_type not in self.object_type_rids:
                self.warning(f"{path}.definition.oneToMany.manyType", f"Referenced object type not found: {many_type}")

    def _validate_action_type(self, action: Dict, path: str):
        """Validate action type"""
        required = ["metadata", "actionTypeLogic"]

        for field in required:
            if field not in action:
                self.error(f"{path}", f"Missing required field: '{field}'")
                return

        # Validate RID - can be at top level OR in metadata
        rid = action.get("rid") or action.get("metadata", {}).get("rid", "")
        if not rid:
            self.error(f"{path}", "Missing RID (should be at top level or in metadata.rid)")
            return

        if not self._is_valid_rid(rid, "action-type", "actions"):
            self.error(f"{path}.rid", f"Invalid RID format: {rid}")
        else:
            if rid in self.action_rids:
                self.error(f"{path}.rid", f"Duplicate action RID: {rid}")
            self.action_rids.add(rid)

        # Validate metadata
        metadata = action.get("metadata", {})
        if "apiName" not in metadata:
            self.error(f"{path}.metadata", "Missing apiName")
        if "displayMetadata" not in metadata:
            self.error(f"{path}.metadata", "Missing displayMetadata")

        # Validate action type logic
        logic = action.get("actionTypeLogic", {})
        if "validation" not in logic:
            self.warning(f"{path}.actionTypeLogic", "Missing validation")

    def _validate_type_group(self, group: Dict, path: str):
        """Validate type group"""
        required = ["rid", "id", "apiName", "displayMetadata", "status"]

        for field in required:
            if field not in group:
                self.error(f"{path}", f"Missing required field: '{field}'")
                return

        # Validate RID
        rid = group.get("rid", "")
        if not self._is_valid_rid(rid, "type-group"):
            self.error(f"{path}.rid", f"Invalid RID format: {rid}")

    def _is_valid_rid(self, rid: str, type_name: str, service: str = "ontology") -> bool:
        """Check if RID has valid format"""
        pattern = rf'^ri\.{service}\.main\.{type_name}\.[0-9a-f]{{8}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{12}}$'
        return bool(re.match(pattern, rid))

    def _check_duplicates(self):
        """Check for duplicate RIDs across all types"""
        all_rids = (
            self.object_type_rids |
            self.property_rids |
            self.relation_rids |
            self.action_rids
        )

        # Check uniqueness
        rid_counts = defaultdict(int)
        for rid in all_rids:
            rid_counts[rid] += 1

        for rid, count in rid_counts.items():
            if count > 1:
                self.error("duplicate_rids", f"RID used {count} times: {rid}")

    def print_results(self, is_valid: bool, errors: List[ValidationError]):
        """Print validation results"""
        error_count = sum(1 for e in errors if e.severity == "ERROR")
        warning_count = sum(1 for e in errors if e.severity == "WARNING")
        info_count = sum(1 for e in errors if e.severity == "INFO")

        print("\n" + "=" * 80)
        print("VALIDATION RESULTS")
        print("=" * 80)

        if errors:
            for error in errors:
                print(error)
            print()

        if is_valid:
            print("✓ Ontology is VALID")
        else:
            print("✗ Ontology has ERRORS")

        print(f"\nSummary: {error_count} errors, {warning_count} warnings, {info_count} info")
        print("=" * 80)


def main():
    """Main entry point"""
    if len(sys.argv) < 2:
        print("Usage: python3 ontology_validator.py <ontology.json>")
        sys.exit(1)

    file_path = Path(sys.argv[1])

    if not file_path.exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)

    print(f"Validating: {file_path}")

    try:
        with open(file_path, 'r') as f:
            ontology = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON - {e}")
        sys.exit(1)

    validator = OntologyValidator()
    is_valid, errors = validator.validate(ontology)
    validator.print_results(is_valid, errors)

    sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()

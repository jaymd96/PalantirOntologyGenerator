#!/usr/bin/env python3
"""
Palantir Ontology CLI Tool

Transactional command-line interface for editing Palantir Foundry ontology files.

Usage:
    ontology-cli begin <file.json>
    ontology-cli add-object-type <apiName> <id> --primary-key <key>
    ontology-cli add-property <objectType> <propName> <type>
    ontology-cli add-relationship <oneType> <manyType> <relationId>
    ontology-cli add-action-type <apiName>
    ontology-cli list [--object-types|--relationships|--action-types]
    ontology-cli status
    ontology-cli validate
    ontology-cli commit
    ontology-cli rollback
    ontology-cli --llm-txt-guide
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from transaction_manager import TransactionManager, TransactionError, NoTransactionError
from ontology_editor import OntologyEditor, OntologyEditorError
from ontology_validator import OntologyValidator


# ANSI color codes
class Colors:
    SUCCESS = '\033[92m'
    ERROR = '\033[91m'
    WARNING = '\033[93m'
    INFO = '\033[94m'
    RESET = '\033[0m'


def print_success(msg: str):
    print(f"{Colors.SUCCESS}✓{Colors.RESET} {msg}")


def print_error(msg: str):
    print(f"{Colors.ERROR}✗{Colors.RESET} {msg}", file=sys.stderr)


def print_warning(msg: str):
    print(f"{Colors.WARNING}⚠{Colors.RESET} {msg}")


def print_info(msg: str):
    print(f"{Colors.INFO}ℹ{Colors.RESET} {msg}")


# ========== Command Handlers ==========

def cmd_begin(args):
    """Start a new transaction"""
    try:
        TransactionManager.begin(Path(args.file))
    except TransactionError as e:
        print_error(str(e))
        sys.exit(1)
    except Exception as e:
        print_error(f"Failed to start transaction: {e}")
        sys.exit(1)


def cmd_add_object_type(args):
    """Add a new object type"""
    try:
        # Load working copy
        data = TransactionManager.load_working_copy()
        editor = OntologyEditor(data)

        # Show detected shortcode if any
        shortcode = editor.get_shortcode()
        if shortcode and not args.id:
            print_info(f"Detected ontology shortcode: {shortcode}")
            print_info(f"Will auto-generate ID with this shortcode")

        # Add object type
        rid = editor.add_object_type(
            api_name=args.api_name,
            object_id=args.id,
            primary_key=args.primary_key,
            display_name=args.display_name,
            plural_name=args.plural_name,
            description=args.description,
            icon_color=args.icon_color,
            icon_locator=args.icon,
            status=args.status,
            backing_dataset_rid=args.backing_dataset_rid,
            use_shortcode=not args.no_shortcode
        )

        # Get the actual object ID that was created
        obj_type = editor.get_object_type_by_api_name(args.api_name)
        actual_id = obj_type["id"] if obj_type else args.id

        # Save changes
        TransactionManager.save_working_copy(editor.to_dict())
        TransactionManager.add_change_log(
            "add_object_type",
            f"Added object type '{args.api_name}' (ID: {actual_id}, RID: {rid})"
        )

        print_success(f"Added object type '{args.api_name}'")
        print(f"  ID: {actual_id}")
        print(f"  RID: {rid}")
        if args.primary_key:
            print(f"  Primary key: {args.primary_key}")
        if args.backing_dataset_rid:
            print(f"  Backing dataset: {args.backing_dataset_rid}")

    except OntologyEditorError as e:
        print_error(str(e))
        sys.exit(1)
    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_add_property(args):
    """Add a property to an object type"""
    try:
        # Load working copy
        data = TransactionManager.load_working_copy()
        editor = OntologyEditor(data)

        # Add property
        rid = editor.add_property(
            object_type_api_name=args.object_type,
            prop_id=args.prop_id,
            base_type=args.type,
            api_name=args.api_name,
            display_name=args.display_name,
            description=args.description,
            is_array=args.array,
            searchable=args.searchable,
            sortable=args.sortable,
            status=args.status,
            column_name=args.column_name
        )

        # Save changes
        TransactionManager.save_working_copy(editor.to_dict())
        TransactionManager.add_change_log(
            "add_property",
            f"Added property '{args.prop_id}' ({args.type}) to '{args.object_type}' (RID: {rid})"
        )

        print_success(f"Added property '{args.prop_id}' to '{args.object_type}'")
        print(f"  Type: {args.type}")
        if args.array:
            print(f"  Array: yes")
        if args.searchable:
            print(f"  Searchable: yes")
        if args.sortable:
            print(f"  Sortable: yes")
        if args.column_name:
            print(f"  Column: {args.column_name}")
        print(f"  RID: {rid}")

    except OntologyEditorError as e:
        print_error(str(e))
        sys.exit(1)
    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_add_relationship(args):
    """Add a relationship between two object types"""
    try:
        # Load working copy
        data = TransactionManager.load_working_copy()
        editor = OntologyEditor(data)

        # Add relationship
        rid = editor.add_relationship(
            one_type_api_name=args.one_type,
            many_type_api_name=args.many_type,
            relation_id=args.relation_id,
            one_to_many_link_name=args.one_to_many_link,
            many_to_one_link_name=args.many_to_one_link,
            status=args.status
        )

        # Save changes
        TransactionManager.save_working_copy(editor.to_dict())
        TransactionManager.add_change_log(
            "add_relationship",
            f"Added relationship '{args.relation_id}' ({args.one_type} → {args.many_type}, RID: {rid})"
        )

        print_success(f"Added relationship '{args.relation_id}'")
        print(f"  {args.one_type} → {args.many_type}")
        print(f"  RID: {rid}")

    except OntologyEditorError as e:
        print_error(str(e))
        sys.exit(1)
    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_add_action_type(args):
    """Add an action type"""
    try:
        # Load working copy
        data = TransactionManager.load_working_copy()
        editor = OntologyEditor(data)

        # Add action type
        rid = editor.add_action_type(
            api_name=args.api_name,
            display_name=args.display_name,
            description=args.description,
            status=args.status
        )

        # Save changes
        TransactionManager.save_working_copy(editor.to_dict())
        TransactionManager.add_change_log(
            "add_action_type",
            f"Added action type '{args.api_name}' (RID: {rid})"
        )

        print_success(f"Added action type '{args.api_name}'")
        print(f"  RID: {rid}")

    except OntologyEditorError as e:
        print_error(str(e))
        sys.exit(1)
    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_list(args):
    """List ontology contents"""
    try:
        # Load working copy
        data = TransactionManager.load_working_copy()
        editor = OntologyEditor(data)

        if args.object_types or (not args.relationships and not args.action_types):
            # List object types
            object_types = editor.list_object_types()
            print(f"\n{Colors.INFO}Object Types ({len(object_types)}):{Colors.RESET}")
            for obj in object_types:
                print(f"  • {obj['apiName']}")
                print(f"    ID: {obj['id']}")
                print(f"    Properties: {obj['propertyCount']}")

        if args.relationships:
            # List relationships
            relationships = editor.list_relationships()
            print(f"\n{Colors.INFO}Relationships ({len(relationships)}):{Colors.RESET}")
            for rel in relationships:
                print(f"  • {rel['id']}")
                print(f"    {rel['oneType']} → {rel['manyType']}")

        if args.action_types:
            # List action types
            action_types = editor.list_action_types()
            print(f"\n{Colors.INFO}Action Types ({len(action_types)}):{Colors.RESET}")
            for action in action_types:
                print(f"  • {action['apiName']}")
                print(f"    {action['displayName']}")

    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_status(args):
    """Show transaction status"""
    try:
        status = TransactionManager.get_status()
        summary = TransactionManager.get_change_summary()

        print(f"\n{Colors.INFO}Transaction Status:{Colors.RESET}")
        print(f"  Source file: {status['source_file']}")
        print(f"  Started: {status['started_at']}")
        print(f"  Duration: {status['duration_seconds']} seconds")
        print(f"  PID: {status['pid']}")

        print(f"\n{Colors.INFO}Changes ({status['change_count']}):{Colors.RESET}")
        if summary:
            for change_type, count in summary.items():
                display_type = change_type.replace('_', ' ').title()
                print(f"  • {display_type}: {count}")
        else:
            print(f"  (no changes yet)")

        if args.verbose:
            print(f"\n{Colors.INFO}Change Log:{Colors.RESET}")
            for change in status['changes']:
                print(f"  [{change['timestamp']}] {change['type']}")
                print(f"    {change['details']}")

    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_validate(args):
    """Validate the working copy"""
    try:
        # Load working copy
        data = TransactionManager.load_working_copy()

        # Validate
        validator = OntologyValidator()
        is_valid, errors = validator.validate(data)

        # Print results
        error_count = sum(1 for e in errors if e.severity == "ERROR")
        warning_count = sum(1 for e in errors if e.severity == "WARNING")

        if errors:
            for error in errors:
                print(error)

        print()
        if is_valid:
            print_success(f"Ontology is valid")
        else:
            print_error(f"Ontology has errors")

        print(f"  Errors: {error_count}")
        print(f"  Warnings: {warning_count}")

        if not is_valid:
            sys.exit(1)

    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_commit(args):
    """Commit changes"""
    try:
        # Validate first (unless --no-validate flag)
        if not args.no_validate:
            data = TransactionManager.load_working_copy()
            validator = OntologyValidator()
            is_valid, errors = validator.validate(data)

            error_count = sum(1 for e in errors if e.severity == "ERROR")

            if not is_valid:
                print_error("Cannot commit: ontology has validation errors")
                print_error(f"Run 'ontology-cli validate' to see details")
                print_error(f"Use --no-validate to force commit anyway")
                sys.exit(1)

            if error_count == 0 and errors:
                # Only warnings
                warning_count = len(errors)
                print_warning(f"Ontology has {warning_count} warning(s) but no errors")

        # Commit
        file_path = TransactionManager.commit()
        print_info(f"Committed to {file_path}")

    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_rollback(args):
    """Rollback changes"""
    try:
        if not args.force:
            # Confirm
            response = input("Are you sure you want to rollback all changes? (yes/no): ")
            if response.lower() not in ['yes', 'y']:
                print("Rollback cancelled")
                return

        TransactionManager.rollback()

    except NoTransactionError as e:
        print_error(str(e))
        sys.exit(1)


def cmd_llm_guide(args):
    """Print LLM usage guide"""
    # This will be implemented to read from llms.txt
    llms_txt_path = Path(__file__).parent / "llms.txt"
    if llms_txt_path.exists():
        with open(llms_txt_path, 'r') as f:
            print(f.read())
    else:
        print_error("llms.txt file not found")
        sys.exit(1)


# ========== Main CLI ==========

def main():
    parser = argparse.ArgumentParser(
        description="Transactional CLI for editing Palantir Foundry ontology files",
        epilog="Use 'ontology-cli <command> --help' for command-specific help"
    )

    # Global flag for LLM guide
    parser.add_argument(
        '--llm-txt-guide',
        action='store_true',
        help='Print LLM usage guide (llms.txt format)'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # BEGIN command
    p_begin = subparsers.add_parser('begin', help='Start a new transaction')
    p_begin.add_argument('file', help='Ontology JSON file to edit')

    # ADD-OBJECT-TYPE command
    p_add_obj = subparsers.add_parser('add-object-type', help='Add a new object type')
    p_add_obj.add_argument('api_name', help='PascalCase API name (e.g., Part)')
    p_add_obj.add_argument('id', nargs='?', default=None,
                           help='Dotted lowercase ID (e.g., mycompany.part). Auto-generated if not provided.')
    p_add_obj.add_argument('--primary-key', help='Property ID to use as primary key (required if adding properties)')
    p_add_obj.add_argument('--display-name', help='Human-readable display name')
    p_add_obj.add_argument('--plural-name', help='Plural display name')
    p_add_obj.add_argument('--description', help='Description')
    p_add_obj.add_argument('--icon-color', default='#4C90F0', help='Icon color (hex, default: #4C90F0)')
    p_add_obj.add_argument('--icon', default='cube', help='Blueprint icon name (default: cube)')
    p_add_obj.add_argument('--status', choices=['experimental', 'editable', 'example'],
                           default='experimental', help='Status type (default: experimental)')
    p_add_obj.add_argument('--backing-dataset-rid', help='RID of the backing Foundry dataset (e.g., ri.foundry.main.dataset.{uuid})')
    p_add_obj.add_argument('--no-shortcode', action='store_true',
                           help="Don't use detected shortcode prefix in ID")

    # ADD-PROPERTY command
    p_add_prop = subparsers.add_parser('add-property', help='Add a property to an object type')
    p_add_prop.add_argument('object_type', help='API name of the object type')
    p_add_prop.add_argument('prop_id', help='snake_case property ID')
    p_add_prop.add_argument('type', help='Base type (STRING, INTEGER, LONG, DOUBLE, FLOAT, DATE, TIMESTAMP, BOOLEAN, GEOPOINT, GEOHASH, GEOSHAPE, TIME_DEPENDENT)')
    p_add_prop.add_argument('--api-name', help='camelCase API name (auto-generated if not provided)')
    p_add_prop.add_argument('--display-name', help='Human-readable display name')
    p_add_prop.add_argument('--description', help='Description')
    p_add_prop.add_argument('--array', action='store_true', help='Make this an array property')
    p_add_prop.add_argument('--searchable', action='store_true', help='Enable search indexing')
    p_add_prop.add_argument('--sortable', action='store_true', help='Enable sorting in UI')
    p_add_prop.add_argument('--status', choices=['experimental', 'editable', 'example'],
                           default='experimental', help='Status type (default: experimental)')
    p_add_prop.add_argument('--column-name', help='Dataset column name (for mapping to backing dataset). Defaults to prop_id if object has backing dataset')

    # ADD-RELATIONSHIP command
    p_add_rel = subparsers.add_parser('add-relationship', help='Add a relationship between two object types')
    p_add_rel.add_argument('one_type', help='API name of the "one" side object type')
    p_add_rel.add_argument('many_type', help='API name of the "many" side object type')
    p_add_rel.add_argument('relation_id', help='ID for the relationship')
    p_add_rel.add_argument('--one-to-many-link', help='API name for one→many link (auto-generated if not provided)')
    p_add_rel.add_argument('--many-to-one-link', help='API name for many→one link (auto-generated if not provided)')
    p_add_rel.add_argument('--status', choices=['experimental', 'editable', 'example'],
                           default='experimental', help='Status type (default: experimental)')

    # ADD-ACTION-TYPE command
    p_add_action = subparsers.add_parser('add-action-type', help='Add an action type')
    p_add_action.add_argument('api_name', help='camelCase API name')
    p_add_action.add_argument('--display-name', help='Human-readable display name')
    p_add_action.add_argument('--description', help='Description')
    p_add_action.add_argument('--status', choices=['experimental', 'editable', 'example'],
                             default='experimental', help='Status type (default: experimental)')

    # LIST command
    p_list = subparsers.add_parser('list', help='List ontology contents')
    p_list.add_argument('--object-types', action='store_true', help='List object types')
    p_list.add_argument('--relationships', action='store_true', help='List relationships')
    p_list.add_argument('--action-types', action='store_true', help='List action types')

    # STATUS command
    p_status = subparsers.add_parser('status', help='Show transaction status')
    p_status.add_argument('--verbose', '-v', action='store_true', help='Show detailed change log')

    # VALIDATE command
    p_validate = subparsers.add_parser('validate', help='Validate the working copy')

    # COMMIT command
    p_commit = subparsers.add_parser('commit', help='Commit changes')
    p_commit.add_argument('--no-validate', action='store_true', help='Skip validation before commit')

    # ROLLBACK command
    p_rollback = subparsers.add_parser('rollback', help='Rollback changes')
    p_rollback.add_argument('--force', '-f', action='store_true', help='Skip confirmation prompt')

    args = parser.parse_args()

    # Handle --llm-txt-guide global flag
    if args.llm_txt_guide:
        cmd_llm_guide(args)
        sys.exit(0)

    # Dispatch to command handler
    if args.command == 'begin':
        cmd_begin(args)
    elif args.command == 'add-object-type':
        cmd_add_object_type(args)
    elif args.command == 'add-property':
        cmd_add_property(args)
    elif args.command == 'add-relationship':
        cmd_add_relationship(args)
    elif args.command == 'add-action-type':
        cmd_add_action_type(args)
    elif args.command == 'list':
        cmd_list(args)
    elif args.command == 'status':
        cmd_status(args)
    elif args.command == 'validate':
        cmd_validate(args)
    elif args.command == 'commit':
        cmd_commit(args)
    elif args.command == 'rollback':
        cmd_rollback(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()

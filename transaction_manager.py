#!/usr/bin/env python3
"""
Transaction Manager for Ontology Editing

Manages transactional state for ontology file modifications with locking,
commit, and rollback capabilities.
"""

import json
import os
import shutil
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any


class TransactionError(Exception):
    """Base exception for transaction errors"""
    pass


class TransactionLockError(TransactionError):
    """Raised when transaction is already locked"""
    pass


class NoTransactionError(TransactionError):
    """Raised when no transaction is in progress"""
    pass


class TransactionManager:
    """Manages ontology file transactions with locking and staging"""

    TRANSACTION_DIR = Path(".ontology-transaction")
    LOCK_FILE = TRANSACTION_DIR / "lock"
    METADATA_FILE = TRANSACTION_DIR / "metadata.json"
    ORIGINAL_FILE = TRANSACTION_DIR / "original.json"
    WORKING_FILE = TRANSACTION_DIR / "working.json"

    def __init__(self):
        pass

    @classmethod
    def begin(cls, source_file: Path) -> "TransactionManager":
        """
        Start a new transaction.

        Args:
            source_file: Path to the ontology JSON file to edit

        Returns:
            TransactionManager instance

        Raises:
            TransactionLockError: If a transaction is already in progress
            FileNotFoundError: If source file doesn't exist
            ValueError: If source file is not valid JSON
        """
        source_file = Path(source_file).resolve()

        if not source_file.exists():
            raise FileNotFoundError(f"Source file not found: {source_file}")

        # Check if transaction already exists
        if cls.is_locked():
            lock_info = cls.get_lock_info()
            raise TransactionLockError(
                f"Transaction already in progress (PID: {lock_info['pid']}, "
                f"started: {lock_info['started_at']})"
            )

        # Validate source file is valid JSON
        try:
            with open(source_file, 'r') as f:
                ontology_data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in source file: {e}")

        # Create transaction directory
        cls.TRANSACTION_DIR.mkdir(exist_ok=True)

        # Create lock file
        lock_data = {
            "pid": os.getpid(),
            "started_at": datetime.now().isoformat(),
            "source_file": str(source_file)
        }
        with open(cls.LOCK_FILE, 'w') as f:
            json.dump(lock_data, f, indent=2)

        # Copy original file
        shutil.copy2(source_file, cls.ORIGINAL_FILE)

        # Create working copy
        with open(cls.WORKING_FILE, 'w') as f:
            json.dump(ontology_data, f, indent=2)

        # Create metadata
        metadata = {
            "source_file": str(source_file),
            "started_at": datetime.now().isoformat(),
            "changes": []
        }
        with open(cls.METADATA_FILE, 'w') as f:
            json.dump(metadata, f, indent=2)

        print(f"✓ Transaction started on {source_file.name}")
        print(f"  Working directory: {cls.TRANSACTION_DIR.resolve()}")

        return cls()

    @classmethod
    def is_locked(cls) -> bool:
        """Check if a transaction is currently locked"""
        # Simply check if lock file exists
        # Don't check PID - CLI runs in separate processes for each command
        return cls.LOCK_FILE.exists()

    @classmethod
    def get_lock_info(cls) -> Optional[Dict[str, Any]]:
        """Get information about current lock"""
        if not cls.LOCK_FILE.exists():
            return None

        try:
            with open(cls.LOCK_FILE, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return None

    @classmethod
    def _cleanup_stale_lock(cls):
        """Remove stale lock and transaction directory"""
        if cls.TRANSACTION_DIR.exists():
            shutil.rmtree(cls.TRANSACTION_DIR)

    @classmethod
    def require_transaction(cls):
        """Raise error if no transaction is in progress"""
        if not cls.is_locked():
            raise NoTransactionError(
                "No transaction in progress. Start one with: ontology-cli begin <file>"
            )

    @classmethod
    def load_working_copy(cls) -> Dict:
        """Load the current working copy of the ontology"""
        cls.require_transaction()

        with open(cls.WORKING_FILE, 'r') as f:
            return json.load(f)

    @classmethod
    def save_working_copy(cls, data: Dict):
        """Save changes to the working copy"""
        cls.require_transaction()

        with open(cls.WORKING_FILE, 'w') as f:
            json.dump(data, f, indent=2)

    @classmethod
    def add_change_log(cls, change_type: str, details: str):
        """Add an entry to the change log"""
        cls.require_transaction()

        with open(cls.METADATA_FILE, 'r') as f:
            metadata = json.load(f)

        metadata['changes'].append({
            "timestamp": datetime.now().isoformat(),
            "type": change_type,
            "details": details
        })

        with open(cls.METADATA_FILE, 'w') as f:
            json.dump(metadata, f, indent=2)

    @classmethod
    def get_status(cls) -> Dict[str, Any]:
        """Get current transaction status"""
        cls.require_transaction()

        with open(cls.METADATA_FILE, 'r') as f:
            metadata = json.load(f)

        lock_info = cls.get_lock_info()

        # Calculate duration
        started_at = datetime.fromisoformat(metadata['started_at'])
        duration = datetime.now() - started_at

        return {
            "source_file": metadata['source_file'],
            "started_at": metadata['started_at'],
            "duration_seconds": int(duration.total_seconds()),
            "pid": lock_info.get('pid'),
            "changes": metadata['changes'],
            "change_count": len(metadata['changes'])
        }

    @classmethod
    def commit(cls) -> Path:
        """
        Commit changes to the original file.

        Returns:
            Path to the committed file

        Raises:
            NoTransactionError: If no transaction in progress
        """
        cls.require_transaction()

        # Get source file path
        with open(cls.METADATA_FILE, 'r') as f:
            metadata = json.load(f)

        source_file = Path(metadata['source_file'])

        # Load working copy
        with open(cls.WORKING_FILE, 'r') as f:
            working_data = json.load(f)

        # Write to source file
        with open(source_file, 'w') as f:
            json.dump(working_data, f, indent=2)

        print(f"✓ Changes committed to {source_file.name}")
        print(f"  {len(metadata['changes'])} change(s) applied")

        # Clean up transaction
        cls._cleanup()

        return source_file

    @classmethod
    def rollback(cls):
        """Discard all changes and restore original"""
        cls.require_transaction()

        with open(cls.METADATA_FILE, 'r') as f:
            metadata = json.load(f)

        print(f"✓ Transaction rolled back")
        print(f"  {len(metadata['changes'])} change(s) discarded")

        # Clean up transaction
        cls._cleanup()

    @classmethod
    def _cleanup(cls):
        """Remove transaction directory and all files"""
        if cls.TRANSACTION_DIR.exists():
            shutil.rmtree(cls.TRANSACTION_DIR)

    @classmethod
    def get_change_summary(cls) -> Dict[str, int]:
        """Get summary of changes by type"""
        cls.require_transaction()

        with open(cls.METADATA_FILE, 'r') as f:
            metadata = json.load(f)

        summary = {}
        for change in metadata['changes']:
            change_type = change['type']
            summary[change_type] = summary.get(change_type, 0) + 1

        return summary

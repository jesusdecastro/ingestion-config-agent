#!/usr/bin/env python3
"""
CLI utility for ODCS Agent storage management.

Provides command-line tools for testing and managing the storage system.
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Optional

from . import initialize_storage, get_storage_manager
from .sample_data import populate_sample_data


def init_command(args):
    """Initialize storage system."""
    print(f"Initializing storage at: {args.path}")
    
    try:
        storage_manager = initialize_storage(args.path)
        print("✓ Storage directories created")
        
        if args.sample_data:
            print("Creating sample data...")
            results = populate_sample_data(storage_manager)
            
            print(f"✓ Created {results['templates']} templates")
            print(f"✓ Created {results['contracts']} contracts")
            print(f"✓ Created {results['documents']} documents")
            
            if results['errors']:
                print("⚠ Errors occurred:")
                for error in results['errors']:
                    print(f"  - {error}")
        
        print("Storage initialization complete!")
        
    except Exception as e:
        print(f"✗ Failed to initialize storage: {e}")
        sys.exit(1)


def list_command(args):
    """List storage contents."""
    try:
        storage_manager = get_storage_manager(args.path)
        
        if args.type in ['all', 'contracts']:
            contracts = storage_manager.datacontracts.list_datacontracts()
            print(f"\nDataContracts ({len(contracts)}):")
            for contract in contracts:
                print(f"  - {contract['id']} (v{contract['version']}) - {contract['owner']}")
        
        if args.type in ['all', 'templates']:
            templates = storage_manager.templates.list_templates()
            print(f"\nTemplates ({len(templates)}):")
            for template in templates:
                print(f"  - {template.id} ({template.category}) - {template.name}")
        
        if args.type in ['all', 'documents']:
            documents = storage_manager.knowledge_base.list_documents()
            print(f"\nKnowledge Base Documents ({len(documents)}):")
            for doc in documents:
                title = doc['metadata'].get('title', doc['document_id'])
                print(f"  - {doc['document_id']} - {title}")
        
        if args.type in ['all', 'stats']:
            stats = storage_manager.get_storage_stats()
            print(f"\nStorage Statistics:")
            print(f"  - Path: {stats['storage_path']}")
            print(f"  - Contracts: {stats['contracts_count']}")
            print(f"  - Templates: {stats['templates_count']}")
            print(f"  - Documents: {stats['documents_count']}")
            
    except Exception as e:
        print(f"✗ Failed to list storage contents: {e}")
        sys.exit(1)


def export_command(args):
    """Export a DataContract."""
    try:
        storage_manager = get_storage_manager(args.path)
        
        # Export the contract
        data = storage_manager.datacontracts.export_datacontract(args.contract_id, args.format)
        
        if args.output:
            Path(args.output).write_bytes(data)
            print(f"✓ Exported contract {args.contract_id} to {args.output}")
        else:
            print(data.decode('utf-8'))
            
    except Exception as e:
        print(f"✗ Failed to export contract: {e}")
        sys.exit(1)


def import_command(args):
    """Import a DataContract."""
    try:
        storage_manager = get_storage_manager(args.path)
        
        # Read the file
        data = Path(args.file).read_text(encoding='utf-8')
        
        # Import the contract
        contract_id = storage_manager.datacontracts.import_datacontract(
            data, 
            args.contract_id,
            args.merge
        )
        
        print(f"✓ Imported contract as: {contract_id}")
        
    except Exception as e:
        print(f"✗ Failed to import contract: {e}")
        sys.exit(1)


def backup_command(args):
    """Create a backup of storage."""
    try:
        storage_manager = get_storage_manager(args.path)
        storage_manager.backup_storage(args.backup_path)
        print(f"✓ Backup created at: {args.backup_path}")
        
    except Exception as e:
        print(f"✗ Failed to create backup: {e}")
        sys.exit(1)


def restore_command(args):
    """Restore storage from backup."""
    try:
        storage_manager = get_storage_manager(args.path)
        storage_manager.restore_storage(args.backup_path)
        print(f"✓ Storage restored from: {args.backup_path}")
        
    except Exception as e:
        print(f"✗ Failed to restore from backup: {e}")
        sys.exit(1)


def search_command(args):
    """Search templates."""
    try:
        storage_manager = get_storage_manager(args.path)
        results = storage_manager.templates.search_templates(args.query)
        
        print(f"\nSearch Results for '{args.query}' ({len(results)}):")
        for result in results:
            print(f"  - Score: {result.relevance_score:.2f}")
            print(f"    Source: {result.source}")
            print(f"    Content: {result.content}")
            print()
            
    except Exception as e:
        print(f"✗ Failed to search templates: {e}")
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(description="ODCS Agent Storage CLI")
    parser.add_argument(
        "--path", 
        default="./data", 
        help="Storage base path (default: ./data)"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Init command
    init_parser = subparsers.add_parser("init", help="Initialize storage system")
    init_parser.add_argument(
        "--sample-data", 
        action="store_true", 
        help="Create sample data"
    )
    init_parser.set_defaults(func=init_command)
    
    # List command
    list_parser = subparsers.add_parser("list", help="List storage contents")
    list_parser.add_argument(
        "--type", 
        choices=["all", "contracts", "templates", "documents", "stats"],
        default="all",
        help="Type of content to list"
    )
    list_parser.set_defaults(func=list_command)
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export a DataContract")
    export_parser.add_argument("contract_id", help="Contract ID to export")
    export_parser.add_argument(
        "--format", 
        choices=["json", "yaml"], 
        default="json",
        help="Export format"
    )
    export_parser.add_argument("--output", help="Output file path")
    export_parser.set_defaults(func=export_command)
    
    # Import command
    import_parser = subparsers.add_parser("import", help="Import a DataContract")
    import_parser.add_argument("file", help="File to import")
    import_parser.add_argument("--contract-id", help="Contract ID (auto-generated if not provided)")
    import_parser.add_argument("--merge", action="store_true", help="Merge with existing contract")
    import_parser.set_defaults(func=import_command)
    
    # Backup command
    backup_parser = subparsers.add_parser("backup", help="Create storage backup")
    backup_parser.add_argument("backup_path", help="Backup directory path")
    backup_parser.set_defaults(func=backup_command)
    
    # Restore command
    restore_parser = subparsers.add_parser("restore", help="Restore from backup")
    restore_parser.add_argument("backup_path", help="Backup directory path")
    restore_parser.set_defaults(func=restore_command)
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search templates")
    search_parser.add_argument("query", help="Search query")
    search_parser.set_defaults(func=search_command)
    
    # Parse arguments and execute command
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    args.func(args)


if __name__ == "__main__":
    main()
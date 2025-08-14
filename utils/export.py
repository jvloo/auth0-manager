"""Export utilities for Auth0 Manager"""

import json
import csv
from pathlib import Path
from typing import List, Any, Dict, Optional
from datetime import datetime

from core.models import User, Organization


class ExportManager:
    """Handles data export operations"""
    
    @staticmethod
    def export_users(users: List[User], 
                    filepath: Path,
                    format: str = "json") -> bool:
        """Export users to file
        
        Args:
            users: List of User objects
            filepath: Output file path
            format: Export format (json or csv)
            
        Returns:
            True if successful
        """
        try:
            if format.lower() == "csv":
                return ExportManager._export_users_csv(users, filepath)
            else:
                return ExportManager._export_users_json(users, filepath)
        except Exception as e:
            print(f"Export failed: {e}")
            return False
    
    @staticmethod
    def _export_users_json(users: List[User], filepath: Path) -> bool:
        """Export users to JSON"""
        try:
            data = [user.to_dict() for user in users]
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def _export_users_csv(users: List[User], filepath: Path) -> bool:
        """Export users to CSV"""
        try:
            if not users:
                # Write empty file
                filepath.touch()
                return True
            
            fieldnames = [
                'user_id', 'email', 'name', 'created_at', 
                'last_login', 'email_verified', 'blocked', 'connection'
            ]
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for user in users:
                    writer.writerow(user.to_dict())
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def export_organizations(organizations: List[Organization],
                           member_counts: Dict[str, int],
                           filepath: Path,
                           format: str = "json") -> bool:
        """Export organizations to file
        
        Args:
            organizations: List of Organization objects
            member_counts: Dictionary of org_id to member count
            filepath: Output file path
            format: Export format (json or csv)
            
        Returns:
            True if successful
        """
        try:
            if format.lower() == "csv":
                return ExportManager._export_orgs_csv(organizations, member_counts, filepath)
            else:
                return ExportManager._export_orgs_json(organizations, member_counts, filepath)
        except Exception as e:
            print(f"Export failed: {e}")
            return False
    
    @staticmethod
    def _export_orgs_json(organizations: List[Organization],
                         member_counts: Dict[str, int],
                         filepath: Path) -> bool:
        """Export organizations to JSON"""
        try:
            data = {
                'timestamp': datetime.now().isoformat(),
                'total_organizations': len(organizations),
                'organizations': []
            }
            
            for org in organizations:
                org_data = org.to_dict()
                org_data['member_count'] = member_counts.get(org.id, 0)
                data['organizations'].append(org_data)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def _export_orgs_csv(organizations: List[Organization],
                        member_counts: Dict[str, int],
                        filepath: Path) -> bool:
        """Export organizations to CSV"""
        try:
            fieldnames = ['id', 'name', 'display_name', 'member_count']
            
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for org in organizations:
                    row = {
                        'id': org.id,
                        'name': org.name,
                        'display_name': org.display_name,
                        'member_count': member_counts.get(org.id, 0)
                    }
                    writer.writerow(row)
            
            return True
        except Exception:
            return False
    
    @staticmethod
    def generate_cleanup_report(results: Dict[str, List[str]],
                              filepath: Path,
                              dry_run: bool = True) -> bool:
        """Generate cleanup operation report
        
        Args:
            results: Cleanup results dictionary
            filepath: Output file path
            dry_run: Whether this was a dry run
            
        Returns:
            True if successful
        """
        try:
            report = {
                'timestamp': datetime.now().isoformat(),
                'dry_run': dry_run,
                'summary': {
                    'processed': len(results.get('processed', [])),
                    'failed': len(results.get('failed', [])),
                    'skipped': len(results.get('skipped', []))
                },
                'details': results
            }
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, default=str)
            
            return True
        except Exception:
            return False
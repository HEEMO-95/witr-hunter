"""
WITR Hunter Knowledge Base - Persistent security intelligence
Stores trust/suspicious lists, lessons learned, and investigation history
"""

import json
import os
import hashlib
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path


class KnowledgeBase:
    """
    Persistent knowledge base for security investigations
    Tracks trusted/suspicious processes to avoid repeated investigations
    """

    DEFAULT_KB_PATH = os.path.join(os.path.expanduser("~"), ".witr", "knowledge.json")
    SCHEMA_VERSION = "1.0"

    def __init__(self, kb_path: str = None, auto_skip_trusted: bool = True,
                 re_verify_days: int = 30, confidence_threshold: float = 0.80):
        """
        Initialize Knowledge Base

        Args:
            kb_path: Path to knowledge base file (default: ~/.witr/knowledge.json)
            auto_skip_trusted: Skip investigation of trusted processes
            re_verify_days: Re-verify trusted items after N days
            confidence_threshold: Minimum confidence to auto-skip (0.0-1.0)
        """
        self.kb_path = kb_path or self.DEFAULT_KB_PATH
        self.auto_skip_trusted = auto_skip_trusted
        self.re_verify_days = re_verify_days
        self.confidence_threshold = confidence_threshold

        # Ensure directory exists
        os.makedirs(os.path.dirname(self.kb_path), exist_ok=True)

        # Load or initialize
        self.data = self._load()

    def _load(self) -> Dict[str, Any]:
        """Load knowledge base from disk"""
        if os.path.exists(self.kb_path):
            try:
                with open(self.kb_path, 'r') as f:
                    data = json.load(f)

                # Verify integrity
                if self._verify_integrity(data):
                    print(f"📚 Loaded knowledge base: {len(data.get('trust_list', {}).get('processes', {}))} trusted, "
                          f"{len(data.get('suspicious_list', {}).get('processes', {}))} suspicious")
                    return data
                else:
                    print("⚠️  Knowledge base integrity check failed - creating fresh KB")
                    return self._create_fresh_kb()
            except Exception as e:
                print(f"⚠️  Error loading knowledge base: {e}")
                return self._create_fresh_kb()
        else:
            print("📚 Creating new knowledge base")
            return self._create_fresh_kb()

    def _create_fresh_kb(self) -> Dict[str, Any]:
        """Create a fresh knowledge base structure"""
        return {
            "version": 1,
            "schema_version": self.SCHEMA_VERSION,
            "created": datetime.now().isoformat(),
            "last_updated": datetime.now().isoformat(),
            "machine_id": self._get_machine_id(),
            "signature": "",

            "trust_list": {
                "processes": {},
                "network_patterns": {},
            },

            "suspicious_list": {
                "processes": {},
                "patterns": {}
            },

            "lessons_learned": [],

            "statistics": {
                "total_investigations": 0,
                "investigations_skipped": 0,
                "true_positives": 0,
                "false_positives": 0,
                "trusted_items": 0,
                "suspicious_items": 0,
                "total_cost_saved": 0.0,
                "total_time_saved_seconds": 0
            },

            "system_baseline": {
                "os": self._get_os_info(),
                "common_processes": [],
                "common_ports": [],
                "installed_software": []
            }
        }

    def _get_machine_id(self) -> str:
        """Generate stable machine identifier"""
        try:
            import platform
            machine_info = f"{platform.node()}_{platform.system()}_{platform.machine()}"
            return hashlib.sha256(machine_info.encode()).hexdigest()[:16]
        except:
            return "unknown"

    def _get_os_info(self) -> str:
        """Get OS information"""
        try:
            import platform
            return f"{platform.system()} {platform.release()}"
        except:
            return "Unknown"

    def _compute_signature(self, data: Dict[str, Any]) -> str:
        """Compute signature for integrity verification"""
        # Remove signature field for computation
        data_copy = data.copy()
        data_copy.pop('signature', None)

        # Compute hash
        data_str = json.dumps(data_copy, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()

    def _verify_integrity(self, data: Dict[str, Any]) -> bool:
        """Verify knowledge base hasn't been tampered with"""
        stored_sig = data.get('signature', '')
        if not stored_sig:
            return True  # New KB, no signature yet

        computed_sig = self._compute_signature(data)
        return stored_sig == computed_sig

    def save(self):
        """Save knowledge base to disk with integrity signature"""
        self.data['last_updated'] = datetime.now().isoformat()
        self.data['version'] = self.data.get('version', 0) + 1

        # Compute and add signature
        self.data['signature'] = self._compute_signature(self.data)

        # Save to file
        with open(self.kb_path, 'w') as f:
            json.dump(self.data, f, indent=2)

        print(f"💾 Knowledge base saved (version {self.data['version']})")

    def _make_process_key(self, process_name: str, port: Optional[int] = None,
                         address: Optional[str] = None, pid: Optional[int] = None) -> str:
        """Create unique key for process identification"""
        # Normalize: lowercase and remove .exe extension
        normalized_name = process_name.lower().replace('.exe', '')
        parts = [normalized_name]
        if port:
            parts.append(str(port))
        if address:
            parts.append(address)
        if pid:
            parts.append(f"pid{pid}")
        return ":".join(parts)

    def should_investigate(self, process_name: str, port: Optional[int] = None,
                          address: Optional[str] = None) -> Tuple[bool, str, float]:
        """
        Determine if process should be investigated

        Returns:
            (should_investigate, reason, estimated_cost_saved)
        """
        key = self._make_process_key(process_name, port, address)

        # Check trust list
        trust_entry = self.data['trust_list']['processes'].get(key)
        if trust_entry:
            # Check if needs re-verification
            last_verified = datetime.fromisoformat(trust_entry['last_verified'])
            days_since = (datetime.now() - last_verified).days

            if days_since > self.re_verify_days:
                return True, f"Trusted but needs re-verification (last verified {days_since} days ago)", 0.0

            # Check confidence threshold
            confidence = trust_entry.get('confidence', 1.0)
            if confidence < self.confidence_threshold:
                return True, f"Low confidence ({confidence:.2f}) - needs verification", 0.0

            # Auto-skip if enabled and high confidence
            if self.auto_skip_trusted:
                avg_cost = trust_entry.get('average_investigation_cost', 0.30)
                return False, trust_entry.get('reason', 'Previously verified as trusted'), avg_cost

        # Check suspicious list (high priority)
        sus_entry = self.data['suspicious_list']['processes'].get(key)
        if sus_entry:
            priority = sus_entry.get('priority', 'MEDIUM')
            return True, f"⚠️  Previously flagged as {priority} priority suspicious", 0.0

        # Unknown - needs investigation
        return True, "Unknown process - requires investigation", 0.0

    def add_to_trust_list(self, process_name: str, reason: str,
                         port: Optional[int] = None, address: Optional[str] = None,
                         confidence: float = 0.95, tags: List[str] = None,
                         investigation_cost: float = 0.0, details: Dict[str, Any] = None):
        """Add process to trust list"""
        key = self._make_process_key(process_name, port, address)

        existing = self.data['trust_list']['processes'].get(key)

        if existing:
            # Update existing entry
            existing['last_verified'] = datetime.now().isoformat()
            existing['investigations'] = existing.get('investigations', 0) + 1
            existing['confidence'] = max(existing.get('confidence', 0), confidence)
            existing['reason'] = reason  # Update with latest reason

            # Update cost tracking
            prev_cost = existing.get('average_investigation_cost', 0)
            count = existing['investigations']
            existing['average_investigation_cost'] = ((prev_cost * (count - 1)) + investigation_cost) / count
        else:
            # New entry
            self.data['trust_list']['processes'][key] = {
                "first_seen": datetime.now().isoformat(),
                "last_verified": datetime.now().isoformat(),
                "investigations": 1,
                "verdict": "TRUSTED",
                "reason": reason,
                "confidence": confidence,
                "auto_skip": self.auto_skip_trusted,
                "tags": tags or [],
                "average_investigation_cost": investigation_cost,
                "details": details or {}
            }
            self.data['statistics']['trusted_items'] += 1

        self.save()
        print(f"✅ Added to trust list: {key}")

    def add_to_suspicious_list(self, process_name: str, reason: str,
                               port: Optional[int] = None, address: Optional[str] = None,
                               priority: str = "MEDIUM", confidence: float = 0.80,
                               tags: List[str] = None, details: Dict[str, Any] = None):
        """Add process to suspicious list"""
        key = self._make_process_key(process_name, port, address)

        existing = self.data['suspicious_list']['processes'].get(key)

        if existing:
            # Update existing
            existing['last_seen'] = datetime.now().isoformat()
            existing['sightings'] = existing.get('sightings', 0) + 1
            existing['priority'] = priority  # Update priority
        else:
            # New entry
            self.data['suspicious_list']['processes'][key] = {
                "first_seen": datetime.now().isoformat(),
                "last_seen": datetime.now().isoformat(),
                "sightings": 1,
                "verdict": "SUSPICIOUS",
                "reason": reason,
                "confidence": confidence,
                "priority": priority,
                "requires_investigation": True,
                "tags": tags or [],
                "details": details or {}
            }
            self.data['statistics']['suspicious_items'] += 1

        self.save()
        print(f"⚠️  Added to suspicious list: {key} (priority: {priority})")

    def add_lesson(self, finding: str, conclusion: str, cost_saved: float = 0.0,
                   verification_method: str = "", apply_to_future: bool = True,
                   pattern: str = ""):
        """Add lesson learned from investigation"""
        lesson = {
            "date": datetime.now().isoformat(),
            "finding": finding,
            "conclusion": conclusion,
            "verification": verification_method,
            "cost_saved": cost_saved,
            "apply_to_future": apply_to_future,
            "pattern": pattern
        }

        self.data['lessons_learned'].append(lesson)
        self.data['statistics']['total_cost_saved'] += cost_saved

        self.save()
        print(f"📖 Lesson learned: {finding[:50]}...")

    def record_investigation(self, skipped: bool = False, cost: float = 0.0,
                           time_seconds: int = 0, true_positive: bool = False):
        """Record investigation statistics"""
        stats = self.data['statistics']

        if skipped:
            stats['investigations_skipped'] += 1
            stats['total_cost_saved'] += cost
            stats['total_time_saved_seconds'] += time_seconds
        else:
            stats['total_investigations'] += 1
            if true_positive:
                stats['true_positives'] += 1

        self.save()

    def get_statistics(self) -> Dict[str, Any]:
        """Get knowledge base statistics"""
        return self.data['statistics'].copy()

    def get_recent_lessons(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get recent lessons learned"""
        return self.data['lessons_learned'][-limit:]

    def search_similar_processes(self, process_name: str, limit: int = 5) -> List[Tuple[str, Dict[str, Any]]]:
        """Search for similar processes in trust/suspicious lists"""
        results = []

        # Search trust list
        for key, entry in self.data['trust_list']['processes'].items():
            if process_name.lower() in key.lower():
                results.append(("TRUSTED", key, entry))

        # Search suspicious list
        for key, entry in self.data['suspicious_list']['processes'].items():
            if process_name.lower() in key.lower():
                results.append(("SUSPICIOUS", key, entry))

        return results[:limit]

    def export_summary(self) -> str:
        """Export human-readable summary"""
        stats = self.data['statistics']

        summary = f"""
╔═══════════════════════════════════════════════════════════════╗
║              WITR HUNTER KNOWLEDGE BASE SUMMARY              ║
╚═══════════════════════════════════════════════════════════════╝

📊 STATISTICS:
   Total Investigations: {stats['total_investigations']}
   Investigations Skipped: {stats['investigations_skipped']}
   Cost Saved: ${stats['total_cost_saved']:.2f}
   Time Saved: {stats['total_time_saved_seconds'] // 60} minutes

✅ TRUST LIST:
   Trusted Processes: {stats['trusted_items']}
   Auto-skip Enabled: {self.auto_skip_trusted}

⚠️  SUSPICIOUS LIST:
   Suspicious Processes: {stats['suspicious_items']}

📖 LESSONS LEARNED: {len(self.data['lessons_learned'])}

🔧 CONFIGURATION:
   Re-verify After: {self.re_verify_days} days
   Confidence Threshold: {self.confidence_threshold}
   KB Path: {self.kb_path}
   Version: {self.data['version']}

═══════════════════════════════════════════════════════════════
"""
        return summary

    def clear_trust_list(self):
        """Clear all trusted items (use with caution!)"""
        count = len(self.data['trust_list']['processes'])
        self.data['trust_list']['processes'] = {}
        self.data['statistics']['trusted_items'] = 0
        self.save()
        print(f"🗑️  Cleared {count} trusted items")

    def remove_from_trust_list(self, process_name: str, port: Optional[int] = None,
                               address: Optional[str] = None):
        """Remove specific process from trust list"""
        key = self._make_process_key(process_name, port, address)
        if key in self.data['trust_list']['processes']:
            del self.data['trust_list']['processes'][key]
            self.data['statistics']['trusted_items'] -= 1
            self.save()
            print(f"🗑️  Removed from trust list: {key}")
            return True
        return False


# Utility functions for command-line usage
def main():
    """CLI for knowledge base management"""
    import sys

    if len(sys.argv) < 2:
        print("""
WITR Hunter Knowledge Base CLI

Usage:
  python knowledge_base.py summary          - Show KB summary
  python knowledge_base.py list trusted     - List trusted processes
  python knowledge_base.py list suspicious  - List suspicious processes
  python knowledge_base.py lessons          - Show recent lessons
  python knowledge_base.py clear trust      - Clear trust list
  python knowledge_base.py export           - Export full KB to JSON
        """)
        return

    kb = KnowledgeBase()
    command = sys.argv[1].lower()

    if command == "summary":
        print(kb.export_summary())

    elif command == "list":
        if len(sys.argv) < 3:
            print("Specify: trusted or suspicious")
            return

        list_type = sys.argv[2].lower()
        if list_type == "trusted":
            for key, entry in kb.data['trust_list']['processes'].items():
                print(f"✅ {key}")
                print(f"   Reason: {entry['reason']}")
                print(f"   Last verified: {entry['last_verified']}")
                print(f"   Confidence: {entry['confidence']:.2f}")
                print()

        elif list_type == "suspicious":
            for key, entry in kb.data['suspicious_list']['processes'].items():
                print(f"⚠️  {key} [{entry['priority']}]")
                print(f"   Reason: {entry['reason']}")
                print(f"   Sightings: {entry['sightings']}")
                print()

    elif command == "lessons":
        print("📖 Recent Lessons Learned:\n")
        for i, lesson in enumerate(kb.get_recent_lessons(10), 1):
            print(f"{i}. {lesson['finding']}")
            print(f"   Conclusion: {lesson['conclusion']}")
            print(f"   Cost saved: ${lesson.get('cost_saved', 0):.2f}")
            print()

    elif command == "clear":
        if len(sys.argv) < 3 or sys.argv[2] != "trust":
            print("Usage: python knowledge_base.py clear trust")
            return

        confirm = input("Are you sure you want to clear the trust list? (yes/no): ")
        if confirm.lower() == "yes":
            kb.clear_trust_list()
            print("Trust list cleared")

    elif command == "export":
        output_file = "witr_knowledge_export.json"
        with open(output_file, 'w') as f:
            json.dump(kb.data, f, indent=2)
        print(f"Exported to {output_file}")

    else:
        print(f"Unknown command: {command}")


if __name__ == "__main__":
    main()

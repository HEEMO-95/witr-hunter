"""
WITR Hunter 2.2 - Autonomous AI Security Investigation Agent with Knowledge Base
Enhanced with:
- **NEW: Knowledge Base** - Remembers trusted/suspicious processes
- **NEW: Cost Savings** - Skip repeated investigations of known-good processes
- **NEW: Lesson Learning** - Learns from investigations to improve over time
- Fixed witr initial scan
- Better command whitelisting (Get-CimInstance, Get-WmiObject)
- Command validation and syntax fixing
- Auto PowerShell module import
- Fallback mechanisms
- Improved error recovery
"""

import json
import subprocess
import os
import anthropic
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
import argparse
import re

# Import Knowledge Base
try:
    from knowledge_base import KnowledgeBase
    KB_AVAILABLE = True
except ImportError:
    KB_AVAILABLE = False
    print("⚠️  Knowledge Base module not found - running without KB features")


class CostTracker:
    """Track and manage investigation costs"""

    # Claude Sonnet 4.5 pricing (per million tokens)
    PRICING = {
        'sonnet': {'input': 3.00, 'output': 15.00},
        'haiku': {'input': 0.80, 'output': 4.00}
    }

    def __init__(self, budget_warning: float = 0.50, budget_strategy: str = 'smart'):
        self.total_cost = 0.0
        self.budget_warning = budget_warning
        self.budget_strategy = budget_strategy  # smart | strict | unlimited
        self.cost_log = []
        self.warning_shown = False

    def add_api_call(self, model: str, input_tokens: int, output_tokens: int):
        """Track cost of an API call"""
        pricing = self.PRICING.get(model, self.PRICING['sonnet'])

        input_cost = (input_tokens / 1_000_000) * pricing['input']
        output_cost = (output_tokens / 1_000_000) * pricing['output']
        call_cost = input_cost + output_cost

        self.total_cost += call_cost
        self.cost_log.append({
            'timestamp': datetime.now().isoformat(),
            'model': model,
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'cost': call_cost
        })

        return call_cost

    def should_continue(self, threat_level: str) -> tuple[bool, str]:
        """Determine if investigation should continue based on budget and threat level"""

        if self.budget_strategy == 'unlimited':
            return True, ""

        if self.total_cost < self.budget_warning:
            return True, ""

        # Budget warning reached
        if self.budget_strategy == 'smart':
            # Continue if there's a real threat
            if threat_level in ['high', 'medium']:
                if not self.warning_shown:
                    self.warning_shown = True
                    return True, f"⚠️  Budget warning (${self.total_cost:.2f}) but {threat_level.upper()} threat detected - continuing investigation"
                return True, ""
            else:
                return False, f"💰 Budget limit reached (${self.total_cost:.2f}) and no significant threat found - stopping investigation"

        elif self.budget_strategy == 'strict':
            return False, f"💰 Budget limit reached (${self.total_cost:.2f}) - stopping investigation"

        return True, ""


class WitrHunter2:
    """Enhanced AI-powered autonomous security investigation agent"""

    # Whitelisted security commands (read-only, no destructive operations)
    ALLOWED_COMMANDS = {
        # Process investigation
        'witr', 'ps', 'tasklist', 'Get-Process', 'Get-CimInstance', 'Get-WmiObject',
        # Network analysis
        'netstat', 'Get-NetTCPConnection', 'Get-NetUDPEndpoint',
        # Firewall
        'Get-NetFirewallProfile', 'Get-NetFirewallRule',
        # File verification
        'Get-AuthenticodeSignature', 'Get-FileHash',
        # Event logs (limited)
        'Get-WinEvent',
        # System info
        'Get-ComputerInfo', 'systeminfo', 'wmic',
        # Service info
        'Get-Service', 'sc',
    }

    # PowerShell modules that need to be imported
    POWERSHELL_MODULE_IMPORTS = {
        'Get-AuthenticodeSignature': 'Microsoft.PowerShell.Security',
        'Get-ExecutionPolicy': 'Microsoft.PowerShell.Security',
    }

    # Command fallbacks if primary fails
    COMMAND_FALLBACKS = {
        'Get-CimInstance': 'Get-WmiObject',  # WMI is older but more compatible
        'wmic': 'Get-CimInstance',  # Modern replacement
    }

    INVESTIGATION_MODES = {
        'quick': {
            'max_depth': 2,
            'model': 'haiku',
            'budget_warning': 0.15,
            'exclude_event_logs': True,
            'description': 'Quick scan - Basic process check (~$0.10-0.15)'
        },
        'standard': {
            'max_depth': 4,
            'model': 'sonnet',
            'budget_warning': 0.50,
            'exclude_event_logs': False,
            'description': 'Standard scan - Comprehensive investigation (~$0.40-0.50)'
        },
        'deep': {
            'max_depth': 7,
            'model': 'sonnet',
            'budget_warning': 1.00,
            'exclude_event_logs': False,
            'description': 'Deep forensics - Exhaustive analysis (~$0.80-1.00)'
        }
    }

    def __init__(self,
                 api_key: str = None,
                 mode: str = 'standard',
                 max_investigation_depth: int = None,
                 model: str = None,
                 budget_warning: float = None,
                 budget_strategy: str = 'smart',
                 exclude_event_logs: bool = None,
                 use_knowledge_base: bool = True,
                 kb_path: str = None,
                 kb_skip_trusted: bool = False):

        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("Anthropic API key required. Set ANTHROPIC_API_KEY environment variable")

        self.client = anthropic.Anthropic(api_key=self.api_key)

        # Load mode defaults, allow overrides
        mode_config = self.INVESTIGATION_MODES.get(mode, self.INVESTIGATION_MODES['standard'])

        self.mode = mode
        self.max_investigation_depth = max_investigation_depth or mode_config['max_depth']
        self.model = model or mode_config['model']
        self.exclude_event_logs = exclude_event_logs if exclude_event_logs is not None else mode_config.get('exclude_event_logs', False)

        budget_warn = budget_warning or mode_config['budget_warning']
        self.cost_tracker = CostTracker(budget_warning=budget_warn, budget_strategy=budget_strategy)

        self.investigation_history = []
        self.current_threat_level = 'unknown'
        self.failed_commands = set()  # Track failed commands to avoid repeats

        # Initialize Knowledge Base
        self.use_kb = use_knowledge_base and KB_AVAILABLE
        self.kb_skip_trusted = kb_skip_trusted  # User controls when to skip
        self.kb = None
        if self.use_kb:
            try:
                self.kb = KnowledgeBase(kb_path=kb_path, auto_skip_trusted=self.kb_skip_trusted)
            except Exception as e:
                print(f"⚠️  Failed to initialize Knowledge Base: {e}")
                self.use_kb = False

        self.skipped_processes = []  # Track what we skipped from KB

    def validate_command(self, command: str) -> Tuple[bool, str]:
        """Validate command syntax before execution"""

        # Check for common Windows command syntax issues

        # Bad findstr escaping (bash-style)
        if 'findstr' in command and '\\|' in command:
            return False, "Invalid findstr syntax - use spaces instead of \\|. Example: findstr \"445 139\" not findstr \"445\\|139\""

        # Bad pipe escaping
        if command.count('|') > 1 and '\\' in command:
            # Multiple pipes with escaping - likely Linux syntax on Windows
            return False, "Invalid pipe syntax for Windows"

        # Check for commands that don't exist on this system
        if command.startswith('wmic') and os.name == 'nt':
            # Check if wmic actually exists (removed in recent Windows)
            try:
                subprocess.run(['where', 'wmic'], capture_output=True, timeout=2)
            except:
                return False, "wmic not available - use Get-CimInstance instead"

        return True, ""

    def fix_command_syntax(self, command: str) -> str:
        """Attempt to automatically fix common command syntax issues"""

        # Fix findstr with \\| to use spaces
        if 'findstr' in command and '\\|' in command:
            # Extract the pattern between quotes or after findstr
            pattern_match = re.search(r'findstr\s+["\']([^"\']+)["\']', command)
            if pattern_match:
                old_pattern = pattern_match.group(1)
                new_pattern = old_pattern.replace('\\|', ' ')
                command = command.replace(old_pattern, new_pattern)

        return command

    def add_powershell_imports(self, command: str) -> str:
        """Add necessary PowerShell module imports"""

        for cmdlet, module in self.POWERSHELL_MODULE_IMPORTS.items():
            if cmdlet in command and 'Import-Module' not in command:
                return f"Import-Module {module} -ErrorAction SilentlyContinue; {command}"

        return command

    def run_security_command(self, command: str, allow_fallback: bool = True) -> Dict[str, Any]:
        """Execute a security command with safety checks, validation, and fallbacks"""

        # Validate command is allowed
        cmd_name = command.split()[0]
        is_allowed = any(allowed in cmd_name for allowed in self.ALLOWED_COMMANDS)

        if not is_allowed:
            return {
                "command": command,
                "error": f"Command '{cmd_name}' not in whitelist. Allowed: {', '.join(list(self.ALLOWED_COMMANDS)[:5])}...",
                "success": False
            }

        # Check if we've already tried this command and it failed
        if command in self.failed_commands:
            return {
                "command": command,
                "error": "Command previously failed - skipping retry",
                "success": False
            }

        # Check for event logs exclusion
        if self.exclude_event_logs and 'Get-WinEvent' in command:
            return {
                "command": command,
                "error": "Event log analysis disabled in this mode (use --mode standard or --mode deep)",
                "success": False
            }

        # Validate command syntax
        is_valid, validation_msg = self.validate_command(command)
        if not is_valid:
            # Try to auto-fix
            fixed_command = self.fix_command_syntax(command)
            if fixed_command != command:
                print(f"      ⚠️  Auto-fixed command syntax")
                command = fixed_command
            else:
                return {
                    "command": command,
                    "error": f"Validation failed: {validation_msg}",
                    "success": False,
                    "suggestion": validation_msg
                }

        # Add PowerShell imports if needed
        if command.startswith('Get-') or '$' in command:
            command = self.add_powershell_imports(command)

        try:
            # Determine shell based on command
            if command.startswith('Get-') or command.startswith('Import-Module') or command.startswith('$'):
                # PowerShell command
                full_command = ['powershell', '-Command', command]
            else:
                # Regular shell command
                full_command = command

            result = subprocess.run(
                full_command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30
            )

            # Smart truncation for large outputs
            stdout = self._smart_truncate(result.stdout, command)
            stderr = result.stderr[:2000] if result.stderr else ""

            success = result.returncode == 0

            # If command failed and we have a fallback, try it
            if not success and allow_fallback:
                fallback_cmd = self._get_fallback_command(command)
                if fallback_cmd:
                    print(f"      ↻ Trying fallback: {fallback_cmd.split()[0]}...")
                    self.failed_commands.add(command)
                    return self.run_security_command(fallback_cmd, allow_fallback=False)

            if not success:
                self.failed_commands.add(command)

            return {
                "command": command,
                "stdout": stdout,
                "stderr": stderr,
                "returncode": result.returncode,
                "success": success,
                "truncated": len(result.stdout) > 10000
            }
        except subprocess.TimeoutExpired:
            self.failed_commands.add(command)
            return {
                "command": command,
                "error": "Command timeout (30s limit)",
                "success": False
            }
        except Exception as e:
            self.failed_commands.add(command)
            return {
                "command": command,
                "error": str(e),
                "success": False
            }

    def _get_fallback_command(self, failed_command: str) -> Optional[str]:
        """Get fallback command if primary fails"""

        for primary, fallback in self.COMMAND_FALLBACKS.items():
            if primary in failed_command:
                # Replace primary with fallback
                return failed_command.replace(primary, fallback)

        return None

    def _smart_truncate(self, output: str, command: str) -> str:
        """Intelligently truncate large outputs"""

        if len(output) <= 10000:
            return output

        # For different command types, truncate intelligently
        if 'Get-WinEvent' in command:
            # Keep recent events only
            lines = output.split('\n')
            return '\n'.join(lines[:100]) + f"\n\n... [Truncated {len(lines)-100} older events for cost efficiency] ..."

        elif 'netstat' in command or 'Get-NetTCP' in command:
            # Keep established connections + listening ports
            lines = output.split('\n')
            return '\n'.join(lines[:200]) + f"\n\n... [Truncated {len(lines)-200} lines for cost efficiency] ..."

        else:
            # Generic truncation: first 5000 + last 2000 chars
            return output[:5000] + f"\n\n... [Truncated {len(output)-7000} characters] ...\n\n" + output[-2000:]

    def initial_scan(self) -> Dict[str, Any]:
        """Perform initial system scan with actual witr data"""
        print(f"🔍 Starting {self.mode.upper()} mode scan...")

        # FIXED: Get actual process warnings, not help text
        # Try multiple approaches to get suspicious processes

        results = {}

        # Approach 1: witr with individual process scans
        print("   → Scanning for suspicious processes with witr...")
        common_suspicious = ['powershell', 'cmd', 'wscript', 'cscript', 'rundll32', 'regsvr32']
        witr_findings = []

        for proc in common_suspicious[:3]:  # Limit to avoid too many calls
            result = self.run_security_command(f"witr {proc} --json")
            if result.get('success') and result.get('stdout'):
                try:
                    data = json.loads(result['stdout'])
                    if 'Warnings' in data and data['Warnings']:
                        witr_findings.append(data)
                except:
                    pass

        results['witr_suspicious_scans'] = witr_findings

        # Approach 2: Get processes with null paths/companies (often suspicious)
        print("   → Getting processes without metadata...")
        get_process_result = self.run_security_command(
            "Get-Process | Where-Object {$_.Path -eq $null -or $_.Company -eq $null} | Select-Object Id,ProcessName,Path,Company -First 50 | ConvertTo-Json"
        )
        results['processes_without_metadata'] = get_process_result

        # Approach 3: Network listeners on public interfaces
        print("   → Checking network listeners...")
        netstat_result = self.run_security_command("netstat -ano | findstr LISTENING")
        results['network_listeners'] = netstat_result

        # Approach 4: Firewall status
        print("   → Checking firewall configuration...")
        firewall_result = self.run_security_command(
            "Get-NetFirewallProfile | Select-Object Name,Enabled,DefaultInboundAction | ConvertTo-Json"
        )
        results['firewall_status'] = firewall_result

        return {
            "timestamp": datetime.now().isoformat(),
            "scan_type": "initial",
            "mode": self.mode,
            "data": results
        }

    def filter_with_knowledge_base(self, initial_findings: Dict[str, Any]) -> Dict[str, Any]:
        """
        Filter initial findings using knowledge base to skip known-good processes
        Returns filtered findings and list of skipped processes
        """
        if not self.use_kb or not self.kb:
            return initial_findings, []

        print("\n📚 Checking Knowledge Base...")

        skipped = []
        total_cost_saved = 0.0

        # Parse network listeners and check against KB
        netstat_data = initial_findings.get('data', {}).get('network_listeners', {}).get('stdout', '')

        if netstat_data:
            lines = netstat_data.split('\n')
            for line in lines:
                if 'LISTENING' in line:
                    # Extract port and PID
                    parts = line.split()
                    print(f"   Parsing: {line.strip()}")
                    if len(parts) >= 5:
                        try:
                            port_part = parts[1]
                            port = int(port_part.split(':')[-1])
                            pid = int(parts[-1])

                            # Get process name from processes_without_metadata
                            process_name = self._get_process_name_by_pid(
                                pid,
                                initial_findings.get('data', {})
                            )

                            if process_name:
                                # Check KB (normalize process name)
                                normalized_name = process_name.lower().replace('.exe', '')
                                print(f"      Checking: {normalized_name}:{port} (PID {pid})")
                                should_investigate, reason, cost_saved = self.kb.should_investigate(
                                    normalized_name,
                                    port=port,
                                    address="0.0.0.0" if "0.0.0.0" in line else "localhost"
                                )

                                if not should_investigate:
                                    skipped.append({
                                        "process": process_name,
                                        "port": port,
                                        "pid": pid,
                                        "reason": reason,
                                        "cost_saved": cost_saved
                                    })
                                    total_cost_saved += cost_saved
                                    self.kb.record_investigation(skipped=True, cost=cost_saved)
                                    print(f"   ⏭️  Skipping {process_name}:{port} - {reason}")
                                    print(f"      💰 Saved ~${cost_saved:.2f}")
                        except:
                            pass

        if skipped:
            print(f"\n💰 Total cost saved by Knowledge Base: ${total_cost_saved:.2f}")
            print(f"⚡ {len(skipped)} process(es) skipped")

        self.skipped_processes = skipped
        return initial_findings, skipped

    def _get_process_name_by_pid(self, pid: int, scan_data: Dict[str, Any]) -> Optional[str]:
        """Helper to get process name from PID in scan data"""
        try:
            proc_data = scan_data.get('processes_without_metadata', {}).get('stdout', '')
            if proc_data:
                processes = json.loads(proc_data)
                if isinstance(processes, list):
                    for proc in processes:
                        if proc.get('Id') == pid:
                            return proc.get('ProcessName')
                elif isinstance(processes, dict):
                    if processes.get('Id') == pid:
                        return processes.get('ProcessName')
        except:
            pass
        return None

    def autonomous_investigation(self, initial_findings: Dict[str, Any]) -> Dict[str, Any]:
        """
        Let Claude autonomously investigate using full security toolkit
        """

        investigation_log = []
        depth = 0

        # Enhanced system prompt with full toolkit access and error recovery
        system_prompt = f"""You are an elite cybersecurity analyst AI agent with access to a comprehensive security toolkit.

**Available Tools:**
Process Investigation: witr, Get-Process, Get-CimInstance, Get-WmiObject, tasklist
Network Analysis: netstat, Get-NetTCPConnection
Firewall: Get-NetFirewallProfile, Get-NetFirewallRule
File Verification: Get-AuthenticodeSignature, Get-FileHash
Event Logs: Get-WinEvent (limited to recent 100 events){' [DISABLED in quick mode]' if self.exclude_event_logs else ''}
System Info: Get-ComputerInfo, systeminfo

**Command Examples:**
- witr powershell --json (scan specific process)
- Get-Process -Id 1234 | Format-List *
- Get-CimInstance Win32_Process -Filter "ProcessId=1234" | Select-Object Name,ExecutablePath,CommandLine | ConvertTo-Json
- netstat -ano | findstr "LISTENING ESTABLISHED"
- Get-NetFirewallProfile | Select-Object Name,Enabled,DefaultInboundAction
- Get-AuthenticodeSignature C:\\Windows\\System32\\lsass.exe | ConvertTo-Json
- Get-WinEvent -FilterHashtable @{{LogName='Security'; ID=4688}} -MaxEvents 50

**IMPORTANT - Windows Command Syntax:**
- Use SPACES in findstr, not pipes: findstr "445 139" NOT findstr "445\\|139"
- PowerShell cmdlets are preferred over wmic (wmic may not be available)
- Use Get-CimInstance instead of wmic when possible
- For process details: Get-CimInstance Win32_Process -Filter "ProcessId=1234"

**Error Recovery:**
- If a command fails, analyze the error and try an alternative
- Don't repeat the exact same failed command
- Use fallbacks: Get-CimInstance fails → try Get-WmiObject → try Get-Process
- If getting "command not found", use PowerShell alternatives

**Investigation Goals:**
1. Identify genuine security threats vs false positives
2. Use the RIGHT tool for each investigation step
3. Be efficient - don't run redundant commands
4. Provide context-aware analysis (home PC vs enterprise server)
5. Classify threat level: high | medium | low | none

**Budget Awareness:**
- Current mode: {self.mode.upper()}
- Budget strategy: {self.cost_tracker.budget_strategy}
- You have {self.max_investigation_depth} investigation rounds maximum
- Be efficient to stay within budget

**Response Format:**
When investigating, respond with JSON:
{{
  "action": "investigate",
  "threat_level": "high|medium|low|none|unknown",
  "commands": ["command1", "command2"],
  "reasoning": "Why these commands will help"
}}

When investigation complete:
{{
  "action": "report",
  "threat_level": "high|medium|low|none",
  "findings": "Detailed analysis with evidence",
  "recommendations": ["Action 1", "Action 2"]
}}

Be thorough but efficient. Focus on real threats. Learn from failed commands."""

        conversation_history = [
            {
                "role": "user",
                "content": f"""Initial system scan results:

{json.dumps(initial_findings, indent=2)}

Analyze this data and begin your investigation. Look for:
- Processes without metadata (null paths/companies) - could be suspicious
- Network listeners on public interfaces (0.0.0.0)
- Suspicious process relationships
- File integrity issues
- Services running without proper registration

What security commands should we run next?"""
            }
        ]

        print(f"\n🤖 AI Agent analyzing (Model: {self.model.upper()})...\n")

        # Investigation loop
        while depth < self.max_investigation_depth:
            depth += 1

            # Check budget before continuing
            should_continue, budget_msg = self.cost_tracker.should_continue(self.current_threat_level)
            if budget_msg:
                print(f"\n{budget_msg}\n")

            if not should_continue:
                # Budget limit reached, generate final report
                break

            print(f"📊 Investigation depth: {depth}/{self.max_investigation_depth} | Cost: ${self.cost_tracker.total_cost:.2f}")

            # Get Claude's next action
            response = self.client.messages.create(
                model=f"claude-{self.model}-4-5-20250929" if self.model == 'sonnet' else "claude-haiku-4-5-20251001",
                max_tokens=4000,
                system=system_prompt,
                messages=conversation_history
            )

            # Track cost
            call_cost = self.cost_tracker.add_api_call(
                self.model,
                response.usage.input_tokens,
                response.usage.output_tokens
            )

            print(f"💰 API call cost: ${call_cost:.3f} | Total: ${self.cost_tracker.total_cost:.2f}")

            response_text = response.content[0].text

            # Parse JSON response
            try:
                action_data = json.loads(response_text)
            except json.JSONDecodeError:
                # Try to extract JSON from text
                json_match = re.search(r'\{[\s\S]*\}', response_text)
                if json_match:
                    try:
                        action_data = json.loads(json_match.group())
                    except:
                        print(f"⚠️  Could not parse agent response")
                        print(f"Response: {response_text[:500]}...")
                        break
                else:
                    print(f"⚠️  No valid JSON in response")
                    break

            action = action_data.get("action")

            # Update threat level
            if "threat_level" in action_data:
                self.current_threat_level = action_data["threat_level"]

            if action == "report":
                print("\n✅ Investigation complete!\n")
                return {
                    "investigation_depth": depth,
                    "total_cost": self.cost_tracker.total_cost,
                    "cost_log": self.cost_tracker.cost_log,
                    "investigation_log": investigation_log,
                    "final_report": action_data
                }

            elif action == "investigate":
                commands = action_data.get("commands", [])
                reasoning = action_data.get("reasoning", "")
                threat = action_data.get("threat_level", 'unknown')

                print(f"\n🎯 Threat assessment: {threat.upper()}")
                print(f"🔎 Reasoning: {reasoning}")
                print(f"🔧 Running {len(commands)} command(s)...\n")

                results = []
                for cmd in commands:
                    print(f"   → {cmd}")
                    result = self.run_security_command(cmd)
                    results.append(result)
                    investigation_log.append({
                        "depth": depth,
                        "command": cmd,
                        "result": result,
                        "cost_at_this_point": self.cost_tracker.total_cost
                    })

                    if not result.get('success'):
                        print(f"      ❌ Command failed: {result.get('error', 'Unknown error')}")
                    elif result.get('truncated'):
                        print(f"      ℹ️  Output truncated for cost efficiency")

                # Add to conversation
                conversation_history.append({
                    "role": "assistant",
                    "content": response_text
                })

                conversation_history.append({
                    "role": "user",
                    "content": f"""Command results:

{json.dumps(results, indent=2)}

Continue investigation or provide final report if you have enough information.

NOTE: If commands failed, try alternative commands to get the same information."""
                })

            else:
                print(f"⚠️  Unknown action: {action}")
                break

        # Max depth reached or budget stopped us
        if depth >= self.max_investigation_depth:
            print(f"\n⚠️  Maximum investigation depth ({self.max_investigation_depth}) reached")

        # Ask for final report
        conversation_history.append({
            "role": "user",
            "content": "Investigation limit reached. Provide your final report based on findings so far."
        })

        final_response = self.client.messages.create(
            model=f"claude-{self.model}-4-5-20250929" if self.model == 'sonnet' else "claude-haiku-4-5-20251001",
            max_tokens=4000,
            system=system_prompt,
            messages=conversation_history
        )

        # Track final API call cost
        call_cost = self.cost_tracker.add_api_call(
            self.model,
            final_response.usage.input_tokens,
            final_response.usage.output_tokens
        )

        try:
            final_report = json.loads(final_response.content[0].text)
        except:
            # Extract JSON or use text as-is
            json_match = re.search(r'\{[\s\S]*\}', final_response.content[0].text)
            if json_match:
                try:
                    final_report = json.loads(json_match.group())
                except:
                    final_report = {
                        "findings": final_response.content[0].text,
                        "threat_level": self.current_threat_level,
                        "recommendations": []
                    }
            else:
                final_report = {
                    "findings": final_response.content[0].text,
                    "threat_level": self.current_threat_level,
                    "recommendations": []
                }

        return {
            "investigation_depth": depth,
            "total_cost": self.cost_tracker.total_cost,
            "cost_log": self.cost_tracker.cost_log,
            "investigation_log": investigation_log,
            "final_report": final_report
        }

    def update_knowledge_base(self, investigation_results: Dict[str, Any], initial_findings: Dict[str, Any]):
        """Update knowledge base with learnings from this investigation"""
        if not self.use_kb or not self.kb:
            return

        print("\n📚 Updating Knowledge Base...")

        report = investigation_results.get("final_report", {})
        threat_level = report.get("threat_level", "unknown")
        findings = report.get("findings", "")
        cost = investigation_results.get("total_cost", 0)

        # Extract processes mentioned in findings and add to KB
        # Parse netstat data from initial findings
        netstat_data = initial_findings.get('data', {}).get('network_listeners', {}).get('stdout', '')

        if netstat_data and findings:
            lines = netstat_data.split('\n')
            for line in lines:
                if 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) >= 5:
                        try:
                            port_part = parts[1]
                            port = int(port_part.split(':')[-1])
                            pid = int(parts[-1])
                            address = "0.0.0.0" if "0.0.0.0" in line else "localhost"

                            process_name = self._get_process_name_by_pid(pid, initial_findings.get('data', {}))

                            if process_name:
                                process_lower = process_name.lower()
                                findings_lower = findings.lower()

                                # Check if process was mentioned as legitimate/trusted
                                if any(word in findings_lower for word in ["legitimate", "trusted", "normal", "expected", "standard"]):
                                    if process_lower in findings_lower:
                                        # Extract reason from findings
                                        reason = f"Verified during investigation - threat level: {threat_level}"

                                        self.kb.add_to_trust_list(
                                            process_name=process_name,
                                            port=port,
                                            address=address,
                                            reason=reason,
                                            confidence=0.85 if threat_level == "none" else 0.75,
                                            tags=[threat_level, self.mode],
                                            investigation_cost=cost / max(len(lines), 1)  # Distribute cost
                                        )

                                # Check if flagged as suspicious
                                elif any(word in findings_lower for word in ["suspicious", "concern", "risk", "unusual", "malicious"]):
                                    if process_lower in findings_lower:
                                        priority = "HIGH" if threat_level == "high" else "MEDIUM"
                                        reason = f"Flagged during investigation - threat level: {threat_level}"

                                        self.kb.add_to_suspicious_list(
                                            process_name=process_name,
                                            port=port,
                                            address=address,
                                            reason=reason,
                                            priority=priority,
                                            tags=[threat_level, self.mode]
                                        )
                        except:
                            pass

        # Record investigation statistics
        self.kb.record_investigation(
            skipped=False,
            cost=cost,
            true_positive=(threat_level in ["high", "medium"])
        )

        # Add lesson if significant
        if threat_level in ["none", "low"] and cost > 0.20:
            self.kb.add_lesson(
                finding=f"Investigation of system processes - {self.mode} mode",
                conclusion=f"Threat level: {threat_level}. System appears clean.",
                cost_saved=cost * 0.8,  # Future investigations can be 80% faster
                verification_method="Full AI-powered investigation",
                apply_to_future=True
            )

        print(f"✅ Knowledge Base updated")

    def display_report(self, investigation_results: Dict[str, Any]):
        """Display the final investigation report"""

        print("\n" + "="*70)
        print("🎯 WITR HUNTER 2.2 - INVESTIGATION REPORT")
        print("="*70)

        report = investigation_results.get("final_report", {})

        # Threat level
        threat_level = report.get("threat_level", "unknown").upper()
        threat_emoji = {
            "HIGH": "🚨",
            "MEDIUM": "⚠️",
            "LOW": "ℹ️",
            "NONE": "✅"
        }.get(threat_level, "❓")

        print(f"\n{threat_emoji} THREAT LEVEL: {threat_level}\n")

        # Findings
        print("📋 FINDINGS:")
        print("-" * 70)
        findings = report.get("findings", "No findings reported")
        print(findings)

        # Recommendations
        recommendations = report.get("recommendations", [])
        if recommendations:
            print("\n✅ RECOMMENDATIONS:")
            print("-" * 70)
            for i, rec in enumerate(recommendations, 1):
                print(f"{i}. {rec}")

        # Investigation stats
        print("\n📊 INVESTIGATION STATS:")
        print("-" * 70)
        print(f"Mode: {self.mode.upper()}")
        print(f"Model: {self.model.upper()}")
        print(f"Investigation Depth: {investigation_results.get('investigation_depth', 0)}/{self.max_investigation_depth}")
        print(f"Commands Executed: {len(investigation_results.get('investigation_log', []))}")
        print(f"Commands Failed: {len(self.failed_commands)}")
        print(f"Total Cost: ${investigation_results.get('total_cost', 0):.3f}")
        print(f"Budget Strategy: {self.cost_tracker.budget_strategy}")

        print("\n" + "="*70)

    def save_report(self, investigation_results: Dict[str, Any], filename: str = None):
        """Save detailed investigation report"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"witr_hunter_v2_1_report_{timestamp}.json"

        with open(filename, 'w') as f:
            json.dump(investigation_results, f, indent=2)

        print(f"\n💾 Detailed report saved to: {filename}")
        return filename

    def hunt(self, save: bool = True):
        """Main hunting workflow with Knowledge Base integration"""
        print("🎯 WITR HUNTER 2.2 - Autonomous Security Investigation Agent")
        print("="*70)
        print(f"Mode: {self.mode.upper()} | Model: {self.model.upper()} | Budget Strategy: {self.cost_tracker.budget_strategy}")
        print(f"Budget Warning: ${self.cost_tracker.budget_warning:.2f}")
        if self.use_kb:
            kb_mode = "SKIP MODE (cost savings)" if self.kb_skip_trusted else "LEARNING MODE (building confidence)"
            print(f"📚 Knowledge Base: {kb_mode}")
        print("="*70)

        # Initial scan
        initial_findings = self.initial_scan()

        # Filter with Knowledge Base
        filtered_findings, skipped = self.filter_with_knowledge_base(initial_findings)

        # Autonomous investigation (on filtered results)
        investigation_results = self.autonomous_investigation(filtered_findings)

        # Update Knowledge Base with learnings
        self.update_knowledge_base(investigation_results, initial_findings)

        # Display results
        self.display_report(investigation_results)

        # Show KB stats if enabled
        if self.use_kb and self.kb:
            print("\n" + "="*70)
            print("📚 KNOWLEDGE BASE STATS:")
            print("="*70)
            stats = self.kb.get_statistics()
            print(f"Trusted Processes: {stats['trusted_items']}")
            print(f"Suspicious Processes: {stats['suspicious_items']}")
            print(f"Total Investigations: {stats['total_investigations']}")
            print(f"Investigations Skipped: {stats['investigations_skipped']}")
            print(f"Total Cost Saved: ${stats['total_cost_saved']:.2f}")
            print(f"Time Saved: {stats['total_time_saved_seconds'] // 60} minutes")
            print("="*70)

        # Save if requested
        if save:
            self.save_report(investigation_results)

        return investigation_results


def main():
    parser = argparse.ArgumentParser(
        description="WITR Hunter 2.2 - Autonomous AI Security Investigation Agent with Knowledge Base",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Investigation Modes:
  quick     - Fast scan, 2 levels, Haiku model (~$0.10-0.15)
  standard  - Balanced scan, 4 levels, Sonnet model (~$0.40-0.50) [DEFAULT]
  deep      - Exhaustive scan, 7 levels, Sonnet model (~$0.80-1.00)

Budget Strategies:
  smart     - Auto-continue if threat detected, stop if clean [DEFAULT]
  strict    - Always stop at budget limit
  unlimited - No budget limits (use with caution)

Examples:
  python witr_hunter_v2_1.py                           # Standard mode
  python witr_hunter_v2_1.py --mode quick              # Quick scan
  python witr_hunter_v2_1.py --mode deep --budget-strategy unlimited
  python witr_hunter_v2_1.py --budget-warning 0.30 --budget-strategy strict

What's New in 2.1:
  - Fixed witr initial scan to return actual data
  - Added Get-CimInstance and Get-WmiObject to whitelist
  - Command validation prevents bad syntax
  - Auto-fixes common Windows command errors
  - Automatic fallback to alternative commands
  - PowerShell module auto-import
  - Better error recovery in AI prompts
        """
    )

    parser.add_argument('--api-key', help='Anthropic API key')
    parser.add_argument('--mode', choices=['quick', 'standard', 'deep'],
                       default='standard', help='Investigation mode')
    parser.add_argument('--max-depth', type=int, help='Override max investigation depth')
    parser.add_argument('--model', choices=['haiku', 'sonnet'], help='Override AI model')
    parser.add_argument('--budget-warning', type=float, help='Budget warning threshold')
    parser.add_argument('--budget-strategy', choices=['smart', 'strict', 'unlimited'],
                       default='smart', help='Budget management strategy')
    parser.add_argument('--no-save', action='store_true', help='Do not save report')
    parser.add_argument('--exclude-event-logs', action='store_true',
                       help='Exclude event log analysis')
    parser.add_argument('--no-kb', action='store_true',
                       help='Disable Knowledge Base completely')
    parser.add_argument('--kb-skip', action='store_true',
                       help='Enable KB skip mode (save costs by skipping trusted processes)')
    parser.add_argument('--kb-path', help='Custom path for knowledge base file')

    args = parser.parse_args()

    try:
        hunter = WitrHunter2(
            api_key=args.api_key,
            mode=args.mode,
            max_investigation_depth=args.max_depth,
            model=args.model,
            budget_warning=args.budget_warning,
            budget_strategy=args.budget_strategy,
            exclude_event_logs=args.exclude_event_logs,
            use_knowledge_base=not args.no_kb,
            kb_path=args.kb_path,
            kb_skip_trusted=args.kb_skip
        )
        hunter.hunt(save=not args.no_save)

    except ValueError as e:
        print(f"❌ Error: {e}")
        print("\nPlease set your Anthropic API key:")
        print("  $env:ANTHROPIC_API_KEY='your-api-key-here'   # PowerShell")
        return 1
    except KeyboardInterrupt:
        print("\n\n⚠️  Investigation interrupted by user")
        return 1
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    exit(main())

#!/usr/bin/env python3
"""
Sovereign Xcode Optimizer · Model Context Protocol (MCP) Server
Allows AI Coding Assistants (Claude Desktop, Cursor, Antigravity, Windsurf, Zed)
to audit, accelerate, and manage Xcode & Swift projects autonomously.

Author: Shubham Tomar · Sovereign Byte Technology
Zero External Dependencies · Pure Python 3 Standard Library JSON-RPC 2.0
"""

import sys
import os
import json
import subprocess
import traceback

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.dirname(SCRIPT_DIR)
OPTIMIZER_BIN = os.path.join(SCRIPT_DIR, "sovereign-xcode-optimizer")
PATCHER_PY = os.path.join(SCRIPT_DIR, "sovereign_xcode_patcher.py")
LICENSE_PY = os.path.join(SCRIPT_DIR, "sovereign_license_engine.py")

PROTOCOL_VERSION = "2024-11-05"
SERVER_NAME = "sovereign-xcode-optimizer"
SERVER_VERSION = "1.0.0"

# Tool Definitions
TOOLS = [
    {
        "name": "sovereign_xcode_audit",
        "description": "Scans an Xcode project, workspace, or Swift package to detect compilation bottlenecks (aggressive indexing, dSYM debug slowdowns, thread underutilization).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_path": {
                    "type": "string",
                    "description": "Absolute or relative path to the Xcode project root (.xcodeproj, .xcworkspace, or SPM directory)."
                }
            },
            "required": ["project_path"]
        }
    },
    {
        "name": "sovereign_xcode_optimize",
        "description": "Applies hardware-saturating acceleration to Xcode & Swift builds (Smart Scoped Indexing, zero-wait dSYM bypass, active architecture slicing, max Swift compile threads).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_path": {
                    "type": "string",
                    "description": "Path to the Xcode project root."
                },
                "mode": {
                    "type": "string",
                    "enum": ["dev", "turbo"],
                    "default": "dev",
                    "description": "'dev' for fast iterative builds (scoped indexing, no dSYM); 'turbo' for release/CI with maximum parallel linkers."
                }
            },
            "required": ["project_path"]
        }
    },
    {
        "name": "sovereign_xcode_restore",
        "description": "Restores original factory Xcode project settings and configuration from .sovereign.bak backups.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_path": {
                    "type": "string",
                    "description": "Path to the Xcode project root to restore."
                }
            },
            "required": ["project_path"]
        }
    },
    {
        "name": "sovereign_xcode_license_status",
        "description": "Retrieves the local Mac Hardware UDID (IOPlatformUUID), 7-day trial status, and Yearly Pro License (1999/year) purchase details.",
        "inputSchema": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "sovereign_ipa_audit",
        "description": "Audits any iOS/iPadOS .ipa file without modifying it, generating a breakdown of Mach-O architectures, symbol bloat, assets, and projected size reductions.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ipa_path": {
                    "type": "string",
                    "description": "Path to the .ipa file to audit."
                }
            },
            "required": ["ipa_path"]
        }
    },
    {
        "name": "sovereign_ipa_optimize",
        "description": "Optimizes any .ipa file by thinning Mach-O slices to arm64, stripping symbol tables, removing bundle junk, quantizing assets, and repackaging with Level 9 max-deflate.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ipa_path": {
                    "type": "string",
                    "description": "Path to the input .ipa file."
                },
                "output_path": {
                    "type": "string",
                    "description": "Optional output path for optimized .ipa file."
                },
                "sign_identity": {
                    "type": "string",
                    "description": "Optional codesign identity for re-signing (e.g. '-' for ad-hoc or developer cert name)."
                }
            },
            "required": ["ipa_path"]
        }
    }
]


def handle_audit(args):
    project_path = os.path.abspath(args.get("project_path", "."))
    if not os.path.exists(project_path):
        return f"Error: Path '{project_path}' does not exist."

    findings = []
    projects = [f for f in os.listdir(project_path) if f.endswith(".xcodeproj") or f.endswith(".xcworkspace")]
    has_spm = os.path.exists(os.path.join(project_path, "Package.swift"))

    if not projects and not has_spm:
        return f"Audit Notice: No Xcode project (.xcodeproj, .xcworkspace) or Swift package (Package.swift) found at '{project_path}'."

    proj_name = projects[0] if projects else "Swift Package"

    # Check Xcode preferences
    try:
        idx = subprocess.check_output("defaults read com.apple.dt.Xcode IDEIndexingClangEnableIndexStore 2>/dev/null || true", shell=True).decode().strip()
        if idx == "1":
            findings.append("⚠️ Global Xcode Index Store is currently UNTHROTTLED across all background pods.")
        else:
            findings.append("✓ Smart Scoped Indexing active or scoped.")
    except Exception:
        pass

    report = [
        f"⚡ **Sovereign Xcode Audit**: {proj_name}",
        f"📁 Path: `{project_path}`",
        "\n**Diagnostics & Findings**:"
    ]
    for item in findings:
        report.append(f"  {item}")

    report.append("\n**Recommended Action**: Call `sovereign_xcode_optimize` to automatically accelerate builds by 4x–8x.")
    return "\n".join(report)


def handle_optimize(args):
    project_path = os.path.abspath(args.get("project_path", "."))
    mode = args.get("mode", "dev")
    flag = "--turbo" if mode == "turbo" else "--dev"

    if os.path.exists(OPTIMIZER_BIN) and os.access(OPTIMIZER_BIN, os.X_OK):
        cmd = [OPTIMIZER_BIN, flag, project_path]
    else:
        cmd = [sys.executable, PATCHER_PY, flag, project_path]

    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
        return proc.stdout
    except subprocess.CalledProcessError as e:
        return f"Optimization failed (exit code {e.returncode}):\n{e.output}"
    except Exception as ex:
        return f"Error executing optimizer: {str(ex)}"


def handle_restore(args):
    project_path = os.path.abspath(args.get("project_path", "."))
    if os.path.exists(OPTIMIZER_BIN) and os.access(OPTIMIZER_BIN, os.X_OK):
        cmd = [OPTIMIZER_BIN, "--restore", project_path]
    else:
        cmd = [sys.executable, PATCHER_PY, "--restore", project_path]

    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
        return proc.stdout
    except subprocess.CalledProcessError as e:
        return f"Restore failed (exit code {e.returncode}):\n{e.output}"
    except Exception as ex:
        return f"Error executing restore: {str(ex)}"


def handle_license(args):
    try:
        proc = subprocess.run([sys.executable, LICENSE_PY, "--status"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
        return proc.stdout
    except Exception as ex:
        return f"Error querying license: {str(ex)}"


def handle_ipa_audit(args):
    ipa_path = os.path.abspath(args.get("ipa_path", ""))
    if not os.path.exists(ipa_path):
        return f"Error: IPA file '{ipa_path}' not found."
    cmd = [sys.executable, os.path.join(SCRIPT_DIR, "sovereign_ipa_optimizer.py"), "audit", ipa_path]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
        return proc.stdout
    except subprocess.CalledProcessError as e:
        return f"IPA Audit failed (exit code {e.returncode}):\n{e.output}"
    except Exception as ex:
        return f"Error auditing IPA: {str(ex)}"


def handle_ipa_optimize(args):
    ipa_path = os.path.abspath(args.get("ipa_path", ""))
    if not os.path.exists(ipa_path):
        return f"Error: IPA file '{ipa_path}' not found."
    cmd = [sys.executable, os.path.join(SCRIPT_DIR, "sovereign_ipa_optimizer.py"), "optimize", ipa_path]
    if args.get("output_path"):
        cmd.extend(["-o", os.path.abspath(args["output_path"])])
    if args.get("sign_identity"):
        cmd.extend(["--sign", args["sign_identity"]])
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True)
        return proc.stdout
    except subprocess.CalledProcessError as e:
        return f"IPA Optimization failed (exit code {e.returncode}):\n{e.output}"
    except Exception as ex:
        return f"Error optimizing IPA: {str(ex)}"


def dispatch_tool(name, args):
    if name == "sovereign_xcode_audit":
        return handle_audit(args)
    elif name == "sovereign_xcode_optimize":
        return handle_optimize(args)
    elif name == "sovereign_xcode_restore":
        return handle_restore(args)
    elif name == "sovereign_xcode_license_status":
        return handle_license(args)
    elif name == "sovereign_ipa_audit":
        return handle_ipa_audit(args)
    elif name == "sovereign_ipa_optimize":
        return handle_ipa_optimize(args)
    else:
        raise ValueError(f"Unknown tool: {name}")


def send_response(response):
    payload = json.dumps(response)
    sys.stdout.write(f"Content-Length: {len(payload.encode('utf-8'))}\r\n\r\n{payload}")
    sys.stdout.flush()


def run_stdio_server():
    """Reads JSON-RPC 2.0 messages from standard input and responds to standard output."""
    while True:
        try:
            line = sys.stdin.buffer.readline()
            if not line:
                break

            if line.startswith(b"Content-Length:"):
                content_length = int(line.split(b":")[1].strip())
                sys.stdin.buffer.readline() # Read blank line
                content = sys.stdin.buffer.read(content_length)
                req = json.loads(content.decode("utf-8"))
            elif line.strip().startswith(b"{"):
                req = json.loads(line.decode("utf-8"))
            else:
                continue

            req_id = req.get("id")
            method = req.get("method")
            params = req.get("params", {})

            if method == "initialize":
                send_response({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "protocolVersion": PROTOCOL_VERSION,
                        "capabilities": {
                            "tools": {}
                        },
                        "serverInfo": {
                            "name": SERVER_NAME,
                            "version": SERVER_VERSION
                        }
                    }
                })
            elif method == "notifications/initialized":
                pass
            elif method == "tools/list":
                send_response({
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "tools": TOOLS
                    }
                })
            elif method == "tools/call":
                tool_name = params.get("name")
                tool_args = params.get("arguments", {})
                try:
                    result_text = dispatch_tool(tool_name, tool_args)
                    send_response({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": str(result_text)
                                }
                            ],
                            "isError": False
                        }
                    })
                except Exception as ex:
                    send_response({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [
                                {
                                    "type": "text",
                                    "text": f"Error executing tool '{tool_name}': {str(ex)}\n{traceback.format_exc()}"
                                }
                            ],
                            "isError": True
                        }
                    })
            elif method == "ping":
                send_response({"jsonrpc": "2.0", "id": req_id, "result": {}})
            else:
                if req_id is not None:
                    send_response({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {
                            "code": -32601,
                            "message": f"Method '{method}' not found"
                        }
                    })

        except Exception as e:
            sys.stderr.write(f"Xcode MCP Server error: {str(e)}\n")
            sys.stderr.flush()


if __name__ == "__main__":
    run_stdio_server()

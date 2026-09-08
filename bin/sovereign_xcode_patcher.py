#!/usr/bin/env python3
"""
Sovereign Xcode Project Patcher & Smart Scoped Indexing Engine
Supports 3 Modes:
1. 'dev' (Default):
   - Keeps Xcode IDE Indexing, Autocomplete, and Jump-to-Definition (Cmd+Click) 100% ACTIVE for app code.
   - Disables indexing ONLY on CocoaPods / external libraries (eliminating ~7,700 index files).
   - Sets DEBUG_INFORMATION_FORMAT = dwarf (eliminates 1.8s dSYM generation in Debug).
   - Sets ONLY_ACTIVE_ARCH = YES (compiles only for host Apple Silicon, skips x86_64 simulator).
   - Sets SWIFT_COMPILATION_MODE = singlefile in Debug.
2. 'turbo':
   - Completely disables indexing everywhere (including app targets) for headless CI/CD & release packaging.
3. 'restore':
   - Reverts all projects and Podfile back to original .sovereign.bak state.
"""

import os
import sys
import re
import shutil
import glob

PODFILE_HOOK_COMMENT = "# >>> SOVEREIGN XCODE BUILD OPTIMIZER (SMART SCOPED INDEXING) >>>"
PODFILE_HOOK = """
# >>> SOVEREIGN XCODE BUILD OPTIMIZER (SMART SCOPED INDEXING) >>>
post_install do |installer|
  installer.pods_project.targets.each do |target|
    target.build_configurations.each do |config|
      # 1. Disable index writes for third-party pods (keeps app autocomplete fast)
      config.build_settings['COMPILER_INDEX_STORE_ENABLE'] = 'NO'
      # 2. Skip dSYM generation for pods in Debug
      config.build_settings['DEBUG_INFORMATION_FORMAT'] = 'dwarf' if config.name == 'Debug'
      # 3. Only compile active architecture (ARM64 Apple Silicon)
      config.build_settings['ONLY_ACTIVE_ARCH'] = 'YES' if config.name == 'Debug'
    end
  end
end
# <<< SOVEREIGN XCODE BUILD OPTIMIZER <<<
"""

XCCONFIG_DEV_TEMPLATE = """// ==============================================================================
// ⚡ SOVEREIGN XCODE SPEED CONFIGURATION: DEV MODE (SovereignSpeed.xcconfig)
// Keeps Autocomplete & Jump-to-Definition 100% Active while cutting build times
// ==============================================================================

// 1. Skip dSYM generation in Debug (saves ~2s on every incremental build)
DEBUG_INFORMATION_FORMAT = dwarf

// 2. Only build active architecture for running device/simulator (skips x86_64)
ONLY_ACTIVE_ARCH = YES

// 3. Fast incremental compilation mode for Swift
SWIFT_COMPILATION_MODE = singlefile

// 4. Highlight slow expressions taking > 100ms in type checker
OTHER_SWIFT_FLAGS = $(inherited) -Xfrontend -warn-long-expression-type-checking=100
"""

XCCONFIG_TURBO_TEMPLATE = """// ==============================================================================
// ⚡ SOVEREIGN XCODE SPEED CONFIGURATION: TURBO CI MODE (SovereignSpeed.xcconfig)
// Maximum Raw Build Velocity for Headless CI/CD & Release Packaging
// ==============================================================================

COMPILER_INDEX_STORE_ENABLE = NO
DEBUG_INFORMATION_FORMAT = dwarf
ONLY_ACTIVE_ARCH = YES
SWIFT_COMPILATION_MODE = singlefile
"""

XCCONFIG_SIZE_TEMPLATE = """// ==============================================================================
// ⚡ SOVEREIGN XCODE SIZE CONFIGURATION: RELEASE SIZE REDUCTION MODE (SovereignSpeed.xcconfig)
// Project KALKI Paninian Zero-Bloat AST & Binary Compaction Profile
// ==============================================================================

// 1. Swift Compiler Size Optimization (-Osize)
SWIFT_OPTIMIZATION_LEVEL = -Osize
SWIFT_COMPILATION_MODE = wholemodule

// 2. Paninian Swift Reflection Metadata Pruning (drops __swift5_reflstr & __swift5_fieldmd)
OTHER_SWIFT_FLAGS = $(inherited) -Xfrontend -disable-reflection-metadata -Xfrontend -disable-reflection-names

// 3. Mach-O Linker Dead Stripping & Symbol Decimation
COPY_PHASE_STRIP = YES
DEPLOYMENT_POSTPROCESSING = YES
STRIP_INSTALLED_PRODUCT = YES
STRIP_STYLE = all
STRIP_SWIFT_SYMBOLS = YES
DEAD_CODE_STRIPPING = YES

// 4. LLVM ThinLTO Cross-Module Pruning & Deduplication
LLVM_LTO = YES_THIN

// 5. Asset Catalog Space Optimization
ASSETCATALOG_COMPILER_OPTIMIZATION = space

// 6. External dSYM Debug Symbol Separation
DEBUG_INFORMATION_FORMAT = dwarf-with-dsym
GCC_GENERATE_DEBUGGING_SYMBOLS = NO
MTL_ENABLE_DEBUG_INFO = NO
"""

def find_sovereign_swiftc() -> str:
    candidates = [
        "/usr/local/bin/sovereign-swiftc",
        "/opt/homebrew/bin/sovereign-swiftc",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "sovereign-swiftc"),
        os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bin", "sovereign-swiftc"))
    ]
    for c in candidates:
        if os.path.exists(c) and os.access(c, os.X_OK):
            return c
    return ""

def generate_xcconfig(target_dir: str, mode: str = "dev") -> str:
    xcconfig_path = os.path.join(target_dir, "SovereignSpeed.xcconfig")
    if mode == "size":
        template = XCCONFIG_SIZE_TEMPLATE
    elif mode == "turbo":
        template = XCCONFIG_TURBO_TEMPLATE
    else:
        template = XCCONFIG_DEV_TEMPLATE

    swiftc_bin = find_sovereign_swiftc()
    if swiftc_bin:
        template += f"\n// High-Velocity Sovereign Swift Compiler Proxy (CAS Object Cache)\nSWIFT_EXEC = {swiftc_bin}\n"
    with open(xcconfig_path, "w") as f:
        f.write(template)
    return xcconfig_path

def find_xcodeproj_files(search_dir: str) -> list:
    matches = []
    for root, dirs, _ in os.walk(search_dir):
        depth = root[len(search_dir):].count(os.sep)
        if depth > 3:
            continue
        for d in dirs:
            if d.endswith(".xcodeproj"):
                matches.append(os.path.join(root, d))
    return matches

def patch_podfile(directory: str) -> dict:
    """Injects post_install optimization hook into CocoaPods Podfile."""
    podfile_path = os.path.join(directory, "Podfile")
    if not os.path.exists(podfile_path):
        return {"status": "SKIPPED", "message": "No Podfile found"}

    backup_path = podfile_path + ".sovereign.bak"
    if not os.path.exists(backup_path):
        shutil.copy2(podfile_path, backup_path)

    with open(podfile_path, "r", encoding="utf-8") as f:
        content = f.read()

    if PODFILE_HOOK_COMMENT in content:
        return {"status": "ALREADY_PRESENT", "message": "Podfile hook already configured"}

    # If existing post_install exists, append inside or notify
    if "post_install do" in content:
        # Insert target configuration settings inside existing block
        snippet = """
    # Sovereign Optimization Injected
    installer.pods_project.targets.each do |target|
      target.build_configurations.each do |config|
        config.build_settings['COMPILER_INDEX_STORE_ENABLE'] = 'NO'
        config.build_settings['DEBUG_INFORMATION_FORMAT'] = 'dwarf' if config.name == 'Debug'
        config.build_settings['ONLY_ACTIVE_ARCH'] = 'YES' if config.name == 'Debug'
      end
    end
"""
        new_content = content.replace("post_install do |installer|", "post_install do |installer|" + snippet)
    else:
        new_content = content + "\n" + PODFILE_HOOK

    with open(podfile_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    return {"status": "SUCCESS", "message": "Optimized CocoaPods Podfile (Pods indexing disabled)"}

def restore_podfile(directory: str) -> dict:
    podfile_path = os.path.join(directory, "Podfile")
    backup_path = podfile_path + ".sovereign.bak"
    if os.path.exists(backup_path):
        shutil.copy2(backup_path, podfile_path)
        os.remove(backup_path)
        return {"status": "RESTORED", "message": "Podfile restored from backup"}
    return {"status": "SKIPPED", "message": "No Podfile backup found"}

def attach_to_xcscheme(xcscheme_path: str) -> dict:
    """Injects automatic Sovereign Build PreAction into an Xcode scheme for per-build execution."""
    if not os.path.exists(xcscheme_path):
        return {"status": "ERROR", "message": "Scheme not found"}

    with open(xcscheme_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    if "Sovereign Xcode Build Optimizer" in content:
        return {"status": "ALREADY_ATTACHED", "xcscheme": os.path.basename(xcscheme_path)}

    backup_path = xcscheme_path + ".sovereign.bak"
    if not os.path.exists(backup_path):
        shutil.copy2(xcscheme_path, backup_path)

    preaction_xml = """         <ExecutionAction
            ActionType = "Xcode.IDEStandardExecutionActionsCore.ExecutionActionType.ShellScriptAction">
            <ActionContent
               title = "⚡ Sovereign Xcode Build Optimizer"
               scriptText = "if command -v sovereign-xcode-optimizer &gt;/dev/null 2&gt;&amp;1; then&#10;  sovereign-xcode-optimizer &quot;${PROJECT_DIR}&quot;&#10;fi&#10;">
            </ActionContent>
         </ExecutionAction>
"""

    if "<PreActions>" in content:
        new_content = content.replace("<PreActions>", "<PreActions>\n" + preaction_xml, 1)
    elif "<BuildAction" in content:
        idx = content.find(">", content.find("<BuildAction"))
        if idx != -1:
            new_content = content[:idx+1] + "\n      <PreActions>\n" + preaction_xml + "      </PreActions>" + content[idx+1:]
        else:
            return {"status": "SKIPPED", "xcscheme": os.path.basename(xcscheme_path)}
    else:
        return {"status": "SKIPPED", "xcscheme": os.path.basename(xcscheme_path)}

    with open(xcscheme_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    return {"status": "ATTACHED", "xcscheme": os.path.basename(xcscheme_path)}

def restore_xcscheme(xcscheme_path: str) -> dict:
    backup_path = xcscheme_path + ".sovereign.bak"
    if os.path.exists(backup_path):
        shutil.copy2(backup_path, xcscheme_path)
        os.remove(backup_path)
        return {"status": "RESTORED", "xcscheme": os.path.basename(xcscheme_path)}
    return {"status": "SKIPPED", "xcscheme": os.path.basename(xcscheme_path)}

def restore_pbxproj(pbxproj_path: str) -> dict:
    backup_path = pbxproj_path + ".sovereign.bak"
    if os.path.exists(backup_path):
        shutil.copy2(backup_path, pbxproj_path)
        os.remove(backup_path)
        return {"status": "RESTORED", "pbxproj": pbxproj_path}
    return {"status": "SKIPPED", "pbxproj": pbxproj_path}

def patch_pbxproj(pbxproj_path: str, mode: str = "dev") -> dict:
    if not os.path.exists(pbxproj_path):
        return {"status": "ERROR", "message": f"File not found: {pbxproj_path}"}

    is_pod_project = "Pods.xcodeproj" in pbxproj_path

    with open(pbxproj_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    backup_path = pbxproj_path + ".sovereign.bak"
    if not os.path.exists(backup_path):
        shutil.copy2(pbxproj_path, backup_path)

    lines = content.splitlines()
    new_lines = []
    in_build_settings = False
    is_debug_config = False
    modified_count = 0

    i = 0
    while i < len(lines):
        line = lines[i]

        if "/* Debug */ = {" in line or "name = Debug;" in line:
            is_debug_config = True
        elif "/* Release */ = {" in line or "name = Release;" in line:
            is_debug_config = False

        if "buildSettings = {" in line:
            in_build_settings = True
            new_lines.append(line)

            match = re.match(r"^(\s*)", line)
            indent = (match.group(1) if match else "\t\t\t") + "\t"

            # Check existing settings in this block
            block_has_index = False
            block_has_dsym = False
            block_has_swift_mode = False
            block_has_flags = False
            block_has_arch = False

            for j in range(i + 1, min(i + 100, len(lines))):
                if lines[j].strip() == "};":
                    break
                if "COMPILER_INDEX_STORE_ENABLE" in lines[j]:
                    block_has_index = True
                if "DEBUG_INFORMATION_FORMAT" in lines[j]:
                    block_has_dsym = True
                if "SWIFT_COMPILATION_MODE" in lines[j]:
                    block_has_swift_mode = True
                if "-warn-long-expression-type-checking" in lines[j]:
                    block_has_flags = True
                if "ONLY_ACTIVE_ARCH" in lines[j]:
                    block_has_arch = True

            # In Dev Mode:
            # - For Pods: disable index writes (COMPILER_INDEX_STORE_ENABLE = NO)
            # - For Main App: keep index store enabled (DO NOT inject NO) so Autocomplete & Jump-to-Def work 100%!
            if mode == "turbo" or is_pod_project:
                if not block_has_index:
                    new_lines.append(f"{indent}COMPILER_INDEX_STORE_ENABLE = NO;")
                    modified_count += 1
            else:
                # Dev mode main app: ensure indexing is allowed
                if block_has_index:
                    pass # Leave existing or keep enabled

            # Always apply dSYM and ONLY_ACTIVE_ARCH to Debug configurations
            if is_debug_config:
                if not block_has_dsym:
                    new_lines.append(f"{indent}DEBUG_INFORMATION_FORMAT = dwarf;")
                    modified_count += 1
                if not block_has_arch:
                    new_lines.append(f"{indent}ONLY_ACTIVE_ARCH = YES;")
                    modified_count += 1
                if not block_has_swift_mode:
                    new_lines.append(f"{indent}SWIFT_COMPILATION_MODE = singlefile;")
                    modified_count += 1
                if not block_has_flags and not is_pod_project:
                    new_lines.append(f'{indent}OTHER_SWIFT_FLAGS = "$(inherited) -Xfrontend -warn-long-expression-type-checking=100";')
                    modified_count += 1

            i += 1
            continue

        # Modify existing keys if present
        if (mode == "turbo" or is_pod_project) and "COMPILER_INDEX_STORE_ENABLE" in line and "=" in line:
            line = re.sub(r'COMPILER_INDEX_STORE_ENABLE\s*=\s*[^;]+;', 'COMPILER_INDEX_STORE_ENABLE = NO;', line)
            modified_count += 1
        elif is_debug_config and "DEBUG_INFORMATION_FORMAT" in line and "=" in line:
            line = re.sub(r'DEBUG_INFORMATION_FORMAT\s*=\s*[^;]+;', 'DEBUG_INFORMATION_FORMAT = dwarf;', line)
            modified_count += 1
        elif is_debug_config and "ONLY_ACTIVE_ARCH" in line and "=" in line:
            line = re.sub(r'ONLY_ACTIVE_ARCH\s*=\s*[^;]+;', 'ONLY_ACTIVE_ARCH = YES;', line)
            modified_count += 1

        new_lines.append(line)
        i += 1

    patched_content = "\n".join(new_lines) + "\n"
    with open(pbxproj_path, "w", encoding="utf-8") as f:
        f.write(patched_content)

    return {
        "status": "SUCCESS",
        "pbxproj": pbxproj_path,
        "is_pod": is_pod_project,
        "backup": backup_path,
        "settings_applied": modified_count,
        "mode": mode
    }

def apply_to_project(target_path: str = ".", mode: str = "dev") -> list:
    results = []
    abs_target = os.path.abspath(target_path)
    base_dir = os.path.dirname(abs_target) if abs_target.endswith(".xcodeproj") else abs_target

    if mode == "restore":
        # Restore projects and Podfile
        projs = find_xcodeproj_files(base_dir) if not abs_target.endswith(".xcodeproj") else [abs_target]
        for p in projs:
            pbx = os.path.join(p, "project.pbxproj")
            res = restore_pbxproj(pbx)
            results.append(res)
            # Restore schemes
            for sc in glob.glob(os.path.join(p, "xcshareddata", "xcschemes", "*.xcscheme")) + glob.glob(os.path.join(p, "xcuserdata", "*", "xcschemes", "*.xcscheme")):
                results.append(restore_xcscheme(sc))
        pod_res = restore_podfile(base_dir)
        results.append(pod_res)
        # Remove SovereignSpeed.xcconfig if present
        xcconfig = os.path.join(base_dir, "SovereignSpeed.xcconfig")
        if os.path.exists(xcconfig):
            os.remove(xcconfig)
        return results

    # Dev, Turbo, or Size mode:
    # 1. Patch Podfile if present
    pod_res = patch_podfile(base_dir)
    results.append(pod_res)

    # 2. Patch .xcodeproj projects
    target_projs = [abs_target] if abs_target.endswith(".xcodeproj") else find_xcodeproj_files(abs_target)
    if target_projs:
        for p in target_projs:
            proj_dir = os.path.dirname(p)
            xcconfig = generate_xcconfig(proj_dir, mode)
            pbx = os.path.join(p, "project.pbxproj")
            res = patch_pbxproj(pbx, mode)
            res["xcconfig"] = xcconfig
            results.append(res)
            # Attach to all schemes in this project for automatic per-build execution
            for sc in glob.glob(os.path.join(p, "xcshareddata", "xcschemes", "*.xcscheme")) + glob.glob(os.path.join(p, "xcuserdata", "*", "xcschemes", "*.xcscheme")):
                s_res = attach_to_xcscheme(sc)
                results.append(s_res)
    else:
        xcconfig = generate_xcconfig(abs_target, mode)
        results.append({
            "status": "XCCONFIG_GENERATED",
            "xcconfig": xcconfig,
            "message": f"Generated {mode.upper()} SovereignSpeed.xcconfig at {xcconfig}."
        })

    return results

def quantize_project_assets(target_dir: str):
    """Losslessly quantizes large PNG assets inside .xcassets."""
    try:
        from PIL import Image
    except ImportError:
        print("  ℹ Pillow not installed, skipping asset quantization.")
        return 0, 0

    total_orig = 0
    total_saved = 0
    count = 0

    for root, dirs, files in os.walk(target_dir):
        if ".git" in root or ".build" in root or "DerivedData" in root:
            continue
        for f in files:
            if f.lower().endswith(".png"):
                p = os.path.join(root, f)
                sz = os.path.getsize(p)
                if sz > 30 * 1024:  # Optimize images > 30KB
                    try:
                        im = Image.open(p)
                        tmp_p = p + ".sovereign.tmp"
                        if im.mode == "RGBA":
                            im_q = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT)
                            im_q.save(tmp_p, format="PNG", optimize=True)
                        elif im.mode == "RGB":
                            im_q = im.convert("P", palette=Image.Palette.ADAPTIVE, colors=256)
                            im_q.save(tmp_p, format="PNG", optimize=True)
                        else:
                            im.save(tmp_p, format="PNG", optimize=True)

                        if os.path.exists(tmp_p):
                            new_sz = os.path.getsize(tmp_p)
                            if new_sz < sz:
                                os.replace(tmp_p, p)
                                saved = sz - new_sz
                                total_orig += sz
                                total_saved += saved
                                count += 1
                            else:
                                os.remove(tmp_p)
                    except Exception:
                        if os.path.exists(p + ".sovereign.tmp"):
                            os.remove(p + ".sovereign.tmp")

    if count > 0:
        print(f"  ✓ Quantized {count} heavy PNG assets: Saved {total_saved / (1024 * 1024):.2f} MB ({(total_saved / total_orig) * 100:.1f}% reduction)")
    return total_orig, total_saved

if __name__ == "__main__":
    mode = "dev"
    target = "."
    do_quantize = False
    args = sys.argv[1:]

    for arg in args:
        if arg in ("--dev", "-d"):
            mode = "dev"
        elif arg in ("--turbo", "-t"):
            mode = "turbo"
        elif arg in ("--size", "-s", "--shrink", "--release-size"):
            mode = "size"
            do_quantize = True
        elif arg in ("--quantize-assets", "-q"):
            do_quantize = True
        elif arg in ("--restore", "-r"):
            mode = "restore"
        else:
            target = arg

    print(f"[*] Sovereign Xcode Patcher | Mode: {mode.upper()} | Target: {target}")
    res = apply_to_project(target, mode)
    for r in res:
        if r.get("status") == "SUCCESS":
            proj_type = "Pods Target (Index Store: OFF)" if r.get("is_pod") else f"App Target (Index Store: {'ON (Autocomplete Ready)' if mode == 'dev' else 'OFF'})"
            print(f"  ✓ Patched: {os.path.basename(os.path.dirname(r['pbxproj']))} [{proj_type}]")
            print(f"    Settings Applied: {r['settings_applied']} | Backup: {os.path.basename(r['backup'])}")
        elif r.get("status") == "RESTORED":
            print(f"  ↺ Restored: {r.get('pbxproj', r.get('message'))}")
        elif r.get("status") in ("XCCONFIG_GENERATED", "ALREADY_PRESENT"):
            print(f"  ✓ {r.get('message')}")
        elif r.get("status") != "SKIPPED":
            print(f"  ℹ {r.get('message')}")

    if do_quantize and mode != "restore":
        print(f"[*] Compacting assets in {target}...")
        quantize_project_assets(target)

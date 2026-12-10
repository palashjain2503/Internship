#!/usr/bin/env python3
"""
Auto-Syncing Tunnel Manager
- Extracts tunnel URL from cloudflared logs
- Updates .env and vite.config.js automatically
- Monitors tunnel health
"""
import subprocess
import time
import re
from pathlib import Path
import sys
import threading

TUNNEL_CMD = [
    "C:\\Program Files (x86)\\cloudflared\\cloudflared.exe",
    "tunnel",
    "--url", "http://localhost:5174",
    "--protocol", "http2"
]

def extract_tunnel_url_from_process():
    """Run cloudflared and extract URL from its output"""
    try:
        process = subprocess.Popen(
            TUNNEL_CMD,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        tunnel_url = None
        for line in process.stdout:
            print(f"[tunnel] {line.strip()}")
            
            # Extract URL from output
            match = re.search(r'https://([a-zA-Z0-9\-]+\.trycloudflare\.com)', line)
            if match:
                tunnel_url = "https://" + match.group(1)
                print(f"\n[FOUND] TUNNEL URL: {tunnel_url}\n")
                break
        
        return tunnel_url, process
    except Exception as e:
        print(f"[!] Error: {e}")
        return None, None

def update_config_files(tunnel_url):
    """Update .env and vite.config.js with tunnel URL"""
    domain = tunnel_url.replace("https://", "")
    
    # Update .env
    env_file = Path("backend/.env")
    if env_file.exists():
        content = env_file.read_text()
        if re.search(r'^FRONTEND_BASE_URL=', content, flags=re.MULTILINE):
            content = re.sub(
                r'^FRONTEND_BASE_URL=.*$',
                f'FRONTEND_BASE_URL={tunnel_url}',
                content,
                flags=re.MULTILINE
            )
        else:
            content = content.rstrip() + f"\nFRONTEND_BASE_URL={tunnel_url}\n"
        env_file.write_text(content)
        print("[OK] Updated .env")
    
    # Update vite.config.js
    vite_file = Path("frontend/vite.config.js")
    if vite_file.exists():
        content = vite_file.read_text()
        if "allowedHosts: true" not in content:
            content = re.sub(
                r'"[a-zA-Z0-9\-]+\.trycloudflare\.com"',
                f'"{domain}"',
                content
            )
        vite_file.write_text(content)
        print("[OK] Updated vite.config.js")
    
    # Save URL to a marker file for reference
    Path("TUNNEL_URL.txt").write_text(tunnel_url)
    print("[OK] Saved tunnel URL to TUNNEL_URL.txt")
    return True

def drain_tunnel_output(process):
    """Keep reading cloudflared logs so its stdout pipe never blocks."""
    try:
        for line in process.stdout:
            print(f"[tunnel] {line.strip()}")
    except Exception as e:
        print(f"[!] Tunnel log drain stopped: {e}")

def main():
    print("=" * 60)
    print("Cloudflare Tunnel Auto-Manager")
    print("=" * 60)
    
    tunnel_url, process = extract_tunnel_url_from_process()
    
    if tunnel_url:
        if update_config_files(tunnel_url):
            threading.Thread(
                target=drain_tunnel_output,
                args=(process,),
                daemon=True
            ).start()
            print("\n" + "=" * 60)
            print(f"TUNNEL READY: {tunnel_url}")
            print("=" * 60)
            print("\nKeeping tunnel alive (Ctrl+C to stop)...\n")
            try:
                process.wait()
            except KeyboardInterrupt:
                process.terminate()
                print("\n[!] Tunnel stopped")
    else:
        print("[!] Could not extract tunnel URL")
        sys.exit(1)

if __name__ == "__main__":
    main()

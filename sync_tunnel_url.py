#!/usr/bin/env python3
"""
Auto-sync tunnel URL from cloudflared output to .env and vite.config.js
Run this once tunnel is started to extract and inject the URL.
"""
import subprocess
import re
import time
from pathlib import Path

def extract_tunnel_url():
    """Extract tunnel URL from cloudflared process"""
    try:
        # Run cloudflared with status flag to get tunnel info
        result = subprocess.run(
            ['cloudflared', 'tunnel', 'info', '--token'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        # Try to find https URL in output
        match = re.search(r'https://[a-zA-Z0-9\-]+\.trycloudflare\.com', result.stdout)
        if match:
            return match.group(0)
            
    except Exception as e:
        print(f"[Error] Could not get tunnel status: {e}")
    
    return None

def update_env_file(tunnel_url):
    """Update .env with tunnel URL"""
    env_file = Path("backend/.env")
    if not env_file.exists():
        print("[Error] backend/.env not found")
        return False
        
    content = env_file.read_text()
    
    # Replace or add FRONTEND_BASE_URL
    if "FRONTEND_BASE_URL=" in content:
        content = re.sub(
            r'^FRONTEND_BASE_URL=.*$',
            f'FRONTEND_BASE_URL={tunnel_url}',
            content,
            flags=re.MULTILINE
        )
    else:
        content = content.rstrip() + f"\nFRONTEND_BASE_URL={tunnel_url}\n"
    
    env_file.write_text(content)
    print(f"[✓] Updated .env with {tunnel_url}")
    return True

def update_vite_config(tunnel_url):
    """Update vite.config.js with tunnel URL"""
    config_file = Path("frontend/vite.config.js")
    if not config_file.exists():
        print("[Error] frontend/vite.config.js not found")
        return False
        
    content = config_file.read_text()
    
    # Extract domain without https://
    domain = tunnel_url.replace("https://", "")
    
    # Replace allowedHosts
    if "allowedHosts: true" not in content:
        content = re.sub(
            r'allowedHosts:\s*\[\s*"[a-zA-Z0-9\-]+\.trycloudflare\.com"\s*\]',
            f'allowedHosts: ["{domain}"]',
            content
        )
    
    config_file.write_text(content)
    print(f"[✓] Updated vite.config.js with {domain}")
    return True

def main():
    print("[*] Extracting tunnel URL from cloudflared...")
    tunnel_url = extract_tunnel_url()
    
    if not tunnel_url:
        print("[!] Could not extract tunnel URL. Make sure cloudflared is running.")
        print("[!] Try: cloudflared tunnel --url http://localhost:5174")
        return False
    
    print(f"[✓] Found tunnel URL: {tunnel_url}")
    
    if update_env_file(tunnel_url) and update_vite_config(tunnel_url):
        print("[✓] All config files updated. Restart Vite and backend now.")
        return True
    
    return False

if __name__ == "__main__":
    main()

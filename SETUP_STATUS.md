# Internship Platform - Setup Summary (May 3, 2026)

## 🟢 SERVICES STATUS

### Working Locally:
- **Vite Frontend**: http://localhost:5174/ ✓ RUNNING
- **Flask Backend**: http://127.0.0.1:5050/ ✓ RUNNING  
- **Socket.IO**: Connected on Flask ✓
- **SQLite DB**: backend/database.db ✓

### Tunnel Status:
- **Cloudflare Tunnel**: Running with HTTP/2 protocol ✓
- **Latest Tunnel URL**: https://celebrate-bonus-representation-duration.trycloudflare.com
- **Issue**: Tunnel URL times out when accessed (tunnel connects OUT but can't be reached)

---

## 📋 Quick Access

### For Local Testing (WORKS):
```bash
# Terminal 1: Backend
cd backend
python app.py

# Terminal 2: Frontend
cd frontend
npm run dev

# Then visit:
http://localhost:5174/LiveCase.ai.html
```

### For Tunnel Testing (WIP):
**Current Tunnel URL**: https://celebrate-bonus-representation-duration.trycloudflare.com

⚠️ Note: This URL may timeout or change. See `TUNNEL_URL.txt` for latest URL.

---

## 🔧 Auto-Sync System

### tunnel_manager.py
Automatically:
- Extracts tunnel URL from cloudflared output
- Updates `backend/.env` with `FRONTEND_BASE_URL`
- Updates `frontend/vite.config.js` with `allowedHosts`
- Keeps tunnel alive

**Run:**
```bash
python tunnel_manager.py
```

---

## 🆘 Current Blockers

1. **Tunnel Reliability**: Quick tunnels create new URLs on each restart
   - Solution: Use tunnel_manager.py to auto-sync
   
2. **Tunnel Responsiveness**: Tunnel connects but times out on access
   - Possible causes:
     - Network/NAT issue with HTTP/2
     - Cloudflare edge routing problem
     - Windows firewall blocking inbound
   - To debug: Try `--protocol quic` or `--protocol h2mux`

3. **Socket.IO over Tunnel**: WebSocket upgrade may timeout
   - Need to test `/socket.io` endpoint separately

---

## 📝 Configuration Files

- `.env`: `FRONTEND_BASE_URL=https://celebrate-bonus-representation-duration.trycloudflare.com`
- `vite.config.js`: `allowedHosts: ["celebrate-bonus-representation-duration.trycloudflare.com"]`
- `vite.config.js`: `port: 5174` (explicit port binding)

---

## ✅ Completed Tasks
- [x] Deferred Socket.IO to post-Publish
- [x] Auto-student-view for URL joins
- [x] QR code with public URL
- [x] Vite pinned to port 5174
- [x] Flask loads .env
- [x] Auto-tunnel-URL syncing (tunnel_manager.py)

## ⏳ Pending
- [ ] Fix tunnel timeout issues
- [ ] Test Socket.IO through tunnel
- [ ] End-to-end QR join test

# 📋 Deployment Checklist for New Server

Use this checklist when deploying to a new server.

## Pre-Deployment

- [ ] Server has Python 3.8+ installed
  ```bash
  python3 --version
  ```

- [ ] Server has Git installed
  ```bash
  git --version
  ```

- [ ] Server has internet access (for pip packages)

- [ ] Firewall allows port 8600 (or your custom port)

## Deployment Steps

### 1. Clone Repository

- [ ] Choose installation directory
  ```bash
  # Example locations (choose any you want):
  # /opt/openstack-dashboard
  # /home/user/dashboard
  # /srv/openstack-intel
  # ANY path works!
  ```

- [ ] Clone the repository
  ```bash
  git clone <your-repo-url> /your/chosen/path
  cd /your/chosen/path
  ```

### 2. Verify Setup

- [ ] Run setup check
  ```bash
  python3 check_dashboard_setup.py
  ```

- [ ] Verify output shows: `✅ ALL CHECKS PASSED!`

### 3. Start Dashboard

- [ ] Make scripts executable (if needed)
  ```bash
  chmod +x start.sh start_dashboard.sh
  ```

- [ ] Start the dashboard
  ```bash
  ./start.sh
  ```

- [ ] Wait for message: `🌐 Launching dashboard...`

### 4. Verify Access

- [ ] Open browser to http://localhost:8600

- [ ] Verify dashboard loads

- [ ] Check that "Version Inventory" tab works (no warning message)

- [ ] Check that "Repository Scanner" tab works

### 5. Network Access (Optional)

If you need to access from other machines:

- [ ] Find server IP
  ```bash
  hostname -I
  ```

- [ ] Open firewall port
  ```bash
  # Ubuntu/Debian
  sudo ufw allow 8600/tcp
  
  # CentOS/RHEL
  sudo firewall-cmd --add-port=8600/tcp --permanent
  sudo firewall-cmd --reload
  ```

- [ ] Test from another machine: http://SERVER_IP:8600

### 6. Custom Configuration (Optional)

- [ ] Set custom port (if needed)
  ```bash
  PORT=9000 ./start.sh
  ```

- [ ] Set custom host (if needed)
  ```bash
  SERVER_IP=192.168.1.100 ./start.sh
  ```

- [ ] Set GitHub token (if needed for API rate limits)
  ```bash
  export GITHUB_TOKEN=your_token_here
  ./start.sh
  ```

### 7. Systemd Service (Optional - for production)

- [ ] Create systemd service file
  ```bash
  sudo nano /etc/systemd/system/openstack-dashboard.service
  ```

- [ ] Add service configuration:
  ```ini
  [Unit]
  Description=OpenStack Intelligence Dashboard
  After=network.target

  [Service]
  Type=simple
  User=YOUR_USER
  WorkingDirectory=/your/chosen/path
  Environment="PATH=/your/chosen/path/.venv/bin"
  ExecStart=/your/chosen/path/.venv/bin/streamlit run /your/chosen/path/dashboard/app.py --server.port=8600 --server.address=0.0.0.0
  Restart=always

  [Install]
  WantedBy=multi-user.target
  ```

- [ ] Enable and start service
  ```bash
  sudo systemctl daemon-reload
  sudo systemctl enable openstack-dashboard
  sudo systemctl start openstack-dashboard
  sudo systemctl status openstack-dashboard
  ```

### 8. Automated Reports (Optional)

- [ ] Set up cron job for automated scans
  ```bash
  crontab -e
  ```

- [ ] Add cron entry (weekly scan on Sunday at midnight):
  ```
  0 0 * * 0 cd /your/chosen/path && /your/chosen/path/.venv/bin/python3 version_inventory.py
  ```

### 9. Notifications (Optional)

- [ ] Configure Slack notifications (if needed)
  ```bash
  # Edit notify/slack_notify.py with your webhook URL
  nano notify/slack_notify.py
  ```

- [ ] Configure Teams notifications (if needed)
  ```bash
  # Edit notify/teams_notify.py with your webhook URL
  nano notify/teams_notify.py
  ```

- [ ] Test notifications
  ```bash
  python3 notify/slack_notify.py
  python3 notify/teams_notify.py
  ```

## Post-Deployment Verification

- [ ] Dashboard is accessible
- [ ] Version inventory scanner works
- [ ] Repository scanner works
- [ ] Reports are generated in `reports/` directory
- [ ] No error messages in the UI
- [ ] Logs show no errors

## Troubleshooting

If something doesn't work:

1. **Check the setup:**
   ```bash
   python3 check_dashboard_setup.py
   ```

2. **Verify you're in the right directory:**
   ```bash
   pwd
   ls -la  # Should see dashboard/, version_inventory.py, etc.
   ```

3. **Check Python version:**
   ```bash
   python3 --version  # Should be 3.8 or higher
   ```

4. **Reinstall dependencies:**
   ```bash
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

5. **Check logs:**
   ```bash
   # If running with systemd
   sudo journalctl -u openstack-dashboard -f
   ```

## Migration from Old Server

If migrating from an existing installation:

- [ ] Stop old instance
  ```bash
  # On old server
  pkill -f streamlit
  # or
  sudo systemctl stop openstack-dashboard
  ```

- [ ] Copy reports (optional)
  ```bash
  scp -r old-server:/old/path/reports /new/path/
  ```

- [ ] Deploy on new server (follow steps above)

- [ ] Update any external scripts/cron jobs with new paths

- [ ] Update bookmarks/documentation with new URL

## Success Criteria

✅ Dashboard loads without errors
✅ Version inventory scanner available (no warning)
✅ Repository scanner available (no warning)
✅ Can run scans and generate reports
✅ Reports saved to `reports/` directory
✅ Accessible from intended networks

## Notes

- Installation path: `_______________________________`
- Server IP: `_______________________________`
- Port: `_______________________________`
- Deployment date: `_______________________________`
- Deployed by: `_______________________________`

---

**Remember:** The application is now fully portable. You can deploy it to ANY path on ANY server without modifying ANY code! 🎉

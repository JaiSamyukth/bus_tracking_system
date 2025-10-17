# Deployment Guide - Bus Tracking System

Complete guide for deploying the bus tracking system to production.

## System Requirements

### Server Specifications

**Minimum (100 buses)**:
- CPU: 4 cores
- RAM: 8 GB
- Storage: 100 GB SSD
- Network: 100 Mbps

**Recommended (500+ buses)**:
- CPU: 8 cores
- RAM: 16 GB
- Storage: 500 GB SSD
- Network: 1 Gbps

### Software Requirements

- Ubuntu 20.04 LTS or newer
- Python 3.8+
- Node.js 16+
- PostgreSQL 14+ with PostGIS
- Redis 6+
- Nginx 1.18+

## Pre-Deployment Checklist

- [ ] Domain names configured (api.bustracking.gov.in, app.bustracking.gov.in, admin.bustracking.gov.in)
- [ ] SSL certificates obtained (Let's Encrypt recommended)
- [ ] Server firewall configured (ports 80, 443, 5432, 6379)
- [ ] Database backup strategy in place
- [ ] Monitoring tools configured
- [ ] API keys generated and secured

## Step 1: Server Setup

### 1.1 Update System

```bash
sudo apt update
sudo apt upgrade -y
sudo apt install -y build-essential curl git
```

### 1.2 Install PostgreSQL with PostGIS

```bash
# Add PostgreSQL repository
sudo sh -c 'echo "deb http://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list'
wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | sudo apt-key add -

sudo apt update
sudo apt install -y postgresql-14 postgresql-14-postgis-3 postgresql-contrib

# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql

# Create database
sudo -u postgres psql << EOF
CREATE DATABASE bus_tracking;
\c bus_tracking
CREATE EXTENSION postgis;
CREATE USER bususer WITH PASSWORD 'CHANGE_THIS_PASSWORD';
GRANT ALL PRIVILEGES ON DATABASE bus_tracking TO bususer;
GRANT ALL ON ALL TABLES IN SCHEMA public TO bususer;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO bususer;
GRANT ALL ON ALL FUNCTIONS IN SCHEMA public TO bususer;
ALTER USER bususer CREATEDB;
\q
EOF
```

### 1.3 Install Redis

```bash
sudo apt install -y redis-server

# Configure Redis
sudo nano /etc/redis/redis.conf
# Set: maxmemory 2gb
# Set: maxmemory-policy allkeys-lru

sudo systemctl restart redis
sudo systemctl enable redis
```

### 1.4 Install Python

```bash
sudo apt install -y python3.10 python3.10-venv python3.10-dev python3-pip
```

### 1.5 Install Node.js

```bash
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs
```

### 1.6 Install Nginx

```bash
sudo apt install -y nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

## Step 2: Deploy Backend

### 2.1 Clone Repository

```bash
sudo mkdir -p /opt/bus-tracking
sudo chown $USER:$USER /opt/bus-tracking
cd /opt/bus-tracking
# Clone or copy your code here
```

### 2.2 Setup Backend

```bash
cd /opt/bus-tracking/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn

# Create .env file
cat > .env << EOF
DATABASE_URL=postgresql://bususer:CHANGE_THIS_PASSWORD@localhost:5432/bus_tracking
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=$(openssl rand -hex 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
API_KEY_ETM=$(openssl rand -hex 32)
CORS_ORIGINS=https://app.bustracking.gov.in,https://admin.bustracking.gov.in
ENVIRONMENT=production
EOF

# Initialize database
python init_db.py
```

### 2.3 Create Systemd Service

```bash
sudo nano /etc/systemd/system/bus-tracking-api.service
```

Add:
```ini
[Unit]
Description=Bus Tracking API
After=network.target postgresql.service redis.service

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/bus-tracking/backend
Environment="PATH=/opt/bus-tracking/backend/venv/bin"
ExecStart=/opt/bus-tracking/backend/venv/bin/gunicorn main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --access-logfile /var/log/bus-tracking-api.access.log \
    --error-logfile /var/log/bus-tracking-api.error.log
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Set permissions
sudo chown -R www-data:www-data /opt/bus-tracking/backend

# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable bus-tracking-api
sudo systemctl start bus-tracking-api
sudo systemctl status bus-tracking-api
```

## Step 3: Deploy Frontend Apps

### 3.1 Build Passenger App

```bash
cd /opt/bus-tracking/passenger-app

# Create .env file
cat > .env << EOF
REACT_APP_API_BASE_URL=https://api.bustracking.gov.in
REACT_APP_WS_URL=wss://api.bustracking.gov.in/ws/passenger
EOF

# Install and build
npm install
npm run build

# Copy to web root
sudo mkdir -p /var/www/passenger-app
sudo cp -r build/* /var/www/passenger-app/
sudo chown -R www-data:www-data /var/www/passenger-app
```

### 3.2 Build Admin Dashboard

```bash
cd /opt/bus-tracking/admin-dashboard

# Create .env file
cat > .env << EOF
REACT_APP_API_BASE_URL=https://api.bustracking.gov.in
REACT_APP_WS_URL=wss://api.bustracking.gov.in/ws/admin
EOF

# Install and build
npm install
npm run build

# Copy to web root
sudo mkdir -p /var/www/admin-dashboard
sudo cp -r build/* /var/www/admin-dashboard/
sudo chown -R www-data:www-data /var/www/admin-dashboard
```

## Step 4: Configure Nginx

### 4.1 API Server Config

```bash
sudo nano /etc/nginx/sites-available/bus-tracking-api
```

Add:
```nginx
server {
    listen 80;
    server_name api.bustracking.gov.in;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name api.bustracking.gov.in;

    ssl_certificate /etc/letsencrypt/live/api.bustracking.gov.in/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/api.bustracking.gov.in/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    client_max_body_size 10M;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /ws/ {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    access_log /var/log/nginx/bus-api-access.log;
    error_log /var/log/nginx/bus-api-error.log;
}
```

### 4.2 Passenger App Config

```bash
sudo nano /etc/nginx/sites-available/bus-tracking-passenger
```

Add:
```nginx
server {
    listen 80;
    server_name app.bustracking.gov.in www.app.bustracking.gov.in;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name app.bustracking.gov.in www.app.bustracking.gov.in;

    ssl_certificate /etc/letsencrypt/live/app.bustracking.gov.in/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/app.bustracking.gov.in/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    root /var/www/passenger-app;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

    access_log /var/log/nginx/passenger-app-access.log;
    error_log /var/log/nginx/passenger-app-error.log;
}
```

### 4.3 Admin Dashboard Config

```bash
sudo nano /etc/nginx/sites-available/bus-tracking-admin
```

Add:
```nginx
server {
    listen 80;
    server_name admin.bustracking.gov.in;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name admin.bustracking.gov.in;

    ssl_certificate /etc/letsencrypt/live/admin.bustracking.gov.in/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/admin.bustracking.gov.in/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    root /var/www/admin-dashboard;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

    access_log /var/log/nginx/admin-dashboard-access.log;
    error_log /var/log/nginx/admin-dashboard-error.log;
}
```

### 4.4 Enable Sites

```bash
sudo ln -s /etc/nginx/sites-available/bus-tracking-api /etc/nginx/sites-enabled/
sudo ln -s /etc/nginx/sites-available/bus-tracking-passenger /etc/nginx/sites-enabled/
sudo ln -s /etc/nginx/sites-available/bus-tracking-admin /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Reload Nginx
sudo systemctl reload nginx
```

## Step 5: SSL Certificates

### Using Let's Encrypt

```bash
sudo apt install -y certbot python3-certbot-nginx

# Obtain certificates
sudo certbot --nginx -d api.bustracking.gov.in
sudo certbot --nginx -d app.bustracking.gov.in
sudo certbot --nginx -d admin.bustracking.gov.in

# Auto-renewal is configured automatically
```

## Step 6: Firewall Configuration

```bash
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

## Step 7: Monitoring Setup

### 7.1 Install Prometheus (Optional)

```bash
# Download and install Prometheus
wget https://github.com/prometheus/prometheus/releases/download/v2.45.0/prometheus-2.45.0.linux-amd64.tar.gz
tar xvfz prometheus-*.tar.gz
sudo mv prometheus-2.45.0.linux-amd64 /opt/prometheus

# Create systemd service
sudo nano /etc/systemd/system/prometheus.service
```

### 7.2 Log Monitoring

```bash
# View API logs
sudo tail -f /var/log/bus-tracking-api.error.log

# View Nginx logs
sudo tail -f /var/log/nginx/bus-api-access.log
```

## Step 8: Database Backup

### 8.1 Create Backup Script

```bash
sudo nano /opt/bus-tracking/backup.sh
```

Add:
```bash
#!/bin/bash
BACKUP_DIR="/backups/bus-tracking"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

pg_dump -U bususer bus_tracking | gzip > $BACKUP_DIR/bus_tracking_$DATE.sql.gz

# Keep only last 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

```bash
sudo chmod +x /opt/bus-tracking/backup.sh

# Add to crontab (daily at 2 AM)
(crontab -l 2>/dev/null; echo "0 2 * * * /opt/bus-tracking/backup.sh") | crontab -
```

## Step 9: ETM Device Configuration

### 9.1 Get API Key

The API key is in `/opt/bus-tracking/backend/.env` as `API_KEY_ETM`.

### 9.2 Configure ETM Devices

On each ETM device, create `.env` file:

```
BUS_ID=KA01-XXXX
ROUTE_ID=RT-XXXX
API_BASE_URL=https://api.bustracking.gov.in
API_KEY=<API_KEY_ETM from backend>
GPS_UPDATE_INTERVAL=10
```

## Step 10: Testing

### 10.1 Health Checks

```bash
# API health
curl https://api.bustracking.gov.in/api/v1/health

# Passenger app
curl https://app.bustracking.gov.in

# Admin dashboard
curl https://admin.bustracking.gov.in
```

### 10.2 ETM Test

```bash
cd /opt/bus-tracking/etm-module
source venv/bin/activate
python main.py --mock-gps
```

## Maintenance

### Update Backend

```bash
cd /opt/bus-tracking/backend
git pull  # or copy new files
source venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart bus-tracking-api
```

### Update Frontend

```bash
# Passenger app
cd /opt/bus-tracking/passenger-app
git pull
npm install
npm run build
sudo cp -r build/* /var/www/passenger-app/

# Admin dashboard
cd /opt/bus-tracking/admin-dashboard
git pull
npm install
npm run build
sudo cp -r build/* /var/www/admin-dashboard/
```

### Database Maintenance

```bash
# Vacuum and analyze
sudo -u postgres psql bus_tracking -c "VACUUM ANALYZE;"

# Check database size
sudo -u postgres psql bus_tracking -c "SELECT pg_size_pretty(pg_database_size('bus_tracking'));"
```

## Troubleshooting

### Backend Not Starting

```bash
sudo systemctl status bus-tracking-api
sudo journalctl -u bus-tracking-api -n 100
```

### Database Connection Issues

```bash
sudo -u postgres psql bus_tracking -c "SELECT 1;"
```

### Nginx Issues

```bash
sudo nginx -t
sudo systemctl status nginx
sudo tail -f /var/log/nginx/error.log
```

## Security Best Practices

1. **Change all default passwords**
2. **Enable firewall**
3. **Keep system updated**: `sudo apt update && sudo apt upgrade`
4. **Monitor logs regularly**
5. **Set up automated backups**
6. **Use strong SSL certificates**
7. **Implement rate limiting**
8. **Regular security audits**

## Support

For issues or questions, contact the development team.

## License

Government Use

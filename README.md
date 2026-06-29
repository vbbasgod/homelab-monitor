# 🖥️ HomeLab Monitor

> Production-grade monitoring stack with all 5 tools running on AWS EC2 Ubuntu — built in 1 day.

![Grafana Dashboard](images/grafana-dashboard.png)

## 🚀 What is this?

A complete observability stack that monitors your server in real time, aggregates logs, and sends email alerts when something goes wrong.

## 🛠️ Tools Used

| Tool | Purpose | Port |
|------|---------|------|
| **Prometheus** | Metrics collection + alert rules | 9090 |
| **Grafana** | Dashboards + visualization | 3000 |
| **Loki + Promtail** | Log aggregation + querying | 3100 |
| **Alertmanager** | Email alert routing | 9093 |
| **Zabbix** | Agent-based host monitoring | 8080 |
| **Nginx** | Reverse proxy + landing page | 80 |

## 📸 Screenshots

### Landing Page
![Landing Page](images/landing-page.png)

### Grafana Dashboard
![Grafana](images/grafana-dashboard.png)

### Prometheus
![Prometheus](images/prometheus.png)

### Alertmanager
![Alertmanager](images/alertmanager.png)

### Zabbix
![Zabbix](images/zabbix.png)

## ⚙️ Architecture
## 📋 Prerequisites

- AWS Account
- EC2 t2.medium or higher (4 GB RAM minimum)
- Ubuntu 24.04 LTS
- 20 GB storage
- Docker + Docker Compose v2
- Gmail account with App Password

## 🔧 Step-by-Step Setup

### Step 1 — Launch EC2

1. Go to AWS Console → EC2 → Launch Instance
2. Name: `homelab-monitor`
3. AMI: Ubuntu Server 24.04 LTS
4. Instance type: t2.medium
5. Key pair: Create new → download .pem file
6. Storage: 20 GB gp3
7. Launch

### Step 2 — Open Security Group Ports

Go to EC2 → Security Groups → Edit inbound rules → Add:

| Port | Purpose |
|------|---------|
| 22 | SSH |
| 80 | Nginx landing page |
| 3000 | Grafana |
| 9090 | Prometheus |
| 9093 | Alertmanager |
| 3100 | Loki |
| 5000 | Demo app |
| 8080 | Zabbix web |
| 10050 | Zabbix agent |
| 10051 | Zabbix server |

### Step 3 — SSH into EC2

```bash
chmod 400 ~/homelab-key.pem
ssh -i ~/homelab-key.pem ubuntu@YOUR_EC2_IP
```

### Step 4 — Install Docker

```bash
sudo apt update && sudo apt upgrade -y
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker ubuntu && newgrp docker
sudo apt-get install -y docker-compose-plugin git curl wget unzip nano stress-ng
docker --version && docker compose version
```

### Step 5 — Clone and Configure

```bash
git clone https://github.com/vbbasgod/homelab-monitor.git
cd homelab-monitor
cp .env.example .env
nano .env
```

Fill in your Gmail credentials:
> **Get Gmail App Password:** myaccount.google.com/security → 2FA → App passwords → create one

### Step 6 — Start the Stack

```bash
docker compose up -d
docker compose ps
```

Wait 5 minutes for all containers to start.

### Step 7 — Open the Dashboards

| URL | Tool | Login |
|-----|------|-------|
| http://YOUR_EC2_IP | Landing page | - |
| http://YOUR_EC2_IP:3000 | Grafana | admin / HomeLab@Monitor#9 |
| http://YOUR_EC2_IP:9090 | Prometheus | - |
| http://YOUR_EC2_IP:9093 | Alertmanager | - |
| http://YOUR_EC2_IP:8080 | Zabbix | Admin / zabbix |

### Step 8 — Add Load and Trigger Alerts

```bash
# HTTP errors — triggers AppHighErrorRate
for i in $(seq 1 200); do
  curl -s http://localhost:5000/api/crash > /dev/null
done

# CPU load — triggers HighCPUUsage
stress-ng --cpu 0 --cpu-load 85 --timeout 120s &

# Memory load — triggers HighMemoryUsage
stress-ng --vm 1 --vm-bytes 2G --timeout 90s &
```

Check your email in 60 seconds for alert notifications.

## 📁 Project Structure
homelab-monitor/

├── docker-compose.yml          # All 12 services

├── .env.example                # Credentials template

├── .gitignore

├── app/

│   ├── app.py                  # Flask demo app

│   ├── Dockerfile

│   └── requirements.txt

├── prometheus/

│   ├── prometheus.yml          # Scrape configs

│   └── alert_rules.yml         # 6 alert rules

├── alertmanager/

│   └── alertmanager.yml        # Email routing

├── loki/

│   └── loki-config.yml

├── promtail/

│   └── promtail-config.yml

├── grafana/

│   └── provisioning/

│       ├── datasources/        # Auto-wires Prometheus + Loki

│       └── dashboards/         # Auto-loads dashboard

├── nginx/

│   └── nginx.conf              # Reverse proxy

└── images/                     # Screenshots
## 🚨 Alert Rules

| Alert | Condition | Severity |
|-------|-----------|----------|
| HighCPUUsage | CPU > 80% for 1m | warning |
| HighMemoryUsage | Memory > 85% for 2m | warning |
| DiskSpaceLow | Disk > 80% for 5m | critical |
| ServiceDown | Any target down 30s | critical |
| AppHighErrorRate | Errors > 0.1/s for 1m | warning |
| AppHighLatency | p95 latency > 2s for 2m | warning |

## 💰 Cost

- t2.medium: ~$0.046/hr = ~$1.10/day
- **Stop instance when not using to save money**
- AWS Console → EC2 → Instance State → Stop

## 🛑 Stop Everything

```bash
docker compose down        # stop containers
docker compose down -v     # stop + delete all data
```

## 👨‍💻 Author

- GitHub: [@vbbasgod](https://github.com/vbbasgod)
- Project built on AWS EC2 Ubuntu 24.04
- All 5 monitoring tools running in Docker

# ALPR System - Custom Configuration Guide

## Table of Contents
- [Alerting System](#alerting-system)
- [Backup & Recovery](#backup--recovery)
- [Monitoring Setup](#monitoring-setup)
- [Security Configuration](#security-configuration)
- [Troubleshooting](#troubleshooting)

## Alerting System

### Alert Rules
- **Location**: `monitoring/prometheus/alerts.yml`
- **Test Script**: `scripts/test-alerts.sh`

### Alert Types
1. **High Error Rate**
   - Trigger: >5% of requests return 5xx errors
   - Severity: Critical
   
2. **High Latency**
   - Trigger: 95th percentile latency > 1s
   - Severity: Warning
   
3. **Service Down**
   - Trigger: Service unreachable for >1m
   - Severity: Critical
   
4. **Low Disk Space**
   - Trigger: <20% disk space available
   - Severity: Warning

## Backup & Recovery

### Backup Configuration
- **Script**: `backup/backup-db.sh`
- **Schedule**: Daily at 2 AM
- **Retention**: 30 days
- **Location**: `/path/to/backups`

### Verification
```bash
# Run backup verification
./scripts/verify-backup.sh

# View verification log
cat /path/to/backups/verification.log
```

## Monitoring Setup

### Components
- **Prometheus**: Metrics collection
- **Grafana**: Visualization & Dashboards
- **Loki**: Log aggregation
- **Promtail**: Log collection

### Access
- Grafana: `http://localhost:3000` (admin:admin)
- Prometheus: `http://localhost:9090`
- Loki: `http://localhost:3100`

## Security Configuration

### Firewall Rules
- **SSH**: Port 22
- **HTTP/HTTPS**: Ports 80, 443
- **Monitoring**: Ports 3000, 9090, 9093, 9100

### Automatic Updates
- **Configuration**: `/etc/apt/apt.conf.d/50unattended-upgrades`
- **Schedule**: Daily
- **Reboot**: 02:00 AM if needed

## Troubleshooting

### Common Issues
1. **Alerts Not Triggering**
   - Check Prometheus targets
   - Verify alert rules syntax
   - Check notification channel configuration

2. **Backup Failures**
   - Verify disk space
   - Check PostgreSQL connection
   - Review logs in `/var/log/backup.log`

3. **High Resource Usage**
   - Check container logs
   - Review Prometheus metrics
   - Monitor system resources with `htop`

### Logs
- Application: `/var/log/alpr/`
- Nginx: `/var/log/nginx/`
- System: `/var/log/syslog`

## Maintenance

### Regular Checks
1. Verify backups weekly
2. Review alert history
3. Update system packages
4. Rotate logs

### Update Procedure
1. Pull latest changes
2. Run tests
3. Deploy updates
4. Verify functionality
5. Monitor for issues

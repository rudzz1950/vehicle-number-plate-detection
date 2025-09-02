# DNS Configuration Guide

## Prerequisites
- A domain name (e.g., your-domain.com)
- Access to your domain registrar's DNS management console
- Public IP address of your server

## Step 1: Set Up A Records
Create the following A records in your DNS provider's control panel:

| Host | Type | Value | TTL |
|------|------|-------|-----|
| @    | A    | YOUR_SERVER_IP | 3600 |
| www  | A    | YOUR_SERVER_IP | 3600 |
| api  | A    | YOUR_SERVER_IP | 3600 |
| app  | A    | YOUR_SERVER_IP | 3600 |

## Step 2: Set Up CNAME (Optional)
For subdomains that should point to the same server:

| Host | Type | Value | TTL |
|------|------|-------|-----|
| *    | CNAME| your-domain.com | 3600 |

## Step 3: Verify DNS Propagation
```bash
dig your-domain.com
dig www.your-domain.com
dig api.your-domain.com
```

## Step 4: Configure Nginx
Update the following files with your domain:
- `nginx/conf.d/alpr.conf`
- `.env`

## Common DNS Providers
- [Cloudflare](https://dash.cloudflare.com/)
- [GoDaddy](https://dcc.godaddy.com/)
- [Namecheap](https://ap.www.namecheap.com/domains/)
- [AWS Route 53](https://console.aws.amazon.com/route53/)

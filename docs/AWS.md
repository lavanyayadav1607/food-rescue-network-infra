# Food Rescue Network on AWS

## Deployment design · 2026-12-28

The project owner selected a dedicated small Mumbai EC2 instance for continuous operation. The administrator and NGO data are fictional. Never add real food offers or personal details to this demonstration.

|Component|Decision and reason|
|---|---|
|Hosting|Use one on-demand t3a.micro in ap-south-1a. The nano class has 512 MiB, below the observed combined installation load. AWS declined the 1 GiB ARM size in all three zones. The AMD equivalent has 2 vCPUs and 1 GiB, with standard CPU credits to bound cost. Sustained load can throttle it.|
|Domain|GoDaddy delegates vikrota.com to a public Route 53 zone. The old nameservers refused queries. Both 300-second A records use the new dedicated Elastic IP. No other records were requested.|
|Proxy|nginx terminates TLS, redirects HTTP to the same name on HTTPS and serves prebuilt React assets. Each name has independent host-only cookies. Stay on one name while signed in. Only nginx connects to the Gunicorn Unix socket. nginx replaces client IP and scheme headers, and Flask trusts one proxy hop only in this environment.|
|Application|Gunicorn runs one threaded worker under an unprivileged service user. A 300 MiB limit and a single process bound memory and keep the login throttle consistent. nginx independently limits per-IP request rates. This is a classroom-scale deployment.|
|MySQL|Ubuntu MySQL 8.4 uses local sockets, 64 MiB InnoDB buffer pool and 20 maximum connections. MySQL root requires OS authentication. Application, Lab and race users have distinct grants. The public host excludes the test schema and account.|
|Persistence|12 GiB encrypted gp3 volume, including a 1 GiB swap file to absorb short peaks. systemd starts services at boot. Certbot renews the two-name certificate using the webroot and reloads nginx.|
|Limits|One server, one availability zone and one disk. Maintenance, failures, depleted credits or disk exhaustion can interrupt service. There is no redundant database, failover host, external uptime alert service or offsite backup.|

## Monthly estimate · 2026-12-28

Using 730 hours and no credits, discounts or free tier, the Mumbai AWS Price List API returned $0.0062/hour for Linux t3a.micro and $0.0912/GB-month for gp3. Compute is about $4.53, storage $1.09, one public IPv4 $3.65 and one standard hosted zone $0.50, totaling approximately **US$9.77/month** before tax, DNS queries, chargeable traffic and existing domain renewal. A stopped instance can still incur storage, allocated address and DNS charges. Rates can change. See [EC2](https://aws.amazon.com/ec2/pricing/on-demand/), [EBS](https://aws.amazon.com/ebs/pricing/), [IPv4](https://aws.amazon.com/vpc/pricing/) and [Route 53](https://aws.amazon.com/route53/pricing/).

## Build and rollout · 2026-12-28

The release includes only runtime files. Keep AWS and SSH credentials on the operator's computer. The server has no attached application IAM role. Neither the local MySQL data directory nor the Mac's .env belongs on the server.

1. On a **new dedicated Ubuntu 26.04 host only**, prepare public HTTP and HTTPS, restrict SSH to the operator's current IP during maintenance and verify the server key against EC2 console output. Require IMDSv2. Install the files in [deploy/aws](../deploy/aws/) under a private setup directory. Review the hardcoded domain and paths before reuse.
2. Run `sudo bash host.sh` there once. It configures swap, installs Ubuntu packages, limits MySQL and replaces the stock nginx site with an ACME webroot. It temporarily serves a maintenance response. Re-running bootstrap on a live server would take the site offline.
3. Confirm both public names resolve to the Elastic IP. Run `sudo bash tls.sh` after reviewing the Let's Encrypt subscriber agreement. This creates a certificate without an email contact. Check `systemctl list-timers certbot.timer` and `sudo certbot certificates`. See the [Certbot guide](https://eff-certbot.readthedocs.io/en/stable/using.html).
4. From the project root run `python deploy/aws/package.py /tmp/food-rescue-release.tgz` with a new output filename. Compare the local SHA-256 to the uploaded archive over host-key-verified SSH. Extract as root into a new directory under `/opt/food-rescue/releases/`. Never extract an untrusted archive. The static React bundle must already be built.
5. From that release directory run `sudo bash deploy/aws/activate.sh --first-install` **once** on empty schemas. A new secret file is created at `/etc/food-rescue/app.env` with mode 0600. Application passwords are independently generated. Move the root-only `/run/food-rescue-accounts` handoff via an encrypted channel into a private credential store, verify readability and remove the transient handoff before reboot. Never print it to logs.
6. For later code-only updates run `sudo bash deploy/aws/activate.sh` from the new release, omitting the initial install flag. Verify health and sign-in. For rollback run the same command in the last good release. It switches the symlink and reinstalls its pinned dependencies. The venv is shared. Dependency updates and schema migrations warrant a maintenance window and separate recovery plan. Database migrations are not automatic.
7. Restore web-only security group ingress after maintenance. Retain the operator key securely. The project ZIP excludes machine-specific tools, credentials and host identifiers.

## Operating checks and recovery

Use the public [database readiness endpoint](https://www.vikrota.com/healthz) and these commands on the instance. The HTTPS response should be 200 with a single status field. The status check reads a required table. It cannot verify every business procedure.

```bash
systemctl is-active nginx mysql food-rescue
systemctl is-enabled nginx mysql food-rescue
systemctl list-timers certbot.timer food-rescue-backup.timer
sudo journalctl -u food-rescue -n 40 --no-pager
sudo nginx -t
free -m
df -h /
sudo systemctl start food-rescue-backup.service
sudo ls -lh /var/backups/food-rescue/
```

The backup timer runs nightly at 02:15 India time. It writes the main database with stored routines, views and triggers to a root-only gzip file, with approximately seven days retained. The same UTC day uses a single filename. The isolated race data are disposable. These dumps help with accidental edits but share the primary volume. Terminating the instance deletes this disk. Save an independent copy and the matching secrets before replacing it. Restore a dump in isolation first. A dump includes schema selection, table recreation and data so never test a restore against the live database.

The initial classroom offers expire by design. An administrator can create more offers through the dashboard. Automatic reseeding would overwrite demonstration history. Use fictional details and a unique demo password. Change the initial administrator password after handoff using the account page.

## Optional infrastructure template · 2026-12-28

[instance.yaml](../deploy/aws/instance.yaml) describes a **new chargeable server** in an existing public VPC subnet. The earlier production rollout used the AWS CLI directly. This template has no ownership of the live instance or its DNS zone. Do not deploy it to update the current site.

For a separate environment, use CloudFormation in Mumbai with an existing VPC, a public subnet in that VPC, an operator key pair and, during setup only, a single operator IPv4 address without a suffix. Review the resolved Ubuntu image, change set, capacity and cost before creating resources. The template provisions a small EC2 host, a static IP, encrypted storage and security group rules. It has no database ingress. Complete the software installation above from the assembled source tree. Use a separately controlled hostname for a trial and adjust all domain settings in the source before requesting a certificate. No nameservers or DNS records change through this template.

After setup, clear the AdminIPv4 parameter to remove SSH access. Review each change set for instance replacement, including changes to the resolved Ubuntu image. The disk is deleted on instance termination. Back up all data before replacement or stack removal. This template does not provide an offsite backup.

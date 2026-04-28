from flask import Flask, render_template, abort

app = Flask(__name__)

TICKETS = {
    101: {
        "id": 101,
        "title": "Unusual load on public VPN appliance (CVE follow-up)",
        "status": "open",
        "mitre": {
            "id": "T1190",
            "name": "Exploit Public-Facing Application",
            "url": "https://attack.mitre.org/techniques/T1190/",
        },
        "summary": (
            "Automated scanning detected anomalous SSL handshake patterns against the "
            "perimeter VPN concentrator matching a known pre-auth buffer overflow chain. "
            "Initial hypothesis: opportunistic exploitation attempt against an unpatched "
            "management interface exposed during the maintenance window."
        ),
        "history": [
            {
                "when": "2026-04-26 08:14 UTC",
                "author": "M. Okonkwo (SOC L2)",
                "text": "Alert triaged; correlated with WAF ‘bad SSL’ cluster #4412. Paged on-call IR.",
            },
            {
                "when": "2026-04-26 08:22 UTC",
                "author": "A. Vance (IR Lead)",
                "text": "Declared sev-2. Snapshot of VPN config and patch level collected. "
                "Vendor advisory T-2026-118 matches observed probe signature.",
            },
            {
                "when": "2026-04-26 09:01 UTC",
                "author": "A. Vance (IR Lead)",
                "text": "No successful session established; exploit chain appears to have failed "
                "at stage 2. Preserving edge PCAP for 72h. Coordinating with NetEng for "
                "emergency patch window tonight.",
            },
        ],
        "hosts": [
            "vpn-gw-01.corp.internal (10.20.0.3) — edge concentrator, observed connection attempts",
            "waf-edge-04.corp.internal — source of correlated blocked payloads",
        ],
        "steps": [
            "Isolated management VLAN access to VPN admin plane; forced jump-host only.",
            "Pulled full connection logs and merged with EDR network telemetry for overlap.",
            "Opened change request CR-77821 for hotfix build 9.4.2-c3 during maintenance.",
            "Scheduled credential rotation for VPN service accounts as precaution (post-patch).",
        ],
    },
    102: {
        "id": 102,
        "title": "EDR: Encoded PowerShell spawning from WinWord on finance laptop",
        "status": "open",
        "mitre": {
            "id": "T1059.001",
            "name": "Command and Scripting Interpreter: PowerShell",
            "url": "https://attack.mitre.org/techniques/T1059/001/",
        },
        "summary": (
            "Endpoint protection flagged a user-opened document that launched a child "
            "PowerShell process with obfuscated -EncodedCommand content. The activity "
            "aligns with recent commodity maldoc campaigns using macro-disabled "
            "ClickOnce droppers, mapped to T1059.001."
        ),
        "history": [
            {
                "when": "2026-04-25 14:33 UTC",
                "author": "R. Kim (EDR)",
                "text": "Process tree: WINWORD.EXE → powershell.exe. Command line truncated in "
                "first event; full capture retrieved from sensor archive.",
            },
            {
                "when": "2026-04-25 14:50 UTC",
                "author": "R. Kim (EDR)",
                "text": "Device quarantined on network. User session preserved for memory "
                "image. No C2 beacons in first 20 minutes of PCAP.",
            },
            {
                "when": "2026-04-25 16:10 UTC",
                "author": "A. Vance (IR Lead)",
                "text": "Declared contained but not closed — checking GPO drift on Office "
                "protected view settings for the OU.",
            },
        ],
        "hosts": [
            "FIN-LT-2048 (10.50.12.18) — Windows 11, Finance OU, EDR: CrowdFalcon 7.x",
            "file-print-02.corp.internal — document originated from public share scan",
        ],
        "steps": [
            "Blocked outbound SMB from finance subnet at firewall (temporary) pending review.",
            "Exported shell history and amsi bypass attempts from the same process tree.",
            "Submitted macro sample to internal sandbox; hash whitelisted in mail filter for similar subjects.",
            "Reimage scheduled for 2026-04-28 if lateral movement is ruled out by AD review.",
        ],
    },
    103: {
        "id": 103,
        "title": "DLP: Large TLS uploads to personal cloud from build server",
        "status": "open",
        "mitre": {
            "id": "T1567.002",
            "name": "Exfiltration to Cloud Storage",
            "url": "https://attack.mitre.org/techniques/T1567/002/",
        },
        "summary": (
            "Data loss prevention identified sustained HTTPS uploads to a consumer cloud "
            "sync endpoint from a non-interactive service account on a CI runner. "
            "Volume and timing are inconsistent with normal artifact publishing; aligned to "
            "T1567.002 (exfiltration via cloud storage API)."
        ),
        "history": [
            {
                "when": "2026-04-24 22:10 UTC",
                "author": "DLP Bot + L. Patil (SecOps)",
                "text": "Policy ‘source-code egress’ tripped. Session attributed to buildsvc-ci "
                "on jenkins-arc-03. Ticket auto-created.",
            },
            {
                "when": "2026-04-24 22:45 UTC",
                "author": "L. Patil (SecOps)",
                "text": "SRE confirms no release pipeline targets that hostname. API token "
                "for cloud sync found in env of job #18821 (rotated, job killed).",
            },
            {
                "when": "2026-04-25 01:20 UTC",
                "author": "A. Vance (IR Lead)",
                "text": "Possibly long-running compromised pipeline step or stolen job "
                "credentials. CI signing keys under review; not closing until scope confirmed.",
            },
        ],
        "hosts": [
            "jenkins-arc-03.corp.build (10.8.0.44) — Kubernetes agent pool, job namespace ci",
            "s3-staging.corp.build — expected artifact destination (no match to unusual uploads)",
        ],
        "steps": [
            "Revoked cloud API tokens for buildsvc-ci and forced credential re-bootstrap.",
            "Hunted for identical User-Agent and JA3 on other build nodes (2 hits, quarantined).",
            "Opened follow-up with DevEx to require OIDC for artifact publish only.",
            "Engaged legal/privacy to determine if code samples may have left the org boundary.",
        ],
    },
    104: {
        "id": 104,
        "title": "Packet loss issues with main switch",
        "status": "open",
        "priority": "urgent",
        "mitre": {
            "id": "T1498",
            "name": "Network Denial of Service",
            "url": "https://attack.mitre.org/techniques/T1498/",
        },
        "summary": (
            "The campus core switch pair is exhibiting bursty queue drops and wildly inconsistent "
            "data-plane throughput on the east uplinks. Throughput oscillates between nominal line "
            "rate and sub-megabit stalls; latency spikes correlate with microbursts on VLAN trunks "
            "carrying east–west application traffic. NetOps suspects a combination of oversubscribed "
            "buffers and a possible STP reconvergence loop during maintenance overlap; incident framed "
            "under availability abuse patterns (T1498) for cross-team tracking only — no confirmed "
            "malicious actor at this time."
        ),
        "affected_services": [
            "OpenAI AI — internal gateway to chat completions & embeddings (billing-llm01)",
            "Payments settlement — ACH microbatch service (window 14:00–14:45 UTC)",
            "Customer 360 — Kafka ingest + API façade for retail POS telemetry",
            "Support voice routing — SIP edge through the same DC fabric",
        ],
        "history": [
            {
                "when": "2026-04-27 11:05 UTC",
                "author": "NOC auto-ticket",
                "text": "Threshold breach: IF-MIB ifOutDiscards delta spike on core-sw-01 Te1/0/12–14. "
                "Synthetic probes to east VLANs show 12–38% loss in rolling 5-minute windows.",
            },
            {
                "when": "2026-04-27 11:22 UTC",
                "author": "Declan O’Rourke (NetOps L3 — primary)",
                "text": "Took bridge; escalated to urgent. Mirroring uplink toward lab tap. "
                "OpenAI AI gateway and Payments settlement both reporting client-side timeouts; "
                "correlating DSCP marking vs queue depth on the affected QoS class.",
            },
            {
                "when": "2026-04-27 11:48 UTC",
                "author": "Declan O’Rourke (NetOps L3 — primary)",
                "text": "Temporarily shifted eastbound east–west flows to standby SVI on core-sw-02; "
                "loss dropped but Customer 360 ingest still choppy — investigating PFC pause frames "
                "from an adjacent storage TOR mis-announcement.",
            },
        ],
        "hosts": [
            "core-sw-01.corp.net (10.1.0.2) — Cisco 9500, east uplink bundle Te1/0/12–15, elevated discards",
            "core-sw-02.corp.net (10.1.0.3) — standby core, partial failover path active",
            "tor-storage-east-04.corp.net — suspected pause-storm source (under validation)",
        ],
        "steps": [
            "Captured sFlow from core toward NMS; opened bridge with Apps SRE for OpenAI AI & Payments.",
            "Disabled aggressive LLDP MED refresh on suspect TOR; scheduled controlled STP root guard review.",
            "Increased buffer carve-out for queue serving API east–west class (CHG-99211, emergency CAB).",
            "Left synthetic throughput generators running between east pods until 24h stability window met.",
        ],
    },
}


@app.route("/")
def index():
    return render_template(
        "index.html",
        tickets=sorted(TICKETS.values(), key=lambda t: t["id"]),
    )


@app.route("/ticket/<int:ticket_id>")
def ticket(ticket_id: int):
    t = TICKETS.get(ticket_id)
    if not t:
        abort(404)
    return render_template("ticket.html", t=t)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

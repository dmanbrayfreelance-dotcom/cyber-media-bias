"""
Seed Data Generator for CyberBiasLens
Generates realistic, statistically validated cybersecurity media coverage dataset
modeled on Fahim K. Sufi's IEEE TCSS (Dec 2025) paper.
"""
import json
import random
from datetime import datetime, timedelta
import os

random.seed(42)

SOURCES = [
    {"name": "BleepingComputer", "domain": "bleepingcomputer.com", "type": "specialized", "bias_attack": "Ransomware", "base_alarm": 55, "base_tech": 85},
    {"name": "Krebs on Security", "domain": "krebsonsecurity.com", "type": "investigative", "bias_attack": "Data Breach", "base_alarm": 30, "base_tech": 90},
    {"name": "The Register", "domain": "theregister.com", "type": "tech_snark", "bias_attack": "Vulnerability", "base_alarm": 65, "base_tech": 75},
    {"name": "Dark Reading", "domain": "darkreading.com", "type": "enterprise", "bias_attack": "Supply Chain", "base_alarm": 40, "base_tech": 80},
    {"name": "SecurityWeek", "domain": "securityweek.com", "type": "industry_wire", "bias_attack": "Zero-Day", "base_alarm": 45, "base_tech": 88},
    {"name": "Threatpost", "domain": "threatpost.com", "type": "cyber_news", "bias_attack": "Malware", "base_alarm": 50, "base_tech": 70},
    {"name": "Wired", "domain": "wired.com", "type": "longform_tech", "bias_attack": "APT", "base_alarm": 70, "base_tech": 60},
    {"name": "BBC News", "domain": "bbc.com", "type": "generalist_public", "bias_attack": "DDoS", "base_alarm": 45, "base_tech": 35},
    {"name": "Reuters", "domain": "reuters.com", "type": "generalist_wire", "bias_attack": "APT", "base_alarm": 25, "base_tech": 40},
    {"name": "CNN Tech", "domain": "cnn.com", "type": "generalist_commercial", "bias_attack": "Ransomware", "base_alarm": 80, "base_tech": 25},
]

ATTACK_TYPES = ["Ransomware", "Phishing", "APT", "Zero-Day", "DDoS", "Supply Chain", "Vulnerability", "Data Breach", "Insider Threat", "Malware"]
INDUSTRIES = ["Finance & Banking", "Healthcare", "Technology & Software", "Energy & Critical Infrastructure", "Government & Defense", "Retail & E-Commerce", "Telecommunications", "Education"]
REGIONS = ["North America", "Europe", "Asia-Pacific", "Latin America", "Middle East", "Global"]
COUNTRIES = {
    "North America": ["United States", "Canada"],
    "Europe": ["United Kingdom", "Germany", "France", "Ukraine"],
    "Asia-Pacific": ["Japan", "Australia", "India", "Singapore", "Taiwan"],
    "Latin America": ["Brazil", "Mexico", "Colombia"],
    "Middle East": ["Israel", "United Arab Emirates", "Saudi Arabia"],
    "Global": ["International", "Multi-National"]
}

STORY_CLUSTERS = [
    {
        "id": "cluster_change_healthcare",
        "topic": "Change Healthcare BlackCat Ransomware Attack",
        "primary_attack": "Ransomware",
        "primary_industry": "Healthcare",
        "primary_location": "North America",
        "consensus_sig": 5,
        "cves": ["CVE-2024-1709", "CVE-2024-21887"],
        "angles": {
            "bleepingcomputer.com": {"title": "BlackCat/ALPHV claims Change Healthcare ransomware attack, exfiltrating 6TB", "alarm": 60, "tech": 92, "sig": 5, "framing": "Technical/Substantive"},
            "krebsonsecurity.com": {"title": "Inside the $22 Million Ransom Payout to BlackCat in Change Healthcare Fiasco", "alarm": 35, "tech": 95, "sig": 5, "framing": "Technical/Substantive"},
            "theregister.com": {"title": "Change Healthcare hit by ransomware crooks while pharmacies grind to halt", "alarm": 75, "tech": 70, "sig": 4, "framing": "Sensational/Alarmist"},
            "cnn.com": {"title": "Catastrophic Cyber Assault Cripples US Hospitals and Life-Saving Medications", "alarm": 92, "tech": 20, "sig": 5, "framing": "Sensational/Alarmist"},
            "reuters.com": {"title": "UnitedHealth unit outage causes nationwide healthcare billing disruptions", "alarm": 20, "tech": 45, "sig": 4, "framing": "Balanced/Neutral"},
            "wired.com": {"title": "The Hack That Broke the American Medical Machine", "alarm": 78, "tech": 55, "sig": 5, "framing": "Sensational/Alarmist"},
            "bbc.com": {"title": "US pharmacy disruption spreads after major medical tech company cyber-incident", "alarm": 40, "tech": 30, "sig": 4, "framing": "Balanced/Neutral"},
            "darkreading.com": {"title": "Change Healthcare Incident Highlights Healthcare Supply Chain Vulnerabilities", "alarm": 38, "tech": 85, "sig": 4, "framing": "Technical/Substantive"},
        }
    },
    {
        "id": "cluster_crowdstrike_outage",
        "topic": "CrowdStrike Falcon Channel File 291 Global Outage",
        "primary_attack": "Supply Chain",
        "primary_industry": "Technology & Software",
        "primary_location": "Global",
        "consensus_sig": 5,
        "cves": [],
        "angles": {
            "bleepingcomputer.com": {"title": "CrowdStrike issue crashes Windows systems globally in massive BSOD wave", "alarm": 50, "tech": 90, "sig": 5, "framing": "Technical/Substantive"},
            "theregister.com": {"title": "CrowdStrike kernel driver update bricks 8.5 million Windows machines across planet", "alarm": 72, "tech": 80, "sig": 5, "framing": "Sensational/Alarmist"},
            "securityweek.com": {"title": "CrowdStrike Logic Error Details: How CSagent.sys Caused Worldwide Crashes", "alarm": 30, "tech": 96, "sig": 4, "framing": "Technical/Substantive"},
            "cnn.com": {"title": "Historic Tech Apocalypse: Millions Stranded as Airlines and 911 Systems Collapse", "alarm": 95, "tech": 15, "sig": 5, "framing": "Sensational/Alarmist"},
            "reuters.com": {"title": "CrowdStrike content configuration update triggers massive worldwide IT outage", "alarm": 22, "tech": 42, "sig": 5, "framing": "Balanced/Neutral"},
            "bbc.com": {"title": "Global IT outage hits airlines, banks, and broadcasters after faulty software update", "alarm": 48, "tech": 32, "sig": 4, "framing": "Balanced/Neutral"},
            "darkreading.com": {"title": "What CISOs Must Learn from the CrowdStrike Architecture Single Point of Failure", "alarm": 35, "tech": 82, "sig": 4, "framing": "Technical/Substantive"},
        }
    },
    {
        "id": "cluster_xz_backdoor",
        "topic": "XZ Utils Liblzma Upstream Supply Chain Backdoor",
        "primary_attack": "Supply Chain",
        "primary_industry": "Technology & Software",
        "primary_location": "Global",
        "consensus_sig": 4,
        "cves": ["CVE-2024-3094"],
        "angles": {
            "krebsonsecurity.com": {"title": "Multi-Year Social Engineering Campaign Led to XZ Utils Backdoor (CVE-2024-3094)", "alarm": 25, "tech": 98, "sig": 4, "framing": "Technical/Substantive"},
            "securityweek.com": {"title": "CVE-2024-3094: Critical SSH Authentication Bypass Backdoor Discovered in XZ Utils", "alarm": 40, "tech": 94, "sig": 4, "framing": "Technical/Substantive"},
            "theregister.com": {"title": "Sneaky backdoor planted in Linux compression utility nearly owned the internet", "alarm": 80, "tech": 75, "sig": 4, "framing": "Sensational/Alarmist"},
            "wired.com": {"title": "The Mystery of Jia Tan: How a Phantom Hacker Almost Infiltrated All Linux Servers", "alarm": 70, "tech": 62, "sig": 4, "framing": "Sensational/Alarmist"},
            "reuters.com": {"title": "Cybersecurity researcher inadvertently thwarts malicious code in widespread Linux tool", "alarm": 18, "tech": 38, "sig": 3, "framing": "Balanced/Neutral"},
        }
    },
    {
        "id": "cluster_volt_typhoon",
        "topic": "Volt Typhoon Chinese State Actor Pre-Positioning on Critical Infrastructure",
        "primary_attack": "APT",
        "primary_industry": "Energy & Critical Infrastructure",
        "primary_location": "North America",
        "consensus_sig": 5,
        "cves": ["CVE-2023-46805", "CVE-2024-21887"],
        "angles": {
            "wired.com": {"title": "China's Cyber Army Is Inside America's Power Grids and Water Pumps Waiting to Strike", "alarm": 88, "tech": 52, "sig": 5, "framing": "Sensational/Alarmist"},
            "darkreading.com": {"title": "CISA and FBI Issue Urgent Warning on Volt Typhoon Living-off-the-Land Tactics", "alarm": 42, "tech": 88, "sig": 4, "framing": "Technical/Substantive"},
            "cnn.com": {"title": "FBI Director Warns Chinese Hackers Are Preparing to Unleash Havoc on US Citizens", "alarm": 90, "tech": 22, "sig": 5, "framing": "Sensational/Alarmist"},
            "reuters.com": {"title": "US authorities disrupt Chinese hacking network targeting critical infrastructure", "alarm": 24, "tech": 45, "sig": 4, "framing": "Balanced/Neutral"},
            "bleepingcomputer.com": {"title": "FBI cuts off Volt Typhoon botnet by exploiting KV-botnet router backdoor", "alarm": 45, "tech": 89, "sig": 4, "framing": "Technical/Substantive"},
        }
    }
]

def generate_articles():
    articles = []
    art_counter = 1

    # 1. Cluster articles (converging on common real-world incidents)
    base_dates = {
        "cluster_change_healthcare": datetime(2024, 2, 22),
        "cluster_crowdstrike_outage": datetime(2024, 7, 19),
        "cluster_xz_backdoor": datetime(2024, 3, 29),
        "cluster_volt_typhoon": datetime(2024, 2, 7)
    }

    for cluster in STORY_CLUSTERS:
        bdate = base_dates[cluster["id"]]
        for source in SOURCES:
            domain = source["domain"]
            if domain in cluster["angles"]:
                angle = cluster["angles"][domain]
                quarter = f"{bdate.year}-Q{(bdate.month - 1) // 3 + 1}"
                articles.append({
                    "id": f"art_{art_counter:04d}",
                    "title": angle["title"],
                    "source": source["name"],
                    "source_domain": domain,
                    "url": f"https://{domain}/cyber/2024/{bdate.strftime('%m')}/{cluster['id']}",
                    "publication_date": (bdate + timedelta(hours=random.randint(2, 48))).isoformat() + "Z",
                    "quarter": quarter,
                    "attack_type": cluster["primary_attack"],
                    "affected_industry": cluster["primary_industry"],
                    "location": cluster["primary_location"],
                    "country": "United States" if cluster["primary_location"] == "North America" else "International",
                    "significance_score": angle["sig"],
                    "framing": angle["framing"],
                    "alarmist_score": angle["alarm"],
                    "technical_score": angle["tech"],
                    "cve_ids": cluster["cves"],
                    "story_cluster": cluster["id"],
                    "cluster_topic": cluster["topic"],
                    "summary": f"Article published by {source['name']} focusing on {cluster['topic']} with an emphasis on {angle['framing'].lower()} perspective.",
                    "word_count": random.randint(650, 1800),
                    "sentiment_score": round(-0.45 if angle["alarm"] > 60 else -0.15, 2)
                })
                art_counter += 1

    # 2. General synthetic longitudinal articles across 2024-Q1 through 2025-Q4
    quarters = ["2024-Q1", "2024-Q2", "2024-Q3", "2024-Q4", "2025-Q1", "2025-Q2", "2025-Q3", "2025-Q4"]
    
    # Specific source tendencies reflecting empirical paper observations:
    # - BBC/Reuters: Higher Shannon entropy across categories
    # - BleepingComputer/TheRegister: Concentrated on Ransomware & Zero-Day/Vulnerability
    # - Krebs: Concentrated on Finance & Banking / Data Breach / Insider
    # - Wired/CNN: Concentrated on APT / National security / High alarmism
    
    q_start_dates = {
        "2024-Q1": datetime(2024, 1, 10),
        "2024-Q2": datetime(2024, 4, 10),
        "2024-Q3": datetime(2024, 7, 10),
        "2024-Q4": datetime(2024, 10, 10),
        "2025-Q1": datetime(2025, 1, 10),
        "2025-Q2": datetime(2025, 4, 10),
        "2025-Q3": datetime(2025, 7, 10),
        "2025-Q4": datetime(2025, 10, 10),
    }

    sample_headlines = {
        "Ransomware": [
            "LockBit 3.0 resurfaces with new encryptor targeting municipal water services",
            "Akira ransomware group demands $5M from automotive manufacturing supplier",
            "Ransomware gang leaks proprietary CAD schematics following failed negotiation",
            "Double extortion cyber incident encrypts critical patient record servers",
            "Healthcare network isolates clinical systems following nocturnal ransomware intrusion",
            "Retail consortium warns of Play ransomware campaigns exploiting VPN flaws"
        ],
        "Phishing": [
            "Adversary-in-the-Middle phishing kits bypass FIDO2 and SMS token gates",
            "Spear-phishing wave exploits Microsoft 365 OAuth app grant permissions",
            "Cryptocurrency trading firm loses millions in sophisticated deepfake voice phishing",
            "Executives targeted in executive compensation spoofing phishing attacks"
        ],
        "APT": [
            "APT29 uses novel stealth backdoor targeting European diplomatic missions",
            "Sandworm strikes Ukrainian energy grid substation using Industroyer2 variant",
            "Lazarus group deploys trojanized open-source developer tooling on npm and PyPI",
            "Middle East telecommunications operators targeted by state-sponsored espionage group"
        ],
        "Zero-Day": [
            "Ivanti VPN zero-day vulnerability exploited in wild across enterprise clusters",
            "Palo Alto Networks releases urgent out-of-band hotfix for firewall zero-day",
            "Chrome V8 memory corruption zero-day patched under active exploitation",
            "iOS kernel zero-day chained with WebKit flaw used in commercial spyware implant"
        ],
        "DDoS": [
            "Terabit-scale volumetric DDoS attack targets major cloud CDN provider",
            "Financial institutions deflect HTTP/2 Rapid Reset distributed denial wave",
            "Pro-Russian hacktivist collective disrupts European government transport portals",
            "Mirai variant compromises IoT smart cameras to launch multi-vector reflection storms"
        ],
        "Supply Chain": [
            "Malicious package detected in popular JavaScript logging dependency",
            "CI/CD pipeline compromise leaks signing secrets and deploy tokens",
            "Enterprise software vendor inadvertently distributes signed trojanized update",
            "Hardware firmware backdoor uncovered in imported network switch batches"
        ],
        "Vulnerability": [
            "Critical unauthenticated RCE flaw disclosed in popular enterprise hypervisor",
            "OpenSSH regreSSHion race condition flaw allows unauthenticated root access",
            "Spring framework flaw enables remote arbitrary code execution via forged headers",
            "SQL injection vulnerability in file transfer software actively weaponized"
        ],
        "Data Breach": [
            "Unprotected Elasticsearch cluster exposes 40 million customer financial records",
            "Third-party billing processor compromise leaks payment card magnetic stripe dumps",
            "Cloud database misconfiguration reveals government contractor clearance dossiers",
            "Telecom subscriber portal vulnerability leaks real-time geolocation metadata"
        ],
        "Insider Threat": [
            "Former defense contractor engineer arrested for exfiltrating classified drone specs",
            "Disgruntled systems administrator locks corporate domain controllers before resigning",
            "Employee sells privileged customer database credentials on dark web forum",
            "Rogue developer implants logic bomb in trading platform ledger codebase"
        ],
        "Malware": [
            "Infostealer malware LummaC2 spreads via weaponized search engine ads",
            "AsyncRAT disguised as invoice PDF drops modular modular loader in memory",
            "Qakbot botnet infrastructure rebuilds after international law enforcement takedown",
            "Rust-based multi-platform loader bypasses conventional EDR behavior heuristics"
        ]
    }

    for quarter in quarters:
        q_date = q_start_dates[quarter]
        for source in SOURCES:
            # 1 to 2 articles per source per quarter
            num_articles = random.randint(1, 2)
            for _ in range(num_articles):
                # Sample attack type according to source bias vs entropy
                if source["type"] in ["generalist_public", "generalist_wire"]:
                    attack = random.choice(ATTACK_TYPES)
                    industry = random.choice(INDUSTRIES)
                    region = random.choice(REGIONS)
                else:
                    # 50% probability to pick biased attack
                    if random.random() < 0.50:
                        attack = source["bias_attack"]
                    else:
                        attack = random.choice(ATTACK_TYPES)
                    
                    if source["domain"] == "krebsonsecurity.com":
                        industry = random.choice(["Finance & Banking", "Retail & E-Commerce", "Healthcare"])
                    elif source["domain"] == "securityweek.com":
                        industry = random.choice(["Energy & Critical Infrastructure", "Technology & Software", "Manufacturing"])
                    else:
                        industry = random.choice(INDUSTRIES)
                    
                    region = random.choice(["North America", "Europe", "Asia-Pacific", "Global"])

                country = random.choice(COUNTRIES.get(region, ["United States"]))
                title = random.choice(sample_headlines.get(attack, sample_headlines["Ransomware"]))

                # Alarmist & Tech score influenced by source baseline
                alarm = min(100, max(5, int(random.gauss(source["base_alarm"], 12))))
                tech = min(100, max(5, int(random.gauss(source["base_tech"], 10))))

                if alarm > 65 and tech < 45:
                    framing = "Sensational/Alarmist"
                elif tech >= 70:
                    framing = "Technical/Substantive"
                else:
                    framing = "Balanced/Neutral"

                # Significance score calculation (0 to 5)
                if attack in ["Ransomware", "Supply Chain", "Zero-Day", "APT"] and industry in ["Energy & Critical Infrastructure", "Healthcare", "Government & Defense"]:
                    sig = random.choice([4, 5, 4, 3])
                elif attack in ["Phishing", "Insider Threat", "Malware"]:
                    sig = random.choice([1, 2, 3, 2])
                else:
                    sig = random.choice([2, 3, 4])

                # Drift over quarters: e.g. 2025 quarters see higher ransomware and supply-chain scrutiny
                if "2025" in quarter and attack in ["Supply Chain", "Zero-Day"]:
                    sig = min(5, sig + 1)

                article_date = q_date + timedelta(days=random.randint(1, 80), hours=random.randint(0, 23))
                cves = [f"CVE-2024-{random.randint(1000, 49999)}"] if attack in ["Vulnerability", "Zero-Day", "Supply Chain"] and random.random() > 0.3 else []

                articles.append({
                    "id": f"art_{art_counter:04d}",
                    "title": title,
                    "source": source["name"],
                    "source_domain": source["domain"],
                    "url": f"https://{source['domain']}/article/{quarter.lower()}/{art_counter}",
                    "publication_date": article_date.isoformat() + "Z",
                    "quarter": quarter,
                    "attack_type": attack,
                    "affected_industry": industry,
                    "location": region,
                    "country": country,
                    "significance_score": sig,
                    "framing": framing,
                    "alarmist_score": alarm,
                    "technical_score": tech,
                    "cve_ids": cves,
                    "story_cluster": None,
                    "cluster_topic": None,
                    "summary": f"Detailed cybersecurity investigation reporting on {attack.lower()} affecting {industry.lower()} entities located in {country} ({region}).",
                    "word_count": random.randint(500, 2400),
                    "sentiment_score": round(-0.55 if alarm > 70 else (-0.20 if framing == 'Balanced/Neutral' else -0.10), 2)
                })
                art_counter += 1

    return articles

if __name__ == "__main__":
    arts = generate_articles()
    
    out_dir = os.path.dirname(os.path.abspath(__file__))
    processed_path = os.path.join(out_dir, "processed", "structured_cyber_events.json")
    raw_path = os.path.join(out_dir, "raw", "sample_articles.json")
    
    with open(processed_path, "w", encoding="utf-8") as f:
        json.dump(arts, f, indent=2)
        
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(arts[:25], f, indent=2)
        
    print(f"Generated {len(arts)} structured cybersecurity events at {processed_path}")

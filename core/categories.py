"""Single source of truth for Katoolin's tools and categories."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Tool:
    """A tool that Katoolin knows how to install or locate.

    kind is one of:
      * apt  - install ``package`` with apt-get
      * git  - clone ``url`` into the tools directory (never executes remote code)
      * info - print ``note`` with manual instructions
    """

    name: str
    package: str = ""
    url: str = ""
    note: str = ""
    kind: str = "apt"

    @property
    def identifier(self) -> str:
        return (self.package or self.name).casefold()

    @property
    def installable(self) -> bool:
        return self.kind in {"apt", "git"}


def apt(name: str, display: str | None = None) -> Tool:
    return Tool(display or name, package=name)


def git(name: str, url: str, note: str = "") -> Tool:
    return Tool(name, url=url, note=note, kind="git")


def info(name: str, note: str) -> Tool:
    return Tool(name, note=note, kind="info")


CATEGORIES: dict[str, list[Tool]] = {
    "information_gathering": [
        apt("acccheck"), apt("ace-voip"), apt("amap"), apt("automater"), apt("braa"),
        apt("casefile"), apt("cdpsnarf"), apt("cisco-torch"), apt("cookie-cadger"),
        apt("copy-router-config"), apt("dmitry"), apt("dnmap"), apt("dnsenum"),
        apt("dnsmap"), apt("dnsrecon"), apt("dnstracer"), apt("dnswalk"),
        apt("dotdotpwn"), apt("enum4linux"), apt("enumiax"), apt("fierce"),
        apt("firewalk"), apt("fragroute"), apt("fragrouter"), apt("ghost-phisher"),
        apt("golismero"), apt("goofile"), apt("xplico"), apt("hping3"), apt("intrace"),
        apt("ismtp"), apt("lbd"), apt("maltego-teeth"), apt("masscan"),
        apt("metagoofil"), apt("miranda"), apt("nbtscan-unixwiz"), apt("nmap"),
        apt("p0f"), apt("parsero"), apt("recon-ng"), apt("set"),
        apt("smtp-user-enum"), apt("snmpcheck"), apt("sslcaudit"), apt("sslsplit"),
        apt("sslstrip"), apt("sslyze"), apt("thc-ipv6"), apt("theharvester"),
        apt("tlssled"), apt("twofi"), apt("urlcrazy"), apt("wireshark"), apt("wol-e"),
        info(
            "bing-ip2hosts",
            "Descarga manual: https://www.morningstarsecurity.com/downloads/",
        ),
    ],
    "vulnerability_analysis": [
        apt("bbqsql"), apt("bed"), apt("cisco-auditing-tool"),
        apt("cisco-global-exploiter"), apt("cisco-ocs"), apt("cisco-torch"),
        apt("copy-router-config"), apt("doona"), apt("dotdotpwn"),
        apt("greenbone-security-assistant"), apt("hexorbase"), apt("jsql"),
        apt("lynis"), apt("nmap"), apt("ohrwurm"), apt("openvas-administrator"),
        apt("openvas-cli"), apt("openvas-manager"), apt("openvas-scanner"),
        apt("oscanner"), apt("powerfuzzer"), apt("sfuzz"), apt("sidguesser"),
        apt("siparmyknife"), apt("sqlmap"), apt("sqlninja"), apt("sqlsus"),
        apt("thc-ipv6"), apt("tnscmd10g"), apt("unix-privesc-check"), apt("yersinia"),
        git("commix", "https://github.com/commixproject/commix.git"),
        info("gsd", "Sustituido por el paquete greenbone-security-assistant."),
        info("inguma", "Descarga manual: http://inguma.sourceforge.net"),
    ],
    "wireless_attacks": [
        apt("aircrack-ng"), apt("asleap"), apt("bluelog"), apt("blueranger"),
        apt("bluesnarfer"), apt("bully"), apt("cowpatty"), apt("crackle"),
        apt("eapmd5pass"), apt("fern-wifi-cracker"), apt("ghost-phisher"),
        apt("giskismet"), apt("gqrx"), apt("hostapd-wpe"), apt("kalibrate-rtl"),
        apt("killerbee"), apt("kismet"), apt("mdk3"), apt("mfcuk"), apt("mfoc"),
        apt("mfterm"), apt("multimon-ng"), apt("pixiewps"), apt("reaver"),
        apt("redfang"), apt("rtlsdr-scanner"), apt("spooftooph"), apt("wifi-honey"),
        apt("wifiphisher"), apt("wifitap"), apt("wifite"),
    ],
    "web_applications": [
        apt("apache-users"), apt("arachni"), apt("bbqsql"), apt("blindelephant"),
        apt("burpsuite"), apt("cutycapt"), apt("davtest"), apt("deblaze"), apt("dirb"),
        apt("dirbuster"), apt("fimap"), apt("funkload"), apt("gobuster"),
        apt("grabber"), apt("jboss-autopwn"), apt("joomscan"), apt("jsql"),
        apt("maltego-teeth"), apt("padbuster"), apt("paros"), apt("parsero"),
        apt("plecost"), apt("powerfuzzer"), apt("proxystrike"), apt("recon-ng"),
        apt("skipfish"), apt("sqlmap"), apt("sqlninja"), apt("sqlsus"),
        apt("ua-tester"), apt("uniscan"), apt("vega"), apt("w3af"),
        apt("webscarab"), apt("websploit"), apt("wfuzz"), apt("wpscan"),
        apt("xsser"), apt("zaproxy"),
    ],
    "sniffing_spoofing": [
        apt("burpsuite"), apt("dnschef"), apt("fiked"), apt("hamster-sidejack"),
        apt("hexinject"), apt("iaxflood"), apt("inviteflood"), apt("ismtp"),
        apt("isr-evilgrade"), apt("mitmproxy"), apt("ohrwurm"), apt("protos-sip"),
        apt("rebind"), apt("responder"), apt("rtpbreak"), apt("rtpinsertsound"),
        apt("rtpmixsound"), apt("sctpscan"), apt("siparmyknife"), apt("sipp"),
        apt("sipvicious"), apt("sniffjoke"), apt("sslsplit"), apt("sslstrip"),
        apt("thc-ipv6"), apt("voiphopper"), apt("webscarab"), apt("wifi-honey"),
        apt("wireshark"), apt("xspy"), apt("yersinia"), apt("zaproxy"),
    ],
    "maintaining_access": [
        apt("cryptcat"), apt("cymothoa"), apt("dbd"), apt("dns2tcp"),
        apt("http-tunnel"), apt("httptunnel"), apt("intersect"), apt("nishang"),
        apt("polenum"), apt("powersploit"), apt("pwnat"), apt("ridenum"), apt("sbd"),
        apt("u3-pwn"), apt("webshells"), apt("weevely"), apt("winexe"),
    ],
    "reporting_tools": [
        apt("casefile"), apt("cutycapt"), apt("dos2unix"), apt("dradis"),
        apt("keepnote"), apt("magictree"), apt("metagoofil"), apt("nipper-ng"),
        apt("pipal"),
    ],
    "exploitation_tools": [
        apt("armitage"), apt("backdoor-factory"), apt("beef-xss"),
        apt("cisco-auditing-tool"), apt("cisco-global-exploiter"), apt("cisco-ocs"),
        apt("cisco-torch"), apt("crackle"), apt("exploitdb"), apt("jboss-autopwn"),
        apt("maltego-teeth"), apt("set"), apt("shellnoob"), apt("sqlmap"),
        apt("thc-ipv6"), apt("yersinia"),
        git(
            "linux-exploit-suggester",
            "https://github.com/mzet-/linux-exploit-suggester.git",
        ),
    ],
    "forensics_tools": [
        apt("binwalk"), apt("bulk-extractor"), apt("chntpw"), apt("cuckoo"),
        apt("dc3dd"), apt("ddrescue"), apt("python-distorm3"), apt("dumpzilla"),
        apt("volatility"), apt("xplico"), apt("foremost"), apt("galleta"),
        apt("guymager"), apt("iphone-backup-analyzer"), apt("p0f"),
        apt("pdf-parser"), apt("pdfid"), apt("pdgmail"), apt("peepdf"),
        apt("extundelete"),
    ],
    "stress_testing": [
        apt("dhcpig"), apt("funkload"), apt("iaxflood"), apt("inviteflood"),
        apt("ipv6-toolkit"), apt("mdk3"), apt("reaver"), apt("rtpflood"),
        apt("slowhttptest"), apt("t50"), apt("termineter"), apt("thc-ipv6"),
        apt("thc-ssl-dos"),
    ],
    "password_attacks": [
        apt("acccheck"), apt("burpsuite"), apt("cewl"), apt("chntpw"),
        apt("cisco-auditing-tool"), apt("cmospwd"), apt("creddump"), apt("crunch"),
        apt("findmyhash"), apt("gpp-decrypt"), apt("hash-identifier"),
        apt("hexorbase"), apt("hydra"), apt("john"), apt("johnny"), apt("keimpx"),
        apt("maltego-teeth"), apt("maskprocessor"), apt("multiforcer"),
        apt("ncrack"), apt("oclgausscrack"), apt("pack"), apt("patator"),
        apt("polenum"), apt("rainbowcrack"), apt("rcracki-mt"), apt("rsmangler"),
        apt("statsprocessor"), apt("thc-pptp-bruter"), apt("truecrack"),
        apt("webscarab"), apt("wordlists"), apt("zaproxy"),
        info(
            "dbpwaudit",
            "Descarga manual: http://www.cqure.net/wp/tools/database/dbpwaudit/",
        ),
        info("phrasendrescher", "Descarga manual: http://www.leidecker.info/projects/"),
    ],
    "reverse_engineering": [
        apt("apktool"), apt("dex2jar"), apt("python-distorm3"), apt("edb-debugger"),
        apt("jad"), apt("javasnoop"), apt("smali"), apt("valgrind"), apt("yara"),
    ],
    "hardware_hacking": [
        apt("android-sdk"), apt("apktool"), apt("arduino"), apt("dex2jar"),
        info("sakis3g", "Descarga manual: https://www.sakis3g.org/"), apt("smali"),
    ],
    "extra": [
        apt("kali-linux"), apt("kali-linux-full"), apt("kali-linux-all"),
        apt("kali-linux-top10"), apt("kali-linux-forensic"), apt("kali-linux-gpu"),
        apt("kali-linux-pwtools"), apt("kali-linux-rfid"), apt("kali-linux-sdr"),
        apt("kali-linux-voip"), apt("kali-linux-web"), apt("kali-linux-wireless"),
        apt("squid3"),
        git("wifresti", "https://github.com/LionSec/wifresti.git"),
    ],
}


CATEGORY_ORDER: tuple[str, ...] = tuple(CATEGORIES)


def title(category: str) -> str:
    """Return a human friendly category name."""
    return category.replace("_", " ").title()


def all_tools() -> Iterable[tuple[str, Tool]]:
    """Yield ``(category, tool)`` for every registered tool."""
    for category, tools in CATEGORIES.items():
        for tool in tools:
            yield category, tool


def find_tools(query: str) -> list[tuple[str, Tool]]:
    """Find tools by exact package/name first, then by substring."""
    needle = query.casefold().strip()
    matches = [
        (category, tool)
        for category, tool in all_tools()
        if tool.identifier == needle or tool.name.casefold() == needle
    ]
    if matches:
        return matches
    return [
        (category, tool)
        for category, tool in all_tools()
        if needle in tool.identifier or needle in tool.name.casefold()
    ]


def get_category(value: str) -> str | None:
    """Resolve a category by number (1-based) or slug."""
    candidate = value.strip()
    if candidate.isdigit():
        index = int(candidate) - 1
        if 0 <= index < len(CATEGORY_ORDER):
            return CATEGORY_ORDER[index]
        return None
    candidate = candidate.casefold().replace(" ", "_")
    for category in CATEGORY_ORDER:
        if category == candidate:
            return category
    return None

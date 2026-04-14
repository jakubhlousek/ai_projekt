from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import requests, random, os, redis, json

app = FastAPI()

# Připojení k Redis databázi
try:
    r = redis.Redis(host=os.getenv("REDIS_HOST", "db"), port=6379, db=0, decode_responses=True)
except:
    r = None

class Data(BaseModel):
    otazka: str; odpoved: str; spravna: str

OTAZKY = [
    {"otazka": "Jakým příkazem vypíšeš obsah aktuální složky?", "moznosti": ["cd", "pwd", "ls", "rm"], "spravna": "ls"},
    {"otazka": "Jak změníš aktuální složku o jednu úroveň výš?", "moznosti": ["cd /", "cd ..", "cd ~", "cd -"], "spravna": "cd .."},
    {"otazka": "Jak zjistíš svou aktuální cestu v systému?", "moznosti": ["path", "pwd", "dir", "where"], "spravna": "pwd"},
    {"otazka": "Kterým příkazem vytvoříš novou složku?", "moznosti": ["mkdir", "newdir", "md", "create"], "spravna": "mkdir"},
    {"otazka": "Kterým příkazem zkopíruješ soubor?", "moznosti": ["mv", "copy", "cp", "dup"], "spravna": "cp"},
    {"otazka": "Jakým příkazem přesuneš nebo přejmenuješ soubor?", "moznosti": ["mv", "move", "ren", "cp"], "spravna": "mv"},
    {"otazka": "Jakým příkazem trvale smažeš soubor?", "moznosti": ["del", "remove", "rm", "erase"], "spravna": "rm"},
    {"otazka": "Jak smažeš složku i s jejím obsahem?", "moznosti": ["rm -r", "rmdir", "del -s", "remove"], "spravna": "rm -r"},
    {"otazka": "Jak spustíš příkaz s právy administrátora?", "moznosti": ["root", "admin", "sudo", "su"], "spravna": "sudo"},
    {"otazka": "Jakým příkazem změníš přístupová práva (např. 755)?", "moznosti": ["chown", "chmod", "rights", "attrib"], "spravna": "chmod"},
    {"otazka": "Jakým příkazem změníš vlastníka souboru?", "moznosti": ["chmod", "chown", "useradd", "usermod"], "spravna": "chown"},
    {"otazka": "Kterým příkazem nainstaluješ balíček v Ubuntu?", "moznosti": ["apt install", "get", "yum", "pkg"], "spravna": "apt install"},
    {"otazka": "Jak zaktualizuješ seznam balíčků?", "moznosti": ["apt update", "apt upgrade", "apt fetch", "apt list"], "spravna": "apt update"},
    {"otazka": "Jak vyčistíš obrazovku terminálu?", "moznosti": ["cls", "wipe", "clean", "clear"], "spravna": "clear"},
    {"otazka": "Jak stáhneš soubor z webu přes terminál?", "moznosti": ["wget", "download", "get", "fetch"], "spravna": "wget"},
    {"otazka": "Kterým příkazem vyhledáš text v souboru?", "moznosti": ["find", "search", "grep", "match"], "spravna": "grep"},
    {"otazka": "Jak zjistíš běžící procesy v reálném čase?", "moznosti": ["top", "taskmgr", "ps", "proc"], "spravna": "top"},
    {"otazka": "Jak ukončíš proces podle jeho PID?", "moznosti": ["stop", "end", "kill", "terminate"], "spravna": "kill"},
    {"otazka": "Jak zjistíš svou IP adresu?", "moznosti": ["ip a", "netstat", "ifconfig", "route"], "spravna": "ip a"},
    {"otazka": "Jak ověříš spojení s jiným serverem?", "moznosti": ["netstat", "ping", "test", "connect"], "spravna": "ping"},
    {"otazka": "Jak zjistíš volné místo na disku?", "moznosti": ["du", "df -h", "disk", "storage"], "spravna": "df -h"},
    {"otazka": "Jak zjistíš využití RAM?", "moznosti": ["ram", "memory", "free -m", "sysinfo"], "spravna": "free -m"},
    {"otazka": "Kterým příkazem vytvoříš prázdný soubor?", "moznosti": ["touch", "create", "new", "mkdir"], "spravna": "touch"},
    {"otazka": "Jak si zobrazíš manuál k příkazu?", "moznosti": ["help", "info", "man", "guide"], "spravna": "man"},
    {"otazka": "Jak vypíšeš obsah souboru do terminálu?", "moznosti": ["cat", "show", "print", "echo"], "spravna": "cat"},
    {"otazka": "Jak zjistíš, kdo jsi přihlášen?", "moznosti": ["whoami", "myid", "user", "name"], "spravna": "whoami"},
    {"otazka": "Jak změníš heslo uživatele?", "moznosti": ["password", "passwd", "chpass", "key"], "spravna": "passwd"},
    {"otazka": "Jak vytvoříš nového uživatele?", "moznosti": ["adduser", "newuser", "mkuser", "useradd"], "spravna": "adduser"},
    {"otazka": "Jak zjistíš název počítače?", "moznosti": ["pc", "hostname", "sysname", "device"], "spravna": "hostname"},
    {"otazka": "Jak restartuješ systém?", "moznosti": ["reboot", "restart", "reload", "init 6"], "spravna": "reboot"},
    {"otazka": "Jak vypneš systém hned?", "moznosti": ["halt", "shutdown now", "poweroff", "exit"], "spravna": "shutdown now"},
    {"otazka": "Který port používá standardní HTTP?", "moznosti": ["443", "21", "80", "22"], "spravna": "80"},
    {"otazka": "Který port používá zabezpečené HTTPS?", "moznosti": ["80", "443", "22", "53"], "spravna": "443"},
    {"otazka": "Který port používá SSH?", "moznosti": ["21", "22", "23", "25"], "spravna": "22"},
    {"otazka": "Který port používá FTP?", "moznosti": ["21", "22", "80", "110"], "spravna": "21"},
    {"otazka": "Jaká je maska sítě /24?", "moznosti": ["255.0.0.0", "255.255.0.0", "255.255.255.0", "255.255.255.255"], "spravna": "255.255.255.0"},
    {"otazka": "Co znamená zkratka DNS?", "moznosti": ["Data Name System", "Domain Name System", "Digital Net Service", "Direct Name Serial"], "spravna": "Domain Name System"},
    {"otazka": "Který příkaz vypíše cestu paketů k cíli?", "moznosti": ["ping", "route", "traceroute", "netstat"], "spravna": "traceroute"},
    {"otazka": "Jak zobrazíš otevřené síťové porty?", "moznosti": ["ip a", "ping", "netstat -tuln", "ssh"], "spravna": "netstat -tuln"},
    {"otazka": "Co dělá příkaz 'chown'?", "moznosti": ["Mění práva", "Mění vlastníka", "Mění heslo", "Mění název"], "spravna": "Mění vlastníka"},
    {"otazka": "Jak zobrazíš historii příkazů?", "moznosti": ["history", "log", "past", "cmds"], "spravna": "history"},
    {"otazka": "Jak vypíšeš začátek souboru?", "moznosti": ["head", "start", "first", "top"], "spravna": "head"},
    {"otazka": "Jak vypíšeš konec souboru?", "moznosti": ["tail", "end", "last", "bottom"], "spravna": "tail"},
    {"otazka": "Co je to 'root'?", "moznosti": ["Běžný uživatel", "Administrátor", "Složka", "Vir"], "spravna": "Administrátor"},
    {"otazka": "Který soubor obsahuje seznam uživatelů?", "moznosti": ["/etc/shadow", "/etc/passwd", "/etc/config", "/etc/users"], "spravna": "/etc/passwd"},
    {"otazka": "Jak vytvoříš symbolický odkaz?", "moznosti": ["ln -s", "link", "sl", "make link"], "spravna": "ln -s"},
    {"otazka": "Co znamená příkaz 'uptime'?", "moznosti": ["Čas v systému", "Doba běhu systému", "Rychlost sítě", "Aktualizace"], "spravna": "Doba běhu systému"},
    {"otazka": "Jak rozbalíš .zip soubor?", "moznosti": ["tar", "unzip", "extract", "open"], "spravna": "unzip"},
    {"otazka": "Který editor je v základu terminálu?", "moznosti": ["Word", "Notepad", "vi/vim", "Pages"], "spravna": "vi/vim"},
    {"otazka": "Jak ukončíš relaci v terminálu?", "moznosti": ["exit", "stop", "close", "end"], "spravna": "exit"},
    {"otazka": "Co dělá 'mkdir -p'?", "moznosti": ["Smaže složku", "Vytvoří i nadřazené složky", "Vytvoří skrytou složku", "Přejmenuje složku"], "spravna": "Vytvoří i nadřazené složky"},
    {"otazka": "Který soubor obsahuje hesla (hash)?", "moznosti": ["/etc/passwd", "/etc/shadow", "/etc/secret", "/etc/keys"], "spravna": "/etc/shadow"},
    {"otazka": "Jak zjistíš verzi jádra (kernel)?", "moznosti": ["ver", "kernel", "uname -r", "sysinfo"], "spravna": "uname -r"},
    {"otazka": "Co dělá příkaz 'alias'?", "moznosti": ["Smaže soubor", "Vytvoří zkratku příkazu", "Přejmenuje uživatele", "Změní barvu"], "spravna": "Vytvoří zkratku příkazu"},
    {"otazka": "Jak najdeš soubor podle jména?", "moznosti": ["find / -name soubor", "search soubor", "where soubor", "locate soubor"], "spravna": "find / -name soubor"},
    {"otazka": "Jak spočítáš řádky v souboru?", "moznosti": ["count", "wc -l", "lines", "sum"], "spravna": "wc -l"},
    {"otazka": "Co je to 'bash'?", "moznosti": ["Prohlížeč", "Interpret příkazů (shell)", "Editor", "Hra"], "spravna": "Interpret příkazů (shell)"},
    {"otazka": "Jak zjistíš velikost složky?", "moznosti": ["du -sh", "df -h", "size", "folder"], "spravna": "du -sh"},
    {"otazka": "Který port používá DNS?", "moznosti": ["80", "53", "443", "25"], "spravna": "53"},
    {"otazka": "Který port používá SMTP?", "moznosti": ["25", "110", "143", "80"], "spravna": "25"},
    {"otazka": "Co je IP adresa 127.0.0.1?", "moznosti": ["Router", "Google", "Localhost (můj PC)", "DNS server"], "spravna": "Localhost (můj PC)"},
    {"otazka": "Co dělá 'chmod 777'?", "moznosti": ["Nikdo nesmí nic", "Plná práva pro všechny", "Jen pro čtení", "Smaže práva"], "spravna": "Plná práva pro všechny"},
    {"otazka": "Jak si vypíšeš kalendář?", "moznosti": ["cal", "date", "calendar", "time"], "spravna": "cal"},
    {"otazka": "Jak si vypíšeš aktuální datum?", "moznosti": ["time", "now", "date", "clock"], "spravna": "date"},
    {"otazka": "Co je to 'cron'?", "moznosti": ["Vir", "Plánovač úloh", "Typ souboru", "Webový server"], "spravna": "Plánovač úloh"},
    {"otazka": "Jak vypíšeš připojené USB?", "moznosti": ["lsusb", "usb-list", "showusb", "pci"], "spravna": "lsusb"},
    {"otazka": "Jak vypíšeš PCI zařízení?", "moznosti": ["lspci", "pci-list", "showpci", "dev"], "spravna": "lspci"},
    {"otazka": "Co dělá příkaz 'who'?", "moznosti": ["Vypíše můj věk", "Vypíše přihlášené uživatele", "Hledá soubory", "Vypíše CPU"], "spravna": "Vypíše přihlášené uživatele"},
    {"otazka": "Jak se jmenuje balíčkovací správce v Debianu/Ubuntu?", "moznosti": ["yum", "dnf", "apt", "pacman"], "spravna": "apt"},
    {"otazka": "Jak se jmenuje balíčkovací správce v CentOS/Fedora?", "moznosti": ["apt", "dnf/yum", "pkg", "brew"], "spravna": "dnf/yum"},
    {"otazka": "Co je zkratka CLI?", "moznosti": ["Cloud Line Interface", "Command Line Interface", "Common Link Info", "Core Linux Install"], "spravna": "Command Line Interface"},
    {"otazka": "Co je zkratka GUI?", "moznosti": ["General User Info", "Graphical User Interface", "Global Unit ID", "Great User Input"], "spravna": "Graphical User Interface"},
    {"otazka": "Jak se jmenuje hlavní adresář v Linuxu?", "moznosti": ["C:\\", "/root", "/", "/home"], "spravna": "/"},
    {"otazka": "Kde jsou v Linuxu uložené konfigurace?", "moznosti": ["/bin", "/etc", "/var", "/usr"], "spravna": "/etc"},
    {"otazka": "Kam se ukládají systémové logy?", "moznosti": ["/etc/log", "/var/log", "/log", "/usr/log"], "spravna": "/var/log"},
    {"otazka": "Kde najdeš uživatelské složky?", "moznosti": ["/users", "/home", "/etc", "/var"], "spravna": "/home"},
    {"otazka": "Kde jsou spustitelné programy?", "moznosti": ["/bin", "/etc", "/home", "/tmp"], "spravna": "/bin"},
    {"otazka": "Který adresář slouží pro dočasné soubory?", "moznosti": ["/var", "/tmp", "/etc", "/usr"], "spravna": "/tmp"},
    {"otazka": "Co dělá 'echo $USER'?", "moznosti": ["Smaže uživatele", "Vypíše jméno uživatele", "Změní uživatele", "Vypíše heslo"], "spravna": "Vypíše jméno uživatele"},
    {"otazka": "Jak vypíšeš proměnné prostředí?", "moznosti": ["env", "set", "vars", "show"], "spravna": "env"},
    {"otazka": "Který příkaz změní časovou zónu?", "moznosti": ["timedatectl", "timechange", "zone", "settime"], "spravna": "timedatectl"},
    {"otazka": "Co dělá 'df -i'?", "moznosti": ["Ukáže místo", "Ukáže volné inody", "Ukáže rychlost", "Ukáže RAM"], "spravna": "Ukáže volné inody"},
    {"otazka": "Který soubor slouží k mapování IP a jmen?", "moznosti": ["/etc/hosts", "/etc/networks", "/etc/dns", "/etc/ip"], "spravna": "/etc/hosts"},
    {"otazka": "Jak zjistíš MAC adresu?", "moznosti": ["ping", "ip link show", "mac-get", "netstat"], "spravna": "ip link show"},
    {"otazka": "Co je zkratka SSH?", "moznosti": ["Secure Shell", "Simple Shell", "Super Shell", "Serial Shell"], "spravna": "Secure Shell"},
    {"otazka": "Jak pošleš výstup příkazu do souboru (přepsat)?", "moznosti": [">", ">>", "|", "<"], "spravna": ">"},
    {"otazka": "Jak pošleš výstup příkazu na konec souboru (přidat)?", "moznosti": [">", ">>", "|", "<"], "spravna": ">>"},
    {"otazka": "Co dělá svislítko | (pipe)?", "moznosti": ["Smaže výstup", "Předá výstup dalšímu příkazu", "Uloží výstup", "Ukončí příkaz"], "spravna": "Předá výstup dalšímu příkazu"},
    {"otazka": "Jak se jmenuje textový editor 'pro lidi' (jednodušší)?", "moznosti": ["vim", "nano", "emacs", "sed"], "spravna": "nano"},
    {"otazka": "Který příkaz slouží k neinteraktivní úpravě textu?", "moznosti": ["nano", "sed", "word", "edit"], "spravna": "sed"},
    {"otazka": "Jak zjistíš typ souboru?", "moznosti": ["type", "file", "kind", "info"], "spravna": "file"},
    {"otazka": "Co dělá 'tar -czvf'?", "moznosti": ["Rozbalí archiv", "Vytvoří komprimovaný archiv", "Smaže archiv", "Vypíše archiv"], "spravna": "Vytvoří komprimovaný archiv"},
    {"otazka": "Který port používá POP3?", "moznosti": ["110", "143", "25", "80"], "spravna": "110"},
    {"otazka": "Který port používá IMAP?", "moznosti": ["110", "143", "25", "443"], "spravna": "143"},
    {"otazka": "Co je to 'sudo !!'?", "moznosti": ["Smaže vše", "Opakuje poslední příkaz se sudem", "Ukončí systém", "Restartuje web"], "spravna": "Opakuje poslední příkaz se sudem"},
    {"otazka": "Jak se jmenuje zavaděč systému (bootloader)?", "moznosti": ["GRUB", "BIOS", "KERNEL", "INIT"], "spravna": "GRUB"},
    {"otazka": "Co dělá 'ls -a'?", "moznosti": ["Vypíše jen složky", "Vypíše i skryté soubory", "Vypíše jen soubory", "Seřadí podle abecedy"], "spravna": "Vypíše i skryté soubory"},
    {"otazka": "Jak spustíš skript v aktuální složce?", "moznosti": ["./skript.sh", "run skript.sh", "skript.sh", "open skript.sh"], "spravna": "./skript.sh"},
    {"otazka": "Jak se podíváš na běžící procesy (stromově)?", "moznosti": ["ps tree", "pstree", "show tree", "ls -t"], "spravna": "pstree"},
    {"otazka": "Jak zjistíš architekturu systému?", "moznosti": ["arch", "uname -m", "sys", "cpu"], "spravna": "uname -m"}
]

@app.get("/")
def domov():
    return HTMLResponse(content=open("index.html", "r", encoding="utf-8").read())

@app.get("/nova-otazka")
def get_otazka():
    q = random.choice(OTAZKY)
    m = q["moznosti"].copy(); random.shuffle(m)
    return {"otazka": q["otazka"], "moznosti": m, "spravna": q["spravna"]}

@app.post("/kontrola")
def kontrola(data: Data):
    if data.odpoved == data.spravna:
        p = f"Student správně odpověděl na otázku '{data.otazka}' příkazem '{data.odpoved}'. Krátce ho pochval v češtině jako IT mentor (1 věta)."
    else:
        p = f"Student vybral ŠPATNÝ příkaz '{data.odpoved}' pro otázku: '{data.otazka}'. SPRÁVNÝ příkaz je '{data.spravna}'. Jako IT učitel stručně česky vysvětli rozdíl a proč je správně '{data.spravna}' (max 2 věty)."
        
    try:
        url = os.getenv("OPENAI_BASE_URL") or "https://kurim.ithope.eu/v1"
        res = requests.post(f"{url}/chat/completions", timeout=10,
            headers={"Authorization": f"Bearer {os.getenv('OPENAI_API_KEY', '')}"},
            json={"model": "gemma3:27b", "messages": [{"role": "user", "content": p}]})
        ai = res.json()["choices"][0]["message"]["content"].strip()
        
        if r is not None:
            r.lpush("historie", json.dumps({"q": data.otazka, "a": data.odpoved, "ai": ai}))
        return {"hodnotenie": ai}
    except Exception as e:
        return {"hodnotenie": f"AI učitel je připojen, ale čeká na nasazení na server ithope. (Detail: {str(e)})"}

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import requests
import random
import os
import redis
import json

app = FastAPI()

redis_host = os.getenv("REDIS_HOST", "db")
try:
    r = redis.Redis(host=redis_host, port=6379, db=0, decode_responses=True)
except Exception as e:
    r = None
    print("Redis neni dostupny:", e)

class Data(BaseModel):
    otazka: str
    odpoved: str
    spravna: str

OTAZKY = [
    {"otazka": "Jakym prikazem vypises obsah aktualni slozky?", "moznosti": ["cd", "pwd", "ls", "rm"], "spravna": "ls"},
    {"otazka": "Jak zmenis aktualni slozku o jednu uroven vys?", "moznosti": ["cd /", "cd ..", "cd ~", "cd -"], "spravna": "cd .."},
    {"otazka": "Jak zjistis svou aktualni pracovni slozku (cestu)?", "moznosti": ["path", "pwd", "dir", "here"], "spravna": "pwd"},
    {"otazka": "Jak vytvoris novou slozku?", "moznosti": ["mkdir", "newdir", "md", "create"], "spravna": "mkdir"},
    {"otazka": "Kterym prikazem zkopirujes soubor?", "moznosti": ["mv", "copy", "cp", "duplicate"], "spravna": "cp"},
    {"otazka": "Jakym prikazem presunes nebo prejmenujes soubor?", "moznosti": ["mv", "move", "ren", "cp"], "spravna": "mv"},
    {"otazka": "Jakym prikazem trvale smazes soubor?", "moznosti": ["del", "remove", "rm", "erase"], "spravna": "rm"},
    {"otazka": "Jak smazes slozku i s jejim obsahem?", "moznosti": ["rm -r", "rmdir", "del -all", "remove"], "spravna": "rm -r"},
    {"otazka": "Jak spustis prikaz s pravy administratora (roota)?", "moznosti": ["root", "admin", "sudo", "su"], "spravna": "sudo"},
    {"otazka": "Jakym prikazem zmenis pristupova prava k souboru?", "moznosti": ["chown", "chmod", "rights", "attrib"], "spravna": "chmod"},
    {"otazka": "Jakym prikazem zmenis vlastnika souboru?", "moznosti": ["chmod", "chown", "useradd", "usermod"], "spravna": "chown"},
    {"otazka": "Kterym prikazem nainstalujes novy balicek v Ubuntu?", "moznosti": ["apt install", "get-pack", "yum install", "pkg add"], "spravna": "apt install"},
    {"otazka": "Kterym prikazem zaktualizujes seznam dostupnych balicku?", "moznosti": ["apt update", "apt upgrade", "apt fetch", "apt list"], "spravna": "apt update"},
    {"otazka": "Kterym prikazem provedes samotnou instalaci aktualizaci systemu?", "moznosti": ["apt update", "apt upgrade", "apt install all", "update-now"], "spravna": "apt upgrade"},
    {"otazka": "Kterym prikazem si vypises historii zadanych prikazu?", "moznosti": ["log", "past", "history", "cmd"], "spravna": "history"},
    {"otazka": "Jak vycistis obrazovku terminalu?", "moznosti": ["cls", "wipe", "clean", "clear"], "spravna": "clear"},
    {"otazka": "Jak stahnes soubor z internetu pres URL pomoci terminalu?", "moznosti": ["wget", "download", "get", "fetch"], "spravna": "wget"},
    {"otazka": "Kterym prikazem vypises poslednich 10 radku souboru?", "moznosti": ["end", "tail", "bottom", "last"], "spravna": "tail"},
    {"otazka": "Jak vypises prvnich 10 radku souboru?", "moznosti": ["head", "start", "top", "begin"], "spravna": "head"},
    {"otazka": "Jakym prikazem vyhledas textovy retezec uvnitr souboru?", "moznosti": ["find", "search", "grep", "match"], "spravna": "grep"},
    {"otazka": "Kterym prikazem vyhledas soubory podle nazvu v systemu?", "moznosti": ["search", "locate", "find", "grep"], "spravna": "find"},
    {"otazka": "Kterym prikazem zjistis bezici procesy a zatez CPU v realnem case?", "moznosti": ["top", "taskmgr", "ps", "proc"], "spravna": "top"},
    {"otazka": "Jak vypises vsechny bezici procesy v systemu (staticky)?", "moznosti": ["ps aux", "top", "htop", "procs"], "spravna": "ps aux"},
    {"otazka": "Jak ukoncis (zabijes) proces podle jeho PID?", "moznosti": ["stop", "end", "kill", "terminate"], "spravna": "kill"},
    {"otazka": "Jak ukoncis proces podle jeho nazvu?", "moznosti": ["killname", "killall", "stop", "endproc"], "spravna": "killall"},
    {"otazka": "Jakym prikazem overis spojeni s jinym pocitacem v siti?", "moznosti": ["netstat", "ping", "test", "connect"], "spravna": "ping"},
    {"otazka": "Jak zjistis IP adresu sveho sitoveho rozhrani v modernim Linuxu?", "moznosti": ["ip a", "netstat", "ifconfig", "route"], "spravna": "ip a"},
    {"otazka": "Kterym prikazem zabalis slozku do archivu typu .tar?", "moznosti": ["zip", "compress", "tar", "rar"], "spravna": "tar"},
    {"otazka": "Jak rozbalis archiv typu .tar.gz?", "moznosti": ["tar -xvf", "unzip", "extract", "tar -cvf"], "spravna": "tar -xvf"},
    {"otazka": "Jak zjistis volne misto na pevnych discich?", "moznosti": ["du", "df -h", "diskfree", "storage"], "spravna": "df -h"},
    {"otazka": "Jak zjistis velikost konkretni slozky na disku?", "moznosti": ["df", "du -sh", "size", "measure"], "spravna": "du -sh"},
    {"otazka": "Jakym prikazem zjistis aktualni vyuziti pameti RAM?", "moznosti": ["ram", "memory", "free -m", "sysinfo"], "spravna": "free -m"},
    {"otazka": "Kterym prikazem vytvoris prazdny soubor?", "moznosti": ["touch", "create", "new", "mkdir"], "spravna": "touch"},
    {"otazka": "Jak si zobrazis manualovou stranku k urcitemu prikazu?", "moznosti": ["help", "info", "man", "guide"], "spravna": "man"},
    {"otazka": "Jak vypises cely obsah souboru primo do terminalu?", "moznosti": ["cat", "show", "print", "echo"], "spravna": "cat"},
    {"otazka": "Jak zjistis, pod jakym jmenem jsi prave prihlaseny?", "moznosti": ["whoami", "myid", "user", "name"], "spravna": "whoami"},
    {"otazka": "Ktery prikaz vypise uzivatele, kteri jsou prave prihlaseni do systemu?", "moznosti": ["who", "users", "logins", "id"], "spravna": "who"},
    {"otazka": "Jakym prikazem zmenis heslo uzivatele?", "moznosti": ["password", "passwd", "chpass", "key"], "spravna": "passwd"},
    {"otazka": "Jak vytvoris noveho uzivatele?", "moznosti": ["adduser", "newuser", "createuser", "mkuser"], "spravna": "adduser"},
    {"otazka": "Jakym prikazem pridas uzivatele do skupiny?", "moznosti": ["usermod", "groupadd", "addgrp", "useradd"], "spravna": "usermod"},
    {"otazka": "Ktery prikaz vypise seznam vsech pripojenych USB zarizeni?", "moznosti": ["usb-list", "lsusb", "devices", "hwinfo"], "spravna": "lsusb"},
    {"otazka": "Jak zjistis, jak dlouho bezi system od posledniho zapnuti?", "moznosti": ["runtime", "uptime", "time", "alive"], "spravna": "uptime"},
    {"otazka": "Jak vypises kalendar na aktualni mesic?", "moznosti": ["date", "month", "cal", "calendar"], "spravna": "cal"},
    {"otazka": "Jak vytvoris symbolicky odkaz (zastupce) na soubor?", "moznosti": ["ln -s", "link", "shortcut", "alias"], "spravna": "ln -s"},
    {"otazka": "Jakym prikazem vypises pouze unikatni radky ze souboru?", "moznosti": ["uniq", "single", "sort", "filter"], "spravna": "uniq"},
    {"otazka": "Jakym prikazem seradis radky v textovem souboru?", "moznosti": ["order", "arrange", "sort", "align"], "spravna": "sort"},
    {"otazka": "Jak zjistis nazev (hostname) sveho pocitace?", "moznosti": ["pcname", "hostname", "sysname", "device"], "spravna": "hostname"},
    {"otazka": "Jak okamzite vypnes pocitac z terminalu?", "moznosti": ["halt", "shutdown now", "poweroff", "kill all"], "spravna": "shutdown now"},
    {"otazka": "Jakym prikazem restartujes system z terminalu?", "moznosti": ["reboot", "restart", "reload", "init 0"], "spravna": "reboot"},
    {"otazka": "Jak bezpecne ukoncis SSH relaci a zavres terminal?", "moznosti": ["close", "quit", "exit", "leave"], "spravna": "exit"}
]

@app.get("/")
def domov():
    try:
        with open("index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Chybi soubor index.html</h1>")

@app.get("/nova-otazka")
def get_otazka():
    q = random.choice(OTAZKY)
    zamichane = q["moznosti"].copy()
    random.shuffle(zamichane)
    return {"otazka": q["otazka"], "moznosti": zamichane, "spravna": q["spravna"]}

@app.post("/kontrola")
def kontrola(data: Data):
    if data.odpoved == data.spravna:
        prompt = f"The student correctly answered the Linux question '{data.otazka}' with the command '{data.odpoved}'. Give them a short, encouraging 1-sentence compliment in English like a cool IT mentor."
    else:
        prompt = f"The student chose the WRONG command '{data.odpoved}' for the question: '{data.otazka}'. The CORRECT command is '{data.spravna}'. As a helpful IT teacher, briefly explain in English what '{data.odpoved}' actually does, and why '{data.spravna}' is correct. Keep it under 3 sentences."
        
    try:
        api_key = os.getenv("OPENAI_API_KEY") or ""
        base_url = os.getenv("OPENAI_BASE_URL") or "https://kurim.ithope.eu/v1"
        
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload = {"model": "gemma3:27b", "messages": [{"role": "user", "content": prompt}]}
        
        res = requests.post(f"{base_url}/chat/completions", json=payload, headers=headers, timeout=10)
        res.raise_for_status()
        ai_odpoved = res.json()["choices"][0]["message"]["content"].strip()
        
        if r is not None:
            zaznam = {"otazka": data.otazka, "odpoved_studenta": data.odpoved, "hodnoceni_ai": ai_odpoved}
            r.lpush("historie_odpovedi", json.dumps(zaznam))
            
        return {"hodnotenie": ai_odpoved}
    except Exception as e:
        return {"hodnotenie": f"Chyba spojeni s AI: {str(e)}. Pockejte na nasazeni ucitelem."}

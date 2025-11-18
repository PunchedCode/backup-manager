from paramiko import SSHClient, AutoAddPolicy
from dotenv import load_dotenv
from os import getenv
from time import sleep
from datetime import date, datetime, time
from threading import Thread, Lock

class SSHConnect:
    def __init__(self):
        load_dotenv()

        self.log = []
        self.status = "idle"
        self.lock = Lock()
        self.ssh_client = SSHClient()
        self.ssh_client.load_system_host_keys()
        self.ssh_client.set_missing_host_key_policy(AutoAddPolicy())
        self.ssh_client.connect(
            hostname=getenv("HOST_SSH"),
            username=getenv("USER_SSH"),
            password=getenv("PASS_SSH")
        )

        self.term = self.ssh_client.invoke_shell()
        sleep(.5)

    def run(self, term):
        self.term.send(term + "\n")
        sleep(.5)
        output = self.term.recv(9999).decode("utf-8")
        return output

    def nav_folder(self, path: str ="/"):
        enter_folder = self.run(f"cd {path}")
        if "No such file or directory" in enter_folder:
            return {"error": "No such file or directory"}
        dirs = self.run("ls -1 --color=never -d */").splitlines()
        dirs.pop(0)
        dirs.pop()
        temp = self.run("ls -1 --color=never -p | grep -v /").splitlines()
        for item in dirs:
            if item in temp:
                temp.remove(item)
        files = temp
        files.pop(0)
        files.pop()
        return {"dirs": dirs, "files": files}

    

    def backup_noite(self):
        backup_path = "/oracle/backup-orcl-noite/"
        backup_path_rman = "/u01/backup-orcl-rman/"
        hd_externa = "/mnt/hd_externa/BACKUP NOITE/"
        hd_externa_rman = "/mnt/hd_externa/BACKUP RMAN/"

        now = date.today()
        start_bkp_noite = time(hour=18, minute=00)
        start_bkp_rman = time(hour=22, minute=00)
        finish_bkp_noite = time(hour=2, minute=00)
        finish_bkp_rman = time(hour=13, minute=30)

        status_noite = "idle"
        status_rman = "idle"

        list_hd_folders = self.run(f"ls -1 --color=never {hd_externa}").splitlines()

        if str(now) in list_hd_folders:
            return {"status":"Backup já realizado hoje."}

        self.status = "progressing"
        self.log.clear()

        # def prohibed_hours(hour, start, finish) -> bool:
        #     if start < finish:
        #         return start <= hour < finish
        #     return hour >= start or hour < finish

        commands_noite = [
            f'rm -rf "{hd_externa}"*',
            f'mkdir -p "{hd_externa}{now}"',
            f'rsync -av --progress "{backup_path}"*.gz "{hd_externa}{now}/"',
        ]

        commands_rman = [
            f'rm -rf "{hd_externa_rman}"*',
            f'mkdir -p "{hd_externa_rman}{now}"',
            f'rsync -av --progress "{backup_path_rman}"*.rman "{hd_externa_rman}{now}/"',
        ]

        while status_noite != "completed" or status_rman != "completed":
            hora_atual = datetime.now().time()
            if status_noite == "idle" or start_bkp_noite > hora_atual < finish_bkp_noite:
                for cmd_noite in commands_noite:
                    stdin, stdout, stderr = self.ssh_client.exec_command(cmd_noite, get_pty=True)
                    for line in iter(stdout.readline, ""):
                        line = line.strip()

                        if line:
                            self.log.append(line)
                    err = stderr.read().decode().strip()
                    if err:
                        self.status = "error"
                        self.ssh_client.close()
                        return {"status":f"Erro ao realizar backup: {err}"}
                    status_noite = "completed"
            if status_rman == "idle" or start_bkp_rman > hora_atual < finish_bkp_rman:
                for cmd_rman in commands_rman:
                    stdin, stdout, stderr = self.ssh_client.exec_command(cmd_rman, get_pty=True)
                    for line in iter(stdout.readline, ""):
                        line = line.strip()

                        if line:
                            self.log.append(line)
                    err = stderr.read().decode().strip()
                    if err:
                        self.status = "error"
                        self.ssh_client.close()
                        return {"status":f"Erro ao realizar backup: {err}"}
                    status_rman = "completed"
            sleep(300)  # Espera 5 minutos antes de checar novamente

        self.ssh_client.exec_command(f'echo "Backup realizado em {now}" >> /oracle/backup-log.txt') 
        self.status = "completed"
        self.ssh_client.close()
    
        return {"status":"Backup realizado com sucesso."}

    def threading_status(self):
        # Já está rodando → apenas avisa
        if self.status == "progressing":
            return {"status": "Backup em andamento."}

        with self.lock:
            # Verificação protegida, evita race condition
            if self.status == "progressing":
                return {"status": "Backup em andamento."}

            # Inicia backup
            self.status = "progressing"
            thread = Thread(target=self.backup_noite)
            thread.daemon = True
            thread.start()

        return {"status": "Backup iniciado."}

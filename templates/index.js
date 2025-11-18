const btnBackup = document.getElementById("btn_init");
const init_backup = async () => {
    await fetch('http://10.33.13.249:8000/init/backup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' }
    });

    status_backup();
}

const status_backup = async () => {
    const response = await fetch('http://10.33.13.249:8000/status/backup');
    const data = await response.json();

    switch (data.status) {
        case "progressing":
            document.getElementById("status").innerText = "⚠️ Backup em andamento... Aguarde.";
            btnBackup.disabled = true;
            btnBackup.style.cursor = "not-allowed";
            btnBackup.style.backgroundColor = "#888";
            break;
        case "completed":
            document.getElementById("status").innerText = "✅ Backup concluído com sucesso!";
            break;
        case "idle":
            document.getElementById("status").innerText = "🚀 Backup não iniciado.";
            break;
        default:
            document.getElementById("status").innerText = "❌ Erro ao realizar o Backup.";
    }

    const logBox = document.getElementById("process");

    if (data.log && Array.isArray(data.log)) {
        logBox.innerText = data.log.join("\n");
        logBox.scrollTop = logBox.scrollHeight; // auto scroll tipo tail -f
    } else {
        logBox.innerText = "";
    }

}

window.onload = () => {
    status_backup();
    setInterval(status_backup, 50); // atualiza a cada 1s
};

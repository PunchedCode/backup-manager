const folders = document.getElementById("list_folder");
const files = document.getElementById("list_files");
let path = "/";

const nav_server = async () => {
  try {
    const response = await fetch(`http://10.33.13.249:8000/?nav=${path}`);
    if (!response.ok) {
      throw new Error("Erro ao fazer requisição com o backend");
    }

    const nav = await response.json();

    folders.innerHTML = "";
    files.innerHTML = "";

    // 🔙 Botão para voltar uma pasta (se não estiver na raiz)
    if (path !== "/") {
      const back = document.createElement("a");
      back.textContent = "↩️ Voltar";
      back.href = "#";
      back.addEventListener("click", () => {
        // remove a última pasta do caminho
        path = path.split("/").slice(0, -2).join("/") + "/";
        if (path === "") path = "/";
        nav_server();
      });
      folders.appendChild(back);
      folders.appendChild(document.createElement("br"));
      folders.appendChild(document.createElement("br"));
    }

    // 📁 Diretórios
    nav.nav.dirs.forEach(dir => {
      // Ignora erros do backend
      if (dir.includes("ls: cannot access") || dir.includes("No such file or directory")) {
        return;
      }

      
      const a = document.createElement("a");
      a.textContent = `📁 ${dir}`;
      a.href = "#";
      a.classList.add("block", "bg-gray-800", "hover:bg-gray-700", "p-2", "rounded");
      
      a.addEventListener("click", () => {
        if(dir.includes(" ")) {
          path = path.endsWith("/") ? path + dir.replace(" ", "\\ "): path + "/" + dir;
          nav_server(); // recarrega o conteúdo
          return
        }
        path = path.endsWith("/") ? path + dir : path + "/" + dir;
        nav_server(); // recarrega o conteúdo

      });

      folders.appendChild(a);
    });


    // 📄 Arquivos
    nav.nav.files.forEach(file => {
      const a = document.createElement("a");
      a.textContent = `📄 ${file}`;
      a.href = "#";
      a.addEventListener("click", () => {
        console.log("Arquivo selecionado:", path + file);
      });
      files.appendChild(a);
      files.appendChild(document.createElement("br"));
    });

  } catch (e) {
    console.error("Erro:", e);
  }
};

function navigateTo(newPath) {
  path = newPath;
  document.getElementById("path_input").value = path;
  nav_server();
}

function goToPath() {
  const newPath = document.getElementById("path_input").value.trim();
  if (newPath) {
    navigateTo(newPath.endsWith("/") ? newPath : newPath + "/");
  }
}

// Enter dentro do input também navega
function handlePathInput(event) {
  if (event.key === "Enter") {
    goToPath();
  }
}

nav_server();

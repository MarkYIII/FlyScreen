# 🖥️ FlyScreen
🌐 **Idioma/Language:** **Português (Brasil)** | [English](README.en.md)


**Transforme qualquer notebook antigo ou secundário em um monitor sem fio dedicado** — rodando direto de um pendrive (Linux Live USB em modo quiosque) ou como aplicativo leve no Windows.

Criado por **[@daniell.uaii](https://github.com)** utilizando [Deskreen](https://deskreen.com).

---

## ✨ Recursos

- **Modo Quiosque (Live USB):** Sistema Linux minimalista baseado em Debian + Openbox + Chromium que inicia direto na tela do receptor, sem carregar área de trabalho pesada.
- **App Desktop para Windows (`FlyScreen.exe`):** Versão portátil que roda em qualquer PC/notebook com Windows sem precisar instalar Python.
- **Painel de Wi-Fi Integrado:** Conecte-se a redes sem fio direto pela interface gráfica (suporte nativo a `nmcli` no Linux e `netsh` no Windows).
- **Conexão Rápida:** Porta `:3131` preenchida automaticamente e memória do último IP conectado (`localStorage`).
- **Rotação e Tela Cheia:** Suporte a rotação de tela (`Paisagem / Retrato`) no Linux via `xrandr`, atalho `F11` no Windows e ajuste automático de vídeo em 100% da tela.

---

## 🚀 Como Usar

### 1. No PC Principal (Transmissor)
1. Instale e abra o **[Deskreen](https://deskreen.com)**.
2. *(Opcional — para estender a tela em vez de apenas espelhar)*: Instale o **[Virtual Display Driver](https://github.com)** (código aberto) para criar um segundo monitor virtual no Windows e configure em **Estender estes vídeos**.
3. Anote o endereço IP exibido no Deskreen (ex: `192.168.0.15`).

### 2. No Notebook Receptor (Escolha uma opção)

#### Opção A: Via Pendrive Bootável (`FlyScreen-OS-Live.iso`)
1. Baixe a imagem **`FlyScreen-OS-Live.iso`** na aba **[Releases](../../releases)**.
2. Grave em um pendrive usando o **[Rufus](https://rufus.ie)** ou **[Ventoy](https://ventoy.net)**.
3. Dê boot pelo pendrive no notebook — ele entrará direto na interface do **FlyScreen**.
4. Clique em **Configurar Wi-Fi** no canto superior direito, conecte na mesma rede do PC principal, digite o IP e clique em **Conectar Monitor**.

#### Opção B: Via Aplicativo no Windows (`FlyScreen.exe`)
1. Baixe o **`FlyScreen.exe`** na aba **[Releases](../../releases)**.
2. Execute o arquivo, digite o IP do PC principal e aperte **`F11`** para alternar o modo tela cheia.

---

## 🛠️ Estrutura do Projeto

- `index.html`, `style.css`, `app.js` — Interface web do receptor e controle de estado.
- `server.py` — Servidor HTTP local em Python puro (gerencia Wi-Fi e rotação de tela).
- `app_desktop.py` — Wrapper desktop com `pywebview` e atalho `F11` para Windows.
- `icone.png` / `icone.ico` — Identidade visual do aplicativo.

---

## 📄 Licença

Este projeto é de código aberto. Sinta-se à vontade para testar, adaptar e contribuir!

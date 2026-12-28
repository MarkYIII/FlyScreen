const form = document.getElementById('form-conexao');
const inputUrl = document.getElementById('url-deskreen');
const statusTexto = document.getElementById('mensagem-status');
const btnGirarTela = document.getElementById('btn-girar-tela');
const btnIdioma = document.getElementById('btn-idioma');

const bolinhaRede = document.getElementById('bolinha-rede');
const textoRede = document.getElementById('texto-rede');
const modalWifi = document.getElementById('modal-wifi');
const btnAbrirWifi = document.getElementById('btn-abrir-wifi');
const btnFecharWifi = document.getElementById('btn-fechar-wifi');
const listaRedesDiv = document.getElementById('lista-redes');
const formWifi = document.getElementById('form-wifi');
const redeTitulo = document.getElementById('rede-selecionada-titulo');
const inputSenhaWifi = document.getElementById('senha-wifi');
const btnCancelarSenha = document.getElementById('btn-cancelar-senha');
const wifiFeedback = document.getElementById('wifi-feedback');

let ssidEscolhido = '';
let redeConectadaAtual = null;

// Dicionário de traduções
const textos = {
    pt: {
        btnIdioma: '🌐 PT',
        girarTela: '↻ Girar Tela',
        configWifi: 'Configurar Wi-Fi',
        subtitulo: 'Digite apenas o IP exibido no Deskreen do PC principal',
        labelIp: 'IP do Computador Principal',
        placeholderIp: 'Ex: 192.168.0.15 (porta :3131 automática)',
        btnConectar: 'Conectar Monitor',
        modalWifiTitulo: 'Redes Wi-Fi Disponíveis',
        placeholderSenha: 'Digite a senha do Wi-Fi',
        btnVoltar: 'Voltar',
        btnConfirmarWifi: 'Conectar',
        verificandoRede: 'Verificando rede...',
        redeConectada: 'Rede conectada',
        semRede: 'Sem conexão de rede',
        servidorOffline: 'Servidor local offline',
        ultimoCarregado: 'Último endereço carregado.',
        conectandoEm: (url) => `Conectando em ${url}...`,
        buscandoRedes: 'Buscando redes próximas...',
        nenhumaRede: 'Nenhuma rede Wi-Fi encontrada.',
        sinal: 'Sinal',
        conectarEm: (ssid) => `Conectar em: ${ssid}`,
        conectandoWifi: 'Conectando ao Wi-Fi...',
        erroTela: 'Erro ao comunicar com o servidor de tela.'
    },
    en: {
        btnIdioma: '🌐 EN',
        girarTela: '↻ Rotate Screen',
        configWifi: 'Configure Wi-Fi',
        subtitulo: 'Enter only the IP shown on the host PC Deskreen',
        labelIp: 'Primary Computer IP',
        placeholderIp: 'Ex: 192.168.0.15 (port :3131 automatic)',
        btnConectar: 'Connect Monitor',
        modalWifiTitulo: 'Available Wi-Fi Networks',
        placeholderSenha: 'Enter Wi-Fi password',
        btnVoltar: 'Back',
        btnConfirmarWifi: 'Connect',
        verificandoRede: 'Checking network...',
        redeConectada: 'Network connected',
        semRede: 'No network connection',
        servidorOffline: 'Local server offline',
        ultimoCarregado: 'Last address loaded.',
        conectandoEm: (url) => `Connecting to ${url}...`,
        buscandoRedes: 'Scanning nearby networks...',
        nenhumaRede: 'No Wi-Fi networks found.',
        sinal: 'Signal',
        conectarEm: (ssid) => `Connect to: ${ssid}`,
        conectandoWifi: 'Connecting to Wi-Fi...',
        erroTela: 'Error communicating with display server.'
    }
};

let idiomaAtual = localStorage.getItem('flyscreen_lang') || 'pt';

function aplicarIdioma(lang) {
    idiomaAtual = lang;
    localStorage.setItem('flyscreen_lang', lang);
    const t = textos[lang];

    document.documentElement.lang = lang === 'pt' ? 'pt-BR' : 'en';
    btnIdioma.textContent = t.btnIdioma;
    btnGirarTela.textContent = t.girarTela;
    btnAbrirWifi.textContent = t.configWifi;
    document.getElementById('texto-subtitulo').textContent = t.subtitulo;
    document.getElementById('label-ip').textContent = t.labelIp;
    inputUrl.placeholder = t.placeholderIp;
    document.getElementById('btn-conectar').textContent = t.btnConectar;
    document.getElementById('titulo-modal-wifi').textContent = t.modalWifiTitulo;
    inputSenhaWifi.placeholder = t.placeholderSenha;
    btnCancelarSenha.textContent = t.btnVoltar;
    document.getElementById('btn-confirmar-wifi').textContent = t.btnConfirmarWifi;

    if (redeConectadaAtual === true) textoRede.textContent = t.redeConectada;
    else if (redeConectadaAtual === false) textoRede.textContent = t.semRede;
    else textoRede.textContent = t.verificandoRede;
}

btnIdioma.addEventListener('click', () => {
    aplicarIdioma(idiomaAtual === 'pt' ? 'en' : 'pt');
});

window.addEventListener('DOMContentLoaded', async () => {
    aplicarIdioma(idiomaAtual);

    try {
        const respConfig = await fetch('/api/config');
        const configSalva = await respConfig.json();
        if (configSalva.deskreen_url) {
            inputUrl.value = configSalva.deskreen_url;
            statusTexto.textContent = textos[idiomaAtual].ultimoCarregado;
        } else {
            const ultimoEndereco = localStorage.getItem('deskreen_url');
            if (ultimoEndereco) {
                inputUrl.value = ultimoEndereco;
                statusTexto.textContent = textos[idiomaAtual].ultimoCarregado;
            }
        }
    } catch {
        const ultimoEndereco = localStorage.getItem('deskreen_url');
        if (ultimoEndereco) {
            inputUrl.value = ultimoEndereco;
            statusTexto.textContent = textos[idiomaAtual].ultimoCarregado;
        }
    }

    verificarStatusRede();
});

function formatarEnderecoDeskreen(entrada) {
    let valor = entrada.trim();

    if (valor.includes(' ') && !valor.includes(':')) {
        valor = valor.replace(/\s+/, ':');
    }

    let semProtocolo = valor.replace(/^https?:\/\//i, '');

    if (!semProtocolo.includes(':')) {
        semProtocolo = semProtocolo + ':3131';
    }

    return 'http://' + semProtocolo;
}

form.addEventListener('submit', async (evento) => {
    evento.preventDefault();

    const enderecoFinal = formatarEnderecoDeskreen(inputUrl.value);
    inputUrl.value = enderecoFinal;

    localStorage.setItem('deskreen_url', enderecoFinal);
    statusTexto.textContent = textos[idiomaAtual].conectandoEm(enderecoFinal);

    try {
        await fetch('/api/config/ip', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ url: enderecoFinal })
        });
    } catch {}

    window.location.href = enderecoFinal;
});

btnGirarTela.addEventListener('click', async () => {
    try {
        const resposta = await fetch('/api/screen/rotate', { method: 'POST' });
        const dados = await resposta.json();
        statusTexto.textContent = dados.mensagem;
    } catch {
        statusTexto.textContent = textos[idiomaAtual].erroTela;
    }
});

async function verificarStatusRede() {
    const t = textos[idiomaAtual];
    try {
        const resposta = await fetch('/api/wifi/status');
        const dados = await resposta.json();
        redeConectadaAtual = dados.conectado;

        if (dados.conectado) {
            bolinhaRede.className = 'indicador online';
            textoRede.textContent = t.redeConectada;
        } else {
            bolinhaRede.className = 'indicador offline';
            textoRede.textContent = t.semRede;
        }
    } catch {
        textoRede.textContent = t.servidorOffline;
    }
}

btnAbrirWifi.addEventListener('click', async () => {
    const t = textos[idiomaAtual];
    modalWifi.classList.remove('oculto');
    formWifi.classList.add('oculto');
    listaRedesDiv.classList.remove('oculto');
    listaRedesDiv.innerHTML = `<p>${t.buscandoRedes}</p>`;
    wifiFeedback.textContent = '';

    const resposta = await fetch('/api/wifi/scan');
    const dados = await resposta.json();

    listaRedesDiv.innerHTML = '';

    if (dados.redes.length === 0) {
        listaRedesDiv.innerHTML = `<p>${t.nenhumaRede}</p>`;
        return;
    }

    dados.redes.forEach((rede) => {
        const botaoRede = document.createElement('div');
        botaoRede.className = 'item-rede';
        botaoRede.innerHTML = `
            <span>${rede.ssid}</span>
            <span class="sinal-texto">${t.sinal}: ${rede.sinal}%</span>
        `;
        botaoRede.addEventListener('click', () => selecionarRede(rede.ssid));
        listaRedesDiv.appendChild(botaoRede);
    });
});

function selecionarRede(ssid) {
    ssidEscolhido = ssid;
    redeTitulo.textContent = textos[idiomaAtual].conectarEm(ssid);
    inputSenhaWifi.value = '';
    listaRedesDiv.classList.add('oculto');
    formWifi.classList.remove('oculto');
    inputSenhaWifi.focus();
}

btnCancelarSenha.addEventListener('click', () => {
    formWifi.classList.add('oculto');
    listaRedesDiv.classList.remove('oculto');
    wifiFeedback.textContent = '';
});

btnFecharWifi.addEventListener('click', () => {
    modalWifi.classList.add('oculto');
});

formWifi.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    wifiFeedback.textContent = textos[idiomaAtual].conectandoWifi;

    const resposta = await fetch('/api/wifi/connect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            ssid: ssidEscolhido,
            password: inputSenhaWifi.value
        })
    });

    const resultado = await resposta.json();
    wifiFeedback.textContent = resultado.mensagem;

    if (resultado.sucesso) {
        verificarStatusRede();
        setTimeout(() => modalWifi.classList.add('oculto'), 1500);
    }
});

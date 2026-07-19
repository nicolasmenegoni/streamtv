# StreamTV Local

Aplicativo Windows para transmitir a imagem do PC para uma Smart TV usando apenas o navegador da TV e o IP local do computador.

## Como funciona

- O aplicativo captura a tela do PC.
- Um servidor HTTP local é aberto na rede, por padrão em `http://IP_DO_PC:8080`.
- Ao abrir esse endereço no navegador da TV, a imagem aparece diretamente, sem configuração na TV.
- A transmissão usa MJPEG para manter compatibilidade ampla com navegadores de Smart TVs e reduzir o atraso sem exigir instalação de app na TV.

## Requisitos

- Windows 10 ou 11.
- Python 3.10+ para executar pelo código-fonte.
- PC e TV na mesma rede local.
- Firewall do Windows liberando a porta configurada, por padrão `8080`. Se funcionar no PC mas não na TV, quase sempre é bloqueio do Firewall do Windows ou rede da TV diferente/isolada.

## Instalação para desenvolvimento

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
```

## Executar

```powershell
streamtv-local
```

No PC, o app mostra o endereço para abrir na TV. Clique em **Liberar Firewall** no aplicativo e confirme o UAC do Windows antes de testar na TV. Para o IP informado pelo usuário, o endereço esperado é:

```text
http://192.168.1.19:8080
```

## Configurações recomendadas

Para menor delay:

- Resolução: `1280x720`
- FPS: `30`
- Qualidade JPEG: `60` a `75`
- Captura: `auto` é a opção recomendada: tenta `dxcam` para baixa latência e muda para `mss` automaticamente se a captura rápida falhar

Para mais nitidez, use `1920x1080`, mas isso aumenta uso de rede, CPU/GPU e atraso percebido na TV.

## Gerar `.exe` no Windows

```powershell
pip install -e .[build]
pyinstaller --noconfirm --windowed --name StreamTVLocal --collect-all dxcam --collect-all mss src\streamtv_app\app.py
```

O executável será criado em `dist\StreamTVLocal\StreamTVLocal.exe`.

## Se abre no PC mas não na TV

1. No aplicativo, clique em **Liberar Firewall** e aceite a janela de administrador do Windows.
2. Confira se a TV está na mesma rede do PC, sem rede de convidados e sem isolamento de clientes no roteador.
3. Na TV, digite o endereço completo com `http://`, por exemplo `http://192.168.1.19:8080`.
4. Se a porta foi alterada no app, use a mesma porta no endereço da TV.

## Observações de desempenho

- Use cabo Ethernet no PC sempre que possível.
- Se a TV estiver no Wi-Fi, prefira rede 5 GHz.
- Feche abas/aplicativos pesados no PC.
- O navegador da TV pode adicionar atraso próprio; reduza resolução e qualidade se notar delay alto.
- Se a página abrir preta ou sem imagem, use o botão **Salvar e reiniciar transmissão** com Captura `mss`, ou atualize as dependências para instalar o OpenCV usado pelo `dxcam`.

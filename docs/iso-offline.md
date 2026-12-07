# ISO offline Debian 11 / TronSoftOS

Empacotamento 0.1.7, com TronSoftOS 0.1.152. Inclui validacao de extensao antes
da reserva de restauracao e liberacao segura da reserva em falha do upload.
Arquivos .001 continuam nao suportados: use backup completo GBK/FBK (ou gzip).
Os pacotes e ISOs anteriores nao sao modificados retroativamente.

## Conteudo

- Debian 11.11 DVD-1 oficial, SHA256 verificado antes da remasterizacao.
- Perfil servidor: console e SSH, sem GNOME, Xfce, KDE ou outra tarefa desktop.
- Pacotes .deb e indice APT local, incluindo dependencias do Firebird.
- Node 22, Docker/Compose e frontend ja compilado.
- FirebirdCS 2.5.9 e template.fdb incluidos localmente e cobertos pelos checksums,
  sem consulta ao Bitrix durante a instalacao.
- Imagens prontas de backend, worker, PostgreSQL e Redis, carregadas localmente.
- Metadados Git para atualizacoes futuras pelo painel.

O perfil privado inclui as imagens main do TronComanda, Retaguarda, Gerente,
KDS, cardapio e BI. Elas sao carregadas no Docker durante `instalar`, mas os
aplicativos continuam opcionais e sao habilitados posteriormente pelo painel.
Instalar usa as imagens locais; Atualizar continua exigindo acesso ao registro.
As credenciais GHCR locais sao incluidas somente quando o gerador recebe
`INSTALLER_SECRETS_FILE`. O arquivo usa modo 0600 e nunca entra no Git.
Uma ISO marcada PRIVATE contem credenciais e deve ser distribuida de forma privada.
Cloudflare, GDrive e Central dependem de internet para operar e ficam para depois.

O TronSoftOS 0.1.152 inclui a configuracao opcional do garcom para QR nas mesas,
backup padrao de 30 minutos e Google Drive com retencao de 3 dias nas instalacoes
novas. A limpeza da lixeira fica limitada aos backups antigos da pasta configurada.

## Gerar

Em Linux amd64 com Docker e internet durante a geracao:

```bash
BUILD_OFFLINE=true INCLUDE_APPLICATION_IMAGES=true \
  FIREBIRD_ASSETS_DIR=/caminho/arquivos-firebird-locais \
  INSTALLER_SECRETS_FILE=/caminho/privado/installer-secrets.env bash scripts/build-kit.sh
bash scripts/build-iso.sh /caminho/debian-11.11.0-amd64-DVD-1.iso work/db11-kit-0.1.7-amd64
```

Para reaproveitar uma ISO privada anterior, informe seu SHA256 esperado como
quarto argumento. O gerador verifica a base, remove a arvore tronsoftos anterior,
substitui o kit completo e recalcula o manifesto MD5 e o SHA256 da nova ISO.
O Debian e as estruturas de boot BIOS/UEFI sao preservados. A ISO anterior
continua intacta; o nome do arquivo de saida deve ser diferente.

O gerador requer Python 3, dpkg-scanpackages (dpkg-dev), xorriso e espaco suficiente para
imagens Docker, kit e ISO. Nao confundir o pacote normal com o pacote OFFLINE.
O diretorio FIREBIRD_ASSETS_DIR fornece o instalador e template locais, evitando
dependencia do Bitrix tambem durante a geracao. Para obter imagens privadas,
o Docker do ambiente de geracao precisa estar autenticado no GHCR.
O workflow build-offline-core executa a geracao e publica artefatos temporarios.

## Instalar

Grave a ISO em pendrive (recomendado 16 GB), escolha o menu TronSoftOS offline
e instale o Debian normalmente. Esse e o unico item dos menus BIOS e UEFI,
identificado com a versao 0.1.7. Disco, particionamento e senhas continuam
sob confirmacao do tecnico; a ISO nao predefine uma senha universal nem apaga
discos automaticamente. As estruturas de boot hibrido BIOS e UEFI sao preservadas.

Depois do primeiro boot, entre como root e execute:

```bash
instalar
```

O comando instalar e copiado para /usr/local/sbin pelo instalador Debian e
executa o kit em /opt/db11-kit, independentemente do diretorio atual.
Nao inicia automaticamente e exige login como root. O assistente pede
identidade/rede. Nessa etapa nao deve haver npm install, docker build/pull ou
consulta a repositorio externo. APT usa somente o indice e os .deb locais;
imagens Docker sao importadas antes de subir o stack.

## Aceite necessario

Gerar arquivo e verificar checksum/entradas BIOS/UEFI nao comprova uma instalacao
funcional. Antes de liberar para hardware, testar em Debian 11 limpo, com saida
para internet bloqueada, verificando painel, autenticacao, banco template,
Firebird, backend/worker, PostgreSQL/Redis e reboot. Validar tambem o boot
do instalador da ISO em BIOS e UEFI. Manter esses resultados separados.

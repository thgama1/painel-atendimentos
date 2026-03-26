# Painel de Chamada de Pacientes (Integração OracleDB)

Um sistema desktop autônomo desenvolvido em Python para monitoramento em tempo real de filas de atendimento médico. O painel conecta-se diretamente a um banco de dados Oracle (sistema legado) para buscar novos pacientes e gera alertas visuais e sonoros para os técnicos do setor.

## O Problema Resolvido
Em ambientes hospitalares dinâmicos, o atraso na comunicação entre a recepção e a sala de exames (Tomografia, Raio-X, etc.) gera atrasos. Este projeto automatiza esse fluxo: assim que a recepção realiza o cadastro no sistema principal, este painel (rodando no computador do técnico) detecta a inserção no banco de dados e sobrepõe a tela atual com um alerta em tempo real.

## Tecnologias Utilizadas
* **Python 3:** Lógica principal e automação.
* **Tkinter:** Construção da Interface Gráfica (GUI) moderna e responsiva.
* **oracledb:** Conexão e execução de queries complexas no banco de dados Oracle (configurado para rodar em modo *Thick* com bibliotecas nativas).
* **PyInstaller:** Empacotamento do script e dependências em um arquivo `.exe` portátil para deploy em máquinas sem Python instalado.

## Pré-requisitos: Oracle Instant Client (Modo Thick)
Para que a aplicação consiga se autenticar em sistemas legados e utilizar os protocolos de criptografia e segurança nativos do Oracle (evitando interceptação de dados na rede), a biblioteca `oracledb` foi configurada para operar no modo **Thick**. 

Para rodar este projeto, você precisará das bibliotecas nativas da Oracle:

1. Acesse o [site oficial da Oracle](https://www.oracle.com/database/technologies/instant-client.html) *(Nota de Segurança: Nunca faça o download de DLLs em sites de terceiros)*.
2. Baixe o pacote **Oracle Instant Client (Basic ou Basic Light)** correspondente à arquitetura do seu sistema operacional (ex: Windows 64-bit).
3. Extraia o arquivo `.zip`.
4. Copie todas as bibliotecas e cole na **mesma raiz** onde o script `alerta_clinica.py` (ou o seu arquivo `.exe` compilado) está localizado. O sistema fará a injeção do PATH automaticamente.


## Principais Funcionalidades
1. **Alertas em 2º Plano:** O sistema roda minimizado e força a janela para o topo (`topmost`) disparando um alarme sonoro quando um novo ID de atendimento é detectado no banco.
2. **Prevenção de Falsos Positivos:** Utiliza estrutura de dados em memória (`set()`) para ignorar pacientes cancelados, evitando que pacientes antigos voltem ao topo da fila e acionem alertas indevidos.
3. **Mudança de Status Dinâmica:** Interface interativa onde o técnico confirma o recebimento do paciente, alterando a tag visual e recolhendo a tela automaticamente.
4. **Deploy Independente:** Código otimizado para injeção de PATH local, permitindo que o executável reconheça as DLLs do Oracle e rode de forma 100% autônoma através do `shell:startup` do Windows.

## 🚀 Como Executar
1. Clone este repositório.
2. Instale a biblioteca do banco de dados: `pip install oracledb`
3. Configure as variáveis `USER`, `PASS` e `DSN` no início do arquivo `alerta_clinica.py` com as credenciais do seu banco Oracle.
4. Execute o script
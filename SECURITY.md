# Política de segurança

🇬🇧 English below.

## Como relatar uma falha

Se você encontrou uma falha de segurança neste projeto, **não abra uma issue pública**: ela ficaria visível para qualquer pessoa antes da correção.

Use o canal privado do GitHub:

1. Na página do repositório, abra a aba **Security**.
2. Clique em **Report a vulnerability**.
3. Descreva o problema, como reproduzir e o impacto que você imagina.

Só o mantenedor vê o relato. Este é um projeto pessoal, mantido por uma pessoa: a resposta vem assim que possível, sem garantia de prazo de correção.

## Versões cobertas

Só a versão mais recente (a release marcada como *Latest*) recebe correções de segurança.

## O que este projeto faz e não faz

- O script roda **só no seu computador**: os áudios e as transcrições não são enviados para nenhum serviço.
- A única conexão com a internet é o download do modelo do Whisper, na primeira vez com cada modelo. O próprio Whisper confere a "impressão digital" (SHA256) do arquivo baixado.
- As ameaças consideradas e os controles estão em [docs/seguranca/modelo-de-ameacas.md](docs/seguranca/modelo-de-ameacas.md).

---

## Reporting a vulnerability (English)

Please **don't open a public issue**. Use GitHub's private channel instead: open the **Security** tab of this repository and click **Report a vulnerability**. Only the maintainer can see the report. This is a personal project maintained by one person: you'll get a reply as soon as possible, with no guaranteed fix timeline. Only the latest release receives security fixes.

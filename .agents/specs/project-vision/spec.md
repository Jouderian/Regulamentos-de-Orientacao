---
description: Visão fundacional, atores e restrições dos regulamentos de orientação
status: ativa
---

# Visão do Projeto: Regulamentos de Orientação

## Objetivo Principal
Atuar como a fonte da verdade, padronizada e controlada por versão para as regras das competições de orientação do estado do Ceará. Este repositório simplifica a manutenção, garante o histórico de mudanças (auditabilidade) e atua como base para gerar os documentos finais (Word/PDF) para atletas, clubes e sistemas de Inteligência Artificial.

## Atores (Público-Alvo)
- **Atletas:** Consultam as regras para garantir conformidade e entender a estrutura e a logística das etapas. Podem propor alterações diretamente no repositório, pelo formulário de sugestão de regra.
- **Clubes de Orientação:** Utilizam o regulamento para balizar suas filiações e compreender seus direitos e deveres.
- **Organizadores de Eventos:** Guiam-se pelas obrigações técnicas e logísticas exigidas para o planejamento e a execução de uma competição.
- **Federações de Orientação:** São responsáveis por manter, deliberar atualizações, julgar casos omissos e publicar as versões finais.
- **Inteligências Artificiais (IAs):** Consomem a base textual estruturada em `.md` para interagir com o público e responder perguntas sobre as normativas.

## Restrições e Premissas Inegociáveis
1. **Conformidade e Não Redundância com a CBO:** Nenhuma regra estadual pode entrar em conflito direto com as *Regras de Orientação Pedestre* (ROP) da *Confederação Brasileira de Orientação* (CBO), salvo adaptações explicitamente previstas na própria ROP. O regulamento estadual trata apenas das peculiaridades regionais, citando os dispositivos da ROP sempre que possível em vez de repetir regras já definidas pela CBO.
2. **Fonte da Verdade Exclusiva (Markdown):** Toda adição, edição ou revogação de regras deve ocorrer obrigatoriamente nos arquivos `.md` da edição em elaboração, em `Documentos/<ano>/`. **Edições diretas em documentos Word ou PDF não são consideradas** oficiais.
3. **Rastreabilidade (Git):** Toda modificação precisa estar amparada por um histórico rastreável via controle de versão (Git).
4. **Organização Documental/Jurídica:** O regulamento consolidado deve manter e respeitar a hierarquia clássica de documentação legal (Capítulos, Artigos, Parágrafos, Incisos e Alíneas).

## Critérios de Sucesso
- Consolidação clara das regras comuns das competições de Orientação no Ceará em um arquivo único (`regulamentoDasCompeticoesCearenses.md`), mitigando ambiguidades ou duplicidade de informação.
- Manutenção simples para os responsáveis por meio da simplificação de formatos textuais.
- Centralização do histórico normativo.

## Fluxo de Atualização das Regras
1. Atletas sugerem alterações nas regras por um de dois canais:
   - **Pelo clube:** o atleta leva a sugestão ao diretor técnico do seu clube, que a encaminha ao diretor técnico da federação.
   - **Pelo repositório:** o atleta abre uma *issue* com o formulário [Sugestão de regra](../../../.github/ISSUE_TEMPLATE/sugestao-regra.yml), identificando-se com nome completo, número CBO e clube, e informando artigo afetado, redação atual, redação proposta e justificativa.
2. O diretor técnico da Federação, junto com os demais diretores técnicos dos clubes, avalia as sugestões recebidas pelos dois canais e delibera sobre alteração(ões) nas regras.
3. O resultado da deliberação de uma sugestão recebida por *issue* é registrado nela, que fecha na deliberação: se aprovada, com a redação final e a `tarefa` aberta para aplicá-la; se rejeitada, com a justificativa.
4. O Diretor Técnico da Federação edita os arquivos `.md`.
5. O Diretor Técnico da Federação cria um *branch* ou *commit* com a alteração.
6. O Diretor Técnico da Federação envia a alteração para a *branch* principal (`main` ou `master`).
7. A alteração é publicada e distribuída automaticamente aos atletas, clubes e interessados.

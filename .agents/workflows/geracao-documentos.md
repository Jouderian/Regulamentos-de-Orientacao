---
description: Procedimento operacional para a geração automatizada de documentos finais (.docx e .pdf) a partir da fonte em Markdown (.md).
---

# Workflow: Geração de Documentos Finais

Este guia descreve os passos exatos e dependências necessárias para converter o arquivo base de regulamentos em Markdown para o formato Word (.docx), preservando o layout e a identidade visual da Federação. Este documento serve como manual para futuros contribuidores e agentes de Inteligência Artificial.

## 1. Dependências Necessárias

A automação da conversão depende do **Pandoc**, um conversor universal de documentos.

**Para instalar no Windows (PowerShell/CMD):**
```powershell
winget install JohnMacFarlane.Pandoc
```
> [!NOTE]
> Se a ferramenta não for reconhecida imediatamente após a instalação, reinicie o terminal ou recarregue as variáveis de ambiente (`$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")`).

## 2. O Molde (Template)
Para evitar a perda da formatação oficial da Federação, o projeto utiliza um documento Word base chamado de molde ou template. 
- O arquivo deve estar localizado em: `Documentos/template_estilos.docx`.
- **Como funciona:** O *Pandoc* extrairá as configurações desse arquivo (como tamanho da página, margens, fontes e estilos de cabeçalhos) e aplicará o texto atualizado do arquivo Markdown sobre elas.
- **Manutenção do Molde:** Caso seja necessário alterar a fonte oficial ou as margens dos futuros regulamentos, basta abrir o `Documentos/template_estilos.docx` no *Microsoft Word*, editar os estilos nativos e salvar.

## 3. Geração Automatizada (.docx e .pdf)

Só na publicação da edição, conforme o passo 2 de [`publicar-edicao.md`](publicar-edicao.md), execute o script de automação na raiz do repositório. Enquanto está em elaboração, o regulamento existe só como `.md`, e a verificação documental recusa `.docx` em `Documentos/<ano>/` e `.pdf` de regulamento em elaboração ([ADR-006](../wiki/decisions/ADR-006-edicoes-por-ano-e-arquivos-congelados.md), revisão de 2026-11-07).

```bash
python .agents/scripts/gerar-documentos.py
```

O script realiza o processo completo de forma integrada:
1. Localiza o regulamento com `status: em-elaboracao` em `Documentos/<ano>/` e grava o `.docx` e o `.pdf` na mesma pasta. Edição vigente ou arquivada é recusada: o `.pdf` dela está congelado ([ADR-006](../wiki/decisions/ADR-006-edicoes-por-ano-e-arquivos-congelados.md)).
2. Remove o bloco de metadados frontmatter (`--- ... ---`) antes de repassar o texto puro ao Pandoc via `stdin`, garantindo que nenhum metadado vaze para o documento final.
3. Compila o `.docx` aplicando o template oficial `Documentos/template_estilos.docx`.
4. Compara o `.docx` gerado com o da edição `vigente` anterior (mesmo nome-base em `Documentos/<ano>/`) e aplica cor azul (`#0055CC`) aos parágrafos e células de tabela novos ou alterados (exige `pip install python-docx`).
5. Converte o `.docx` em `.pdf` de forma transparente via Microsoft Word (COM).

### Formatação exigida no Word gerado

O arquivo `.docx` gerado precisa aplicar (conforme [`rules.md`](../rules/rules.md)):
- **Recuo à direita de `0 cm`** em todos os parágrafos.
- **Versalete** às seguintes expressões:
  - *Campeonato Cearense de Orientação*;
  - *Campeonato Cearense de Orientação Sprint*;
  - *Campeonato Municipal de Orientação*;
  - *Confederação Brasileira de Orientação*;
  - *Federação Cearense de Orientação*;
  - *Regulamento das Competições Cearenses de Orientação*.
- **Negrito** (além da versalete) às seguintes expressões:
  - *Confederação Brasileira de Orientação*;
  - *Federação Cearense de Orientação*;
  - *Regulamento das Competições Cearenses de Orientação*.

### Normativo

O `.md` de `Documentos/normativos/` (ADR-008) gera só o `.pdf`, em qualquer fase (`em-elaboracao` ou `vigente`), passando o caminho ao script:

```bash
python .agents/scripts/gerar-documentos.py Documentos/normativos/normaDeUsoDoKitSportident.md
```

O `.docx` é criado em pasta temporária e descartado, e o `.pdf` não é congelado: regenere-o no mesmo commit de toda alteração do `.md`.

Antes de converter, o script aplica ao `.docx` a diagramação de leitura humana, que antes era feita à mão no Word, sem mudar o texto: texto justificado; título centralizado em versalete; alíneas (`a.`) com recuo e deslocamento; parágrafos com recuo; tabelas de 3 ou mais colunas no estilo *List Table 4 Accent 1*, com larguras proporcionais ao conteúdo; Anexos em versalete, com página nova no primeiro Anexo e nos Termos; título do Termo em versalete. Exige `pip install python-docx`. O ajuste está em `formatar_normativo`, em `gerar-documentos.py`.

## 4. Execução Manual (Referência)

Caso seja necessário executar as etapas manualmente sem o script, sempre na edição em elaboração:

1. **Compilar DOCX via Pandoc:**
   ```powershell
   pandoc Documentos/<ano>/regulamentoDasCompeticoesCearenses.md -o Documentos/<ano>/regulamentoDasCompeticoesCearenses.docx --reference-doc=Documentos/template_estilos.docx
   ```
2. **Converter DOCX em PDF via Word:**
   ```powershell
   $word = New-Object -ComObject Word.Application
   $word.Visible = $false
   $docPath = Resolve-Path "Documentos\<ano>\regulamentoDasCompeticoesCearenses.docx"
   $pdfPath = [System.IO.Path]::ChangeExtension($docPath.Path, ".pdf")
   $doc = $word.Documents.Open($docPath.Path)
   $doc.SaveAs([ref]$pdfPath, [ref]17) # 17 = wdFormatPDF
   $doc.Close()
   $word.Quit()
   [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
   Write-Output "PDF Gerado com sucesso!"
   ```

## 5. Integração CI/CD
O job `gerar-docx` de `.github/workflows/verificacao-documental.yml` já converte o `.md` da edição em elaboração em `.docx` a cada execução do CI e publica o resultado como artefato da execução. O `.pdf` fica fora do CI porque depende do Microsoft Word. O artefato não é versionado: serve para detectar conversão quebrada e como prévia formatada para a revisão.
#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Testes unitários para o destaque de alterações em azul de gerar-documentos.py."""
import importlib.util
import os
import tempfile
import unittest

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Twips

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gerar-documentos.py')
spec = importlib.util.spec_from_file_location('gerar_documentos', SCRIPT)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def _cores_paragrafo(paragrafo):
    cores = []
    for r in paragrafo._p.findall('.//' + qn('w:r')):
        rpr = r.find(qn('w:rPr'))
        color = rpr.find(qn('w:color')) if rpr is not None else None
        cores.append(color.get(qn('w:val')) if color is not None else None)
    return cores


class DestacarAlteracoesTest(unittest.TestCase):
    def test_destaca_paragrafos_alterados_e_novos(self):
        with tempfile.TemporaryDirectory() as tmp:
            ant = os.path.join(tmp, 'ant.docx')
            nov = os.path.join(tmp, 'nov.docx')

            d_ant = Document()
            d_ant.add_paragraph('Art. 1º - Texto igual.')
            d_ant.add_paragraph('Art. 2º - Texto original.')
            d_ant.save(ant)

            d_nov = Document()
            d_nov.add_paragraph('Art. 1º - Texto igual.')
            d_nov.add_paragraph('Art. 2º - Texto modificado.')
            d_nov.add_paragraph('Art. 3º - Artigo novo.')
            d_nov.save(nov)

            qtd_par, qtd_cel = mod.destacar_alteracoes(nov, ant)
            self.assertEqual(qtd_par, 2)
            self.assertEqual(qtd_cel, 0)

            res = Document(nov)
            self.assertEqual(_cores_paragrafo(res.paragraphs[0]), [None])
            self.assertEqual(_cores_paragrafo(res.paragraphs[1]), [mod.COR_ALTERACAO])
            self.assertEqual(_cores_paragrafo(res.paragraphs[2]), [mod.COR_ALTERACAO])

    def test_destaca_celulas_e_tabelas_novas(self):
        with tempfile.TemporaryDirectory() as tmp:
            ant = os.path.join(tmp, 'ant.docx')
            nov = os.path.join(tmp, 'nov.docx')

            d_ant = Document()
            t_ant = d_ant.add_table(rows=2, cols=2)
            t_ant.cell(0, 0).text = 'Etapa'
            t_ant.cell(0, 1).text = 'Data'
            t_ant.cell(1, 0).text = '1ª'
            t_ant.cell(1, 1).text = '10/Mai'
            d_ant.save(ant)

            d_nov = Document()
            t_nov = d_nov.add_table(rows=3, cols=2)
            t_nov.cell(0, 0).text = 'Etapa'
            t_nov.cell(0, 1).text = 'Data'
            t_nov.cell(1, 0).text = '1ª'
            t_nov.cell(1, 1).text = '16/Mai'
            t_nov.cell(2, 0).text = '2ª'
            t_nov.cell(2, 1).text = '06/Jun'

            t_cmo = d_nov.add_table(rows=2, cols=2)
            t_cmo.cell(0, 0).text = 'Etapa CMO'
            t_cmo.cell(0, 1).text = 'Clube'
            t_cmo.cell(1, 0).text = '1ª'
            t_cmo.cell(1, 1).text = 'COqueiro'
            d_nov.save(nov)

            qtd_par, qtd_cel = mod.destacar_alteracoes(nov, ant)
            self.assertEqual(qtd_par, 0)
            # 1 célula alterada na linha 1 (16/Mai) + 2 células da linha 2 + 4 células da tabela nova = 7
            self.assertEqual(qtd_cel, 7)

            res = Document(nov)
            self.assertEqual(_cores_paragrafo(res.tables[0].cell(1, 0).paragraphs[0]), [None])
            self.assertEqual(_cores_paragrafo(res.tables[0].cell(1, 1).paragraphs[0]), [mod.COR_ALTERACAO])
            self.assertEqual(_cores_paragrafo(res.tables[0].cell(2, 0).paragraphs[0]), [mod.COR_ALTERACAO])
            self.assertEqual(_cores_paragrafo(res.tables[1].cell(0, 0).paragraphs[0]), [mod.COR_ALTERACAO])


def _runs_formatados(paragrafo):
    saida = []
    for r in paragrafo._p.findall('.//' + qn('w:r')):
        txt = ''.join(t.text or '' for t in r.findall(qn('w:t')))
        rpr = r.find(qn('w:rPr'))
        sc = rpr is not None and rpr.find(qn('w:smallCaps')) is not None
        bold = rpr is not None and rpr.find(qn('w:b')) is not None
        saida.append((txt, sc, bold))
    return saida


class FormatarDocumentoWordTest(unittest.TestCase):
    def test_recuo_direita_zero_e_versalete_negrito(self):
        with tempfile.TemporaryDirectory() as tmp:
            arq = os.path.join(tmp, 'doc.docx')
            doc = Document()

            p1 = doc.add_paragraph(
                'Etapas do Campeonato Cearense de Orientação e do '
                'Campeonato Cearense de Orientação Sprint.'
            )
            p1.paragraph_format.right_indent = Cm(1.5)

            p2 = doc.add_paragraph(
                'Organizado pelo Campeonato Municipal de Orientação com apoio da '
                'Federação Cearense de Orientação.'
            )
            p2.paragraph_format.right_indent = Cm(0.5)

            # Simula hiperlink contendo Confederação Brasileira de Orientação
            p3 = doc.add_paragraph('Normas da ')
            hl = OxmlElement('w:hyperlink')
            r_hl = OxmlElement('w:r')
            t_hl = OxmlElement('w:t')
            t_hl.text = 'Confederação Brasileira de Orientação (CBO)'
            r_hl.append(t_hl)
            hl.append(r_hl)
            p3._p.append(hl)

            tab = doc.add_table(rows=1, cols=1)
            cell_p = tab.cell(0, 0).paragraphs[0]
            cell_p.text = 'Chancela da Federação Cearense de Orientação'
            cell_p.paragraph_format.right_indent = Cm(1.0)

            p4 = doc.add_paragraph('Regulamento das Competições Cearenses de Orientação')

            doc.save(arq)

            mod.formatar_documento_word(arq)
            res = Document(arq)

            for p in res.paragraphs:
                self.assertEqual(p.paragraph_format.right_indent, Twips(0))
            self.assertEqual(res.tables[0].cell(0, 0).paragraphs[0].paragraph_format.right_indent, Twips(0))

            self.assertEqual(
                _runs_formatados(res.paragraphs[0]),
                [
                    ('Etapas do ', False, False),
                    ('Campeonato Cearense de Orientação', True, False),
                    (' e do ', False, False),
                    ('Campeonato Cearense de Orientação Sprint', True, False),
                    ('.', False, False),
                ],
            )
            self.assertEqual(
                _runs_formatados(res.paragraphs[1]),
                [
                    ('Organizado pelo ', False, False),
                    ('Campeonato Municipal de Orientação', True, False),
                    (' com apoio da ', False, False),
                    ('Federação Cearense de Orientação', True, True),
                    ('.', False, False),
                ],
            )
            self.assertEqual(
                _runs_formatados(res.paragraphs[2]),
                [
                    ('Normas da ', False, False),
                    ('Confederação Brasileira de Orientação', True, True),
                    (' (CBO)', False, False),
                ],
            )
            self.assertEqual(
                _runs_formatados(res.tables[0].cell(0, 0).paragraphs[0]),
                [
                    ('Chancela da ', False, False),
                    ('Federação Cearense de Orientação', True, True),
                ],
            )
            self.assertEqual(
                _runs_formatados(res.paragraphs[3]),
                [('Regulamento das Competições Cearenses de Orientação', True, True)],
            )


if __name__ == '__main__':
    unittest.main()

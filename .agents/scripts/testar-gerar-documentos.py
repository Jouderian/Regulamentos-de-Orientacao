#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Testes unitários para o destaque de alterações em azul de gerar-documentos.py."""
import importlib.util
import os
import tempfile
import unittest

from docx import Document
from docx.oxml.ns import qn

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


if __name__ == '__main__':
    unittest.main()

'''Finish the current experiment and prepare a PDF for human review before publication.'''
from __future__ import annotations

import argparse
import ctypes
import os
from pathlib import Path
import sys

from solar_forecasting.monitoring.all_model_quantization_metrics import sha256
from solar_forecasting.utils.atomic_json import salvar_json
from solar_forecasting.monitoring.quantization_processes import TravaDiretorio, identidade
from solar_forecasting.monitoring.quantization_coordination import ler, agora, ExecutadorCoordenacao, aguardar_filas, controles_solicitados, auditoria_publicavel, renderizar_pdf

RAIZ = Path(__file__).resolve().parents[2]
REL = RAIZ / 'results/reports/all_model_quantization_20260929'
SAIDA = RAIZ / 'results/all_model_quantization_20260929'


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--politica', type=Path, required=True)
    ap.add_argument('--revisao', type=Path, required=True)
    ap.add_argument('--fila-aprendidos', type=Path, default=REL / 'learned_model_queue/current/full/runner.json')
    ap.add_argument('--fila-estatisticos', type=Path, default=REL / 'statistical_model_queue/current/full/runner.json')
    ap.add_argument('--somente-planejar', action='store_true')
    args = ap.parse_args()
    print('Plano: aguardar filas e arvores; verificar controles; concluir selection/refit; auditar; preparar PDF.', flush=True)
    if args.somente_planejar:
        return
    rel = REL / 'current_coordination'
    with TravaDiretorio(rel):
        coordenar(args, rel)


def coordenar(args, rel):
    '''Check the initial queues, resolve eligible GPU controls and audit the full run.'''
    review = ler(args.revisao)
    verifier = RAIZ / 'solar_forecasting/reporting/verify_gpu_control_migration.py'
    if not (review.get('aprovado') is True and review.get('politica_sha256') == sha256(args.politica)
            and review.get('verificador_sha256') == sha256(verifier)):
        raise ValueError('Politica/verificador nao correspondem a revisao explicita.')
    status = {'iniciado_em_utc': agora(), 'pid': os.getpid(), 'identidade_coordenador': identidade(os.getpid()),
              'publicado': False, 'historico_iniciado': False, 'codigo_sha256': sha256(Path(__file__)),
              'politica': {'path': str(args.politica.resolve()), 'sha256': sha256(args.politica)},
              'revisao': {'path': str(args.revisao.resolve()), 'sha256': sha256(args.revisao)}}
    exe = ExecutadorCoordenacao(RAIZ, rel, status)
    py = [sys.executable, '-X', 'utf8', '-m']
    locks_iniciais = None
    suspensao = bool(ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)) if os.name == 'nt' else False

    def validar(pendentes):
        for pasta, part in pendentes:
            exe.executar(py + ['solar_forecasting.reporting.verify_gpu_control_migration', '--pasta', str(pasta),
                '--particao', part, '--politica', str(args.politica.resolve()),
                '--revisao', str(args.revisao.resolve()), '--emitir'], f'controle_{pasta.parent.name}_{pasta.name}_{part}')
            if not (pasta / f'aceite_controle_gpu_{part}.json').is_file():
                raise RuntimeError('Verificador nao gerou o registro exigido.')

    try:
        locks_iniciais, filas = aguardar_filas((args.fila_aprendidos, args.fila_estatisticos), exe.registrar)
        pendentes = []
        # Inspect every failure before recording an approval or restarting a queue.
        for _, fila in filas:
            pendentes.extend(controles_solicitados(fila, SAIDA, permitir_resolvidos=True))
        validar(sorted(set(pendentes), key=lambda p: (str(p[0]), p[1])))
        fila_final = REL / 'full_current_queue'
        cmd = py + ['solar_forecasting.experiments.run_all_model_quantization', '--regime', 'atual',
                    '--relatorios', str(fila_final), '--cpu-workers', '2', '--gpu-workers', '1']
        for tentativa in range(1, 4):
            retorno = exe.executar(cmd, f'fila_integral_{tentativa}', exigir_sucesso=False)
            if retorno == 0:
                break
            fila = ler(fila_final / 'current/full/runner.json')
            pendentes = controles_solicitados(fila, SAIDA)
            if tentativa == 3 or not pendentes:
                raise RuntimeError('Falha sem novo controle elegivel; preservar execucao para inspecao.')
            validar(pendentes)
        auditoria = REL / 'final_current_audit/auditoria.json'
        exe.executar(py + ['solar_forecasting.reporting.audit_all_model_quantization', '--regime', 'atual', '--replay',
                          '--relatorio', str(auditoria)], 'auditoria_completa')
        if not auditoria_publicavel(ler(auditoria), 'atual'):
            raise RuntimeError('Auditoria nao aprovou os 44 pares completos com replay.')
        # The historical coordinator checks this record before preparing the second PDF.
        marcador = REL / 'marcador_operacao_pdf.json'
        if not marcador.exists():
            salvar_json({'executado_em_utc': agora(), 'operacao': 'edit', 'pdfs_previstos': 2}, marcador)
        pdf, manifesto = REL / 'current_pdf/ghi_results_2024.pdf', REL / 'current_pdf/manifesto.json'
        exe.executar(py + ['solar_forecasting.reporting.generate_all_model_quantization_pdf', '--auditorias', str(auditoria),
                          '--saida', str(pdf), '--manifesto', str(manifesto)], 'preparar_pdf')
        exe.executar(py + ['solar_forecasting.reporting.summarize_all_model_quantization', '--auditoria', str(auditoria),
                          '--saida', str(REL / 'current_results_review.md')], 'preparar_feedback')
        exe.registrar('pronto_para_revisao_visual', pdf=str(pdf), manifesto=str(manifesto),
                      auditoria=str(auditoria), auditoria_sha256=sha256(auditoria), imagens=renderizar_pdf(pdf),
                      observacao='PDF original preservado; revisao visual e publicacao permanecem pendentes.')
    except BaseException as exc:
        exe.registrar('erro', erro=f'{type(exc).__name__}: {exc}')
        raise
    finally:
        try:
            exe.fechar()
        finally:
            if locks_iniciais is not None:
                locks_iniciais.close()
            if suspensao:
                ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)


if __name__ == '__main__':
    main()

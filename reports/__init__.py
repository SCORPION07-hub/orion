"""Relatórios do ciclo de aprendizado (Fase 3).

Relatórios textuais/JSON em ``storage/reports/`` — ver
``reports/cycle.py``. O painel visual (Streamlit) fica para depois
do monitoramento.
"""

from reports.cycle import write_cycle_report

__all__ = ["write_cycle_report"]

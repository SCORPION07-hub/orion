#!/usr/bin/env bash
# Supervisor da Etapa B — mecanismo real enquanto systemd --user não
# estiver disponível nesta VM (sem barramento de usuário).
# PREPARADO, NÃO EXECUTADO contra dados reais. Uso somente após
# autorização expressa do Kauã para iniciar a Etapa B:
#   scripts/fase5/etapa_b/supervisor.sh start|stop|status
#
# Garantias:
# - instância única: o watchdog detém flock exclusivo; um segundo
#   start é recusado mesmo em corrida;
# - reinício automático do serviço em falha (backoff 5..30 s, teto
#   de 20 reinícios consecutivos; o contador zera se o serviço
#   rodou >= 600 s antes de falhar, para falhas isoladas ao longo
#   de meses não somarem até desistir); saída limpa (código 0,
#   ex.: parada registrada) não reinicia;
# - stop só sinaliza processo cuja linha de comando confere
#   (proteção contra PID reutilizado);
# - NÃO sobrevive a reboot da VM por si só: após reinicialização é
#   preciso start manual (ou systemd --user com linger, quando o
#   barramento existir). O registry persiste em ~/workspace e a
#   retomada é idempotente, com grades perdidas virando lacunas.
#
# Variáveis de ambiente (testes isolados):
#   ORION_ETAPA_B_DIR  diretório de dados (padrão storage/fase5/etapa_b)
#   ORION_ETAPA_B_CMD  comando do serviço (padrão: etapa_b.py run)
set -euo pipefail
cd "$(dirname "$0")/../../.."
DIR="${ORION_ETAPA_B_DIR:-storage/fase5/etapa_b}"
PIDFILE="$DIR/supervisor.pid"
LOG="$DIR/servico.log"
LOCK="$DIR/supervisor.lock"
mkdir -p "$DIR"

comando_servico() {
  if [ -n "${ORION_ETAPA_B_CMD:-}" ]; then
    printf '%s' "$ORION_ETAPA_B_CMD"
  else
    printf 'python3 scripts/fase5/etapa_b/etapa_b.py --dir %q run --confirmo-autorizacao-kaua' "$DIR"
  fi
}

pid_valido() {
  local pid="$1"
  [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null || return 1
  tr '\0' ' ' <"/proc/$pid/cmdline" 2>/dev/null | grep -q "supervisor.sh _watchdog"
}

watchdog() {
  exec 9>"$LOCK"
  if ! flock -n 9; then
    echo "$(date -u +%FT%TZ) outra instância já detém a trava; saindo" >>"$LOG"
    exit 1
  fi
  echo $$ >"$PIDFILE"
  local filho="" reinicios=0 espera=5
  trap 'kill -TERM "$filho" 2>/dev/null || true; wait "$filho" 2>/dev/null || true; rm -f "$PIDFILE"; exit 0' TERM INT
  while true; do
    echo "$(date -u +%FT%TZ) iniciando serviço (tentativa $((reinicios + 1)))" >>"$LOG"
    local inicio_filho
    inicio_filho=$(date +%s)
    bash -c "$(comando_servico)" >>"$LOG" 2>&1 &
    filho=$!
    set +e
    wait "$filho"
    local rc=$?
    set -e
    if [ $(( $(date +%s) - inicio_filho )) -ge 600 ]; then
      reinicios=0
      espera=5
    fi
    echo "$(date -u +%FT%TZ) serviço saiu com código $rc" >>"$LOG"
    if [ "$rc" -eq 0 ]; then
      rm -f "$PIDFILE"
      exit 0
    fi
    reinicios=$((reinicios + 1))
    if [ "$reinicios" -ge 20 ]; then
      echo "$(date -u +%FT%TZ) teto de reinícios atingido; desistindo" >>"$LOG"
      rm -f "$PIDFILE"
      exit 1
    fi
    sleep "$espera"
    espera=$((espera * 2))
    [ "$espera" -gt 30 ] && espera=30
  done
}

case "${1:-}" in
  _watchdog) watchdog ;;
  start)
    if [ -f "$PIDFILE" ] && pid_valido "$(cat "$PIDFILE")"; then
      echo "já rodando (pid $(cat "$PIDFILE"))"; exit 1
    fi
    rm -f "$PIDFILE"
    nohup "$0" _watchdog >>"$LOG" 2>&1 &
    for _ in $(seq 1 50); do
      if [ -f "$PIDFILE" ] && pid_valido "$(cat "$PIDFILE")"; then
        echo "iniciado pid $(cat "$PIDFILE") (log: $LOG)"; exit 0
      fi
      sleep 0.1
    done
    echo "falha ao iniciar; ver $LOG" >&2; exit 1
    ;;
  stop)
    if [ -f "$PIDFILE" ] && pid_valido "$(cat "$PIDFILE")"; then
      pid="$(cat "$PIDFILE")"
      kill -TERM "$pid"
      for _ in $(seq 1 100); do
        kill -0 "$pid" 2>/dev/null || break
        sleep 0.1
      done
      echo "parado (pid $pid)"
    else
      echo "não está rodando"
    fi
    rm -f "$PIDFILE"
    ;;
  status)
    if [ -f "$PIDFILE" ] && pid_valido "$(cat "$PIDFILE")"; then
      echo "rodando (pid $(cat "$PIDFILE"))"
      python3 scripts/fase5/etapa_b/etapa_b.py --dir "$DIR" status || true
    else
      echo "parado"
    fi
    ;;
  *)
    echo "uso: $0 start|stop|status" >&2; exit 2
    ;;
esac

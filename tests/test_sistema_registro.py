"""Fase 6 frente 1: SystemRegistry (hash-chain, trava, backup, âncora)."""
import json
import multiprocessing
import tempfile
import unittest
from pathlib import Path

from sistema.registro import RegistryError, SystemRegistry


def _append_em_processo(diretorio, n, prefixo):
    registro = SystemRegistry(diretorio)
    for i in range(n):
        registro.append("evento", {"origem": prefixo, "i": i})


class TestSystemRegistry(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name) / "dados"

    def tearDown(self):
        self.tmp.cleanup()

    def test_append_verify_read_all(self):
        reg = SystemRegistry(self.dir)
        r0 = reg.append("decisao", {"decisao": "AGUARDAR"})
        r1 = reg.append("desfecho", {"resultado": "tie"})
        self.assertEqual((r0["seq"], r1["seq"]), (0, 1))
        self.assertEqual(r1["prev_hash"], r0["hash"])
        verif = reg.verify()
        self.assertTrue(verif["ok"], verif)
        self.assertEqual(verif["n_records"], 2)
        self.assertEqual(verif["last_seq"], 1)
        self.assertEqual(verif["last_hash"], r1["hash"])
        self.assertEqual(len(reg.read_all()), 2)
        # Reabertura continua a cadeia (não recomeça seq).
        reg2 = SystemRegistry(self.dir)
        self.assertEqual(reg2.append("evento", {})["seq"], 2)

    def test_concorrencia_entre_processos_seq_unico(self):
        SystemRegistry(self.dir)  # cria diretório
        processos = [multiprocessing.Process(
            target=_append_em_processo, args=(str(self.dir), 25, f"p{k}"))
            for k in range(4)]
        for p in processos:
            p.start()
        for p in processos:
            p.join(60)
            self.assertEqual(p.exitcode, 0)
        reg = SystemRegistry(self.dir)
        registros = reg.read_all()
        self.assertEqual(len(registros), 100)
        self.assertEqual([r["seq"] for r in registros], list(range(100)))
        self.assertTrue(reg.verify()["ok"], reg.verify())

    def test_cauda_parcial_quarentena_sem_aceitar(self):
        reg = SystemRegistry(self.dir)
        reg.append("decisao", {"n": 1})
        with reg.path.open("ab") as fh:  # escrita interrompida (mock)
            fh.write(b'{"seq": 1, "type": "decisao", "payl')
        verif = reg.verify()
        self.assertFalse(verif["ok"])
        self.assertEqual(verif["cauda_parcial_bytes"], 35)
        self.assertEqual(len(reg.read_all()), 1)  # parcial não aceito
        novo = reg.append("decisao", {"n": 2})
        quarentenas = list(self.dir.glob("registry.jsonl.corrompido-*"))
        self.assertEqual(len(quarentenas), 1)
        tipos = [r["type"] for r in reg.read_all()]
        self.assertEqual(tipos, ["decisao", "qualidade", "decisao"])
        self.assertEqual(novo["seq"], 2)
        self.assertTrue(reg.verify()["ok"], reg.verify())

    def test_corrupcao_interna_bloqueia_append(self):
        reg = SystemRegistry(self.dir)
        reg.append("decisao", {"n": 1})
        reg.append("decisao", {"n": 2})
        linhas = reg.path.read_text().splitlines()
        adulterado = json.loads(linhas[0])
        adulterado["payload"]["n"] = 999  # adulteração interna
        linhas[0] = json.dumps(adulterado, sort_keys=True)
        reg.path.write_text("\n".join(linhas) + "\n")
        reg2 = SystemRegistry(self.dir)
        self.assertFalse(reg2.verify()["ok"])
        antes = reg.path.read_bytes()
        with self.assertRaises(RegistryError):
            reg2.append("decisao", {"n": 3})
        self.assertEqual(reg.path.read_bytes(), antes)  # nada escrito

    def test_backup_restaurar_e_adulterado_recusado(self):
        reg = SystemRegistry(self.dir)
        reg.append("decisao", {"n": 1})
        reg.ancora()
        destino = Path(self.tmp.name) / "backup"
        manifesto = reg.backup(destino)
        self.assertEqual(manifesto["n_records"], 1)
        with self.assertRaises(RegistryError):  # destino não vazio
            reg.backup(destino)

        restaurado = SystemRegistry.restaurar_backup(
            destino, Path(self.tmp.name) / "restaurado")
        self.assertTrue(restaurado.verify()["ok"])
        self.assertEqual(len(restaurado.read_all()), 1)

        # Backup adulterado: manifesto não confere -> recusa total.
        with (destino / "registry.jsonl").open("ab") as fh:
            fh.write(b"{}\n")
        alvo = Path(self.tmp.name) / "alvo"
        with self.assertRaises(RegistryError):
            SystemRegistry.restaurar_backup(destino, alvo)
        self.assertFalse((alvo / "registry.jsonl").exists())

    def test_restaurar_destino_nao_vazio_recusado(self):
        reg = SystemRegistry(self.dir)
        reg.append("decisao", {"n": 1})
        destino = Path(self.tmp.name) / "backup"
        reg.backup(destino)
        with self.assertRaises(RegistryError):
            reg.restaurar(destino)

    def test_ancora_detecta_truncamento_de_sufixo(self):
        reg = SystemRegistry(self.dir)
        reg.append("decisao", {"n": 1})
        reg.append("decisao", {"n": 2})
        ancora = reg.ancora()
        self.assertEqual(ancora["n_records"], 2)
        self.assertTrue(reg.verificar_ancora()["ok"])
        linhas = reg.path.read_text().splitlines()
        reg.path.write_text(linhas[0] + "\n")  # apaga o sufixo
        resultado = SystemRegistry(self.dir).verificar_ancora()
        self.assertFalse(resultado["ok"])
        self.assertIn("truncamento", str(resultado["errors"]))

    def test_diretorio_protegido_recusado(self):
        for protegido in ("storage/fase5/etapa_b", "storage/history_4y/x"):
            with self.assertRaises(RegistryError, msg=protegido):
                SystemRegistry(Path(self.tmp.name) / protegido)


if __name__ == "__main__":
    unittest.main()

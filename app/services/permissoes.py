"""Regras de autorização (quem pode alterar o quê)."""
from app.core.exceptions import SemPermissaoError
from app.models import PerfilUsuario, Projeto, Tarefa, Usuario


def eh_admin(usuario: Usuario) -> bool:
    return usuario.perfil == PerfilUsuario.ADMIN


def exigir_dono_do_projeto(usuario: Usuario, projeto: Projeto) -> None:
    if not (eh_admin(usuario) or projeto.dono_id == usuario.id):
        raise SemPermissaoError("Apenas o dono do projeto ou um admin pode realizar esta ação")


def exigir_pode_editar_tarefa(usuario: Usuario, tarefa: Tarefa, projeto: Projeto) -> None:
    autorizados = {tarefa.criado_por_id, tarefa.responsavel_id, projeto.dono_id}
    if not (eh_admin(usuario) or usuario.id in autorizados):
        raise SemPermissaoError(
            "Apenas o criador, o responsável, o dono do projeto ou um admin pode alterar esta tarefa"
        )


def exigir_pode_excluir_tarefa(usuario: Usuario, tarefa: Tarefa, projeto: Projeto) -> None:
    if not (eh_admin(usuario) or usuario.id in {tarefa.criado_por_id, projeto.dono_id}):
        raise SemPermissaoError(
            "Apenas o criador, o dono do projeto ou um admin pode excluir esta tarefa"
        )

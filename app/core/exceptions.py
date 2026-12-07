"""Exceções de domínio e tratamento global de erros com resposta JSON padronizada."""
from fastapi import FastAPI, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


class AppError(Exception):
    status_code = status.HTTP_400_BAD_REQUEST
    codigo = "ERRO"

    def __init__(self, mensagem: str):
        super().__init__(mensagem)
        self.mensagem = mensagem


class RegraDeNegocioError(AppError):
    status_code = status.HTTP_400_BAD_REQUEST
    codigo = "REGRA_DE_NEGOCIO"


class NaoAutenticadoError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    codigo = "NAO_AUTENTICADO"


class SemPermissaoError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    codigo = "SEM_PERMISSAO"


class NaoEncontradoError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    codigo = "NAO_ENCONTRADO"


class ConflitoError(AppError):
    status_code = status.HTTP_409_CONFLICT
    codigo = "CONFLITO"


def _corpo_erro(codigo: str, mensagem: str, detalhes=None) -> dict:
    corpo = {"erro": {"codigo": codigo, "mensagem": mensagem}}
    if detalhes is not None:
        corpo["erro"]["detalhes"] = detalhes
    return corpo


def registrar_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def tratar_app_error(_: Request, exc: AppError):
        headers = {"WWW-Authenticate": "Bearer"} if exc.status_code == 401 else None
        return JSONResponse(
            status_code=exc.status_code,
            content=_corpo_erro(exc.codigo, exc.mensagem),
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    async def tratar_validacao(_: Request, exc: RequestValidationError):
        detalhes = [
            {"campo": ".".join(str(p) for p in e["loc"][1:]), "mensagem": e["msg"]}
            for e in exc.errors()
        ]
        return JSONResponse(
            status_code=422,
            content=jsonable_encoder(_corpo_erro("VALIDACAO", "Dados de entrada inválidos", detalhes)),
        )

from config.ajustes import ADMIN_EMAIL, ADMIN_NAME, ADMIN_PASSWORD
from config.errores import ErrorAPI
from config.seguridad import contrasena_correcta, crear_sesion, hash_contrasena
from models.Usuario import Credenciales, Sesion, Usuario
from repositories.UsuarioRepository import UsuarioRepository


class AuthService:

    def __init__(self, repositorio: UsuarioRepository | None = None):
        self.repositorio = repositorio or UsuarioRepository()

    def _asegurar_admin(self) -> None:
        # Base de datos nueva: el primer usuario es el de ADMIN_EMAIL / ADMIN_PASSWORD
        if self.repositorio.contar() == 0:
            self.repositorio.crear(ADMIN_EMAIL.lower(), ADMIN_NAME, hash_contrasena(ADMIN_PASSWORD))

    def iniciar_sesion(self, credenciales: Credenciales) -> Sesion:
        self._asegurar_admin()
        usuario = self.repositorio.obtener(credenciales.email.strip().lower())
        # Mismo mensaje si falla el correo o la contraseña: no se revela cuál de los dos existe
        if usuario is None or not contrasena_correcta(credenciales.password, usuario["hash_contrasena"]):
            raise ErrorAPI(401, "credenciales_invalidas", "Correo o contraseña incorrectos.")
        token, vence = crear_sesion(usuario["email"])
        return Sesion(access_token=token, expires_at=vence,
                      usuario=Usuario(email=usuario["email"], nombre=usuario["nombre"]))

    def quien_soy(self, email: str) -> Usuario:
        usuario = self.repositorio.obtener(email)
        if usuario is None:
            raise ErrorAPI(401, "token_invalido", "El usuario de esta sesión ya no existe.")
        return Usuario(email=usuario["email"], nombre=usuario["nombre"])

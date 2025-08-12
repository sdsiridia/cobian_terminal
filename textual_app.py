'''...existing code...'''
import imaplib
import email
# import time
# import getpass
from textual.app import App, ComposeResult
from textual.widgets import (
    Header,
    Footer,
    Static,
    Input,
    Button,
    ProgressBar,
    DataTable,
    # Modal,
)
# from textual.containers import Vertical, Horizontal
from textual.reactive import reactive
# from textual import events
from textual.message import Message
# from textual.widget import Widget
from textual.binding import Binding
from textual.screen import ModalScreen
# from textual.widgets import Label
# from textual.widgets import *  # TextLog
# from textual.widgets import ProgressBar
# from textual.widgets import DataTable
# from textual.widgets import Button
# from textual.widgets import Input
# from textual.widgets import Static
# from textual.widgets import Header
# from textual.widgets import Footer
# from textual.widgets import Modal
# from textual.widgets import Label
# from textual.widgets import TextLog
# from textual.widgets import ProgressBar
# from textual.widgets import DataTable
# from textual.widgets import Button
# from textual.widgets import Input
# from textual.widgets import Static
# from textual.widgets import Header
# from textual.widgets import Footer
# from textual.widgets import Modal
# from textual.widgets import Label
# from textual.widgets import TextLog
# from textual.widgets import ProgressBar
# from textual.widgets import DataTable
# from textual.widgets import Button
# from textual.widgets import Input
# from textual.widgets import Static
# from textual.widgets import Header
# from textual.widgets import Footer
# from textual.widgets import Modal
# from textual.widgets import Label
# from textual.widgets import TextLog
# from textual.widgets import ProgressBar
# from textual.widgets import DataTable
# from textual.widgets import Button
# from textual.widgets import Input
# from textual.widgets import Static
# from textual.widgets import Header
# from textual.widgets import Footer
# from textual.widgets import Modal
# from textual.widgets import Label
# from textual.widgets import TextLog
# ...existing code...

# ------------------------------------------------------------------
# 1. Mensajes personalizados para la app
# ------------------------------------------------------------------


class Credentials(Message):
    """Mensaje que envía el modal con las credenciales."""

    def __init__(self, email: str, password: str) -> None:
        self.email = email
        self.password = password
        super().__init__()


class FetchDone(Message):
    """Se dispara cuando la descarga de correos termina."""

    def __init__(self, dic_errores: dict) -> None:
        self.dic_errores = dic_errores
        super().__init__()


# ------------------------------------------------------------------
# 2. Pantalla modal de entrada de credenciales
# ------------------------------------------------------------------
class CredentialsModal(ModalScreen):
    '''Pantalla modal para ingresar las credenciales de correo y contraseña.'''
    BINDINGS = [Binding("enter", "submit", "Ingresar")]

    def compose(self) -> ComposeResult:
        yield Static("📧 Ingrese su correo y contraseña", classes="center")
        yield Input(placeholder="Correo", id="email")
        yield Input(placeholder="Contraseña", password=True, id="password")
        yield Button("Ingresar", id="submit", variant="primary")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        '''Cuando se presiona el botón de enviar, envía las credenciales.'''
        if event.button.id == "submit":
            email = self.query_one("#email", Input).value
            password = self.query_one("#password", Input).value
            await self.app.push_message(Credentials(email, password))
            await self.app.pop_screen()


# ------------------------------------------------------------------
# 3. App principal
# ------------------------------------------------------------------
class EmailErrorApp(App):
    """Aplicación para leer correos y determinar errores."""
    # CSS_PATH = "styles.css"  # Si quieres estilos personalizados
    BINDINGS = [
        Binding("q", "quit", "Salir"),
    ]

    # Variables reactivas
    email = reactive("")
    password = reactive("")
    progress = reactive(0)
    total = reactive(0)
    dic_errores = reactive(dict)

    def compose(self) -> ComposeResult:
        yield Header()
        yield Footer()
        yield Static(id="log")  # Área de log
        yield ProgressBar(id="progress")  # Barra de progreso
        yield DataTable(id="tabla")  # Tabla de resultados

    async def on_mount(self) -> None:
        '''Mostrar modal de credenciales al iniciar'''
        await self.push_screen(CredentialsModal())

    async def on_credentials(self, message: Credentials) -> None:
        """Recibe las credenciales y comienza la descarga."""
        self.email = message.email
        self.password = message.password
        await self.fetch_and_process()

    async def fetch_and_process(self) -> None:
        """Lógica de descarga y análisis de correos."""
        # 1. Conexión IMAP
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(self.email, self.password)
        mail.select("inbox")
        status, messages = mail.search(None, "ALL")
        mail_ids = messages[0].split()
        total = len(mail_ids)

        # 2. Barra de progreso
        progress_bar = self.query_one("#progress", ProgressBar)
        progress_bar.total = total

        # 3. Procesar cada correo
        for idx, mail_id in enumerate(mail_ids, start=1):
            status, msg_data = mail.fetch(mail_id, "(RFC822)")
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)
            # ... (el mismo bloque de análisis que tenías) ...
            # Al final de cada correo actualiza la barra
            progress_bar.update(idx)

        # 4. Cerrar conexión
        mail.close()
        mail.logout()

        # 5. Mostrar tabla
        await self.show_results()

    async def show_results(self) -> None:
        """Construye y muestra la tabla con los resultados."""
        tabla = self.query_one("#tabla", DataTable)
        tabla.clear()
        tabla.add_columns("Índice", "Origen", "Errores", "Icono")

        if self.dic_errores:
            for i, (clave, valor) in enumerate(self.dic_errores.items(), start=1):
                if valor == 0:
                    icono = ":white_check_mark:"
                elif valor <= 3:
                    icono = ":pile_of_poo:"
                else:
                    icono = ":x:"
                tabla.add_row(str(i), clave, str(valor), icono)
        else:
            tabla.add_row("0", "No hay MENSAJES", "", ":smiley:")

        # Resumen final
        total_errores = sum(self.dic_errores.values())
        if total_errores > 0:
            await self.push_screen(
                ModalScreen(
                    Static(f"[red]🔴 Se detectaron un total de {total_errores} errores 🛠️[/red]"))
            )
        else:
            await self.push_screen(
                ModalScreen(
                    Static("[green]🟢 ¡Todo está bien! No se detectaron errores 😄[/green]"))
            )

    async def action_quit(self) -> None:
        await self.shutdown()


if __name__ == "__main__":
    EmailErrorApp().run()

# ------------------------------------------------------------------
# 4. Ejecutar la app
# ------------------------------------------------------------------
# python textual_app.py

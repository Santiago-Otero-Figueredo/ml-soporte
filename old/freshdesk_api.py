"""
Freshdesk API Client - Exportar tickets a Excel
"""

import requests
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from requests.auth import HTTPBasicAuth


class FreshdeskAPIClient:
    """Cliente para consultar tickets de Freshdesk"""

    def __init__(self, domain: str, api_key: str):
        """
        Inicializa el cliente de Freshdesk

        Args:
            domain: Dominio de Freshdesk (ej: "company.freshdesk.com")
            api_key: API Key de Freshdesk
        """
        self.domain = domain
        self.api_key = api_key
        self.base_url = f"https://{domain}/api/v2"
        self.auth = HTTPBasicAuth(api_key, 'x')
        self.headers = {"Content-Type": "application/json"}

    def count_ticket_responses(self, ticket_id: int) -> int:
        """
        Cuenta el total de respuestas en un ticket (incluyendo primera respuesta y posteriores)

        Args:
            ticket_id: ID del ticket

        Returns:
            Número total de respuestas (excluyendo solo la consulta inicial del usuario)
        """
        try:
            url = f"{self.base_url}/tickets/{ticket_id}/conversations"
            response = requests.get(
                url,
                auth=self.auth,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            # Los datos pueden venir como array directo o en una llave
            if isinstance(data, list):
                conversations_list = data
            else:
                conversations_list = data.get('conversations', [])

            # Total de respuestas = total de conversaciones - 1 (la consulta inicial del usuario)
            # Esto incluye: Primera respuesta + Respuestas posteriores
            if len(conversations_list) <= 1:
                return 0

            return len(conversations_list) - 1

        except:
            return 0

    def get_ticket_conversations(self, ticket_id: int) -> tuple:
        """
        Obtiene todas las conversaciones de un ticket y retorna la consulta inicial y las respuestas por separado

        Args:
            ticket_id: ID del ticket

        Returns:
            Tupla (consulta_inicial, respuestas_concatenadas)
        """
        try:
            url = f"{self.base_url}/tickets/{ticket_id}/conversations"
            response = requests.get(
                url,
                auth=self.auth,
                headers=self.headers,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()

            # Los datos pueden venir como array directo o en una llave
            if isinstance(data, list):
                conversations_list = data
            else:
                conversations_list = data.get('conversations', [])

            if not conversations_list:
                return 'N/A', 'N/A'

            # La primera conversación es la consulta inicial
            consulta_inicial = conversations_list[0].get('body_text', 'N/A')

            # Las demás son las respuestas
            respuestas = []
            for conversation in conversations_list[1:]:
                body_text = conversation.get('body_text', '')
                if body_text:
                    respuestas.append(body_text)

            respuestas_text = '\n---\n'.join(respuestas) if respuestas else 'N/A'

            return consulta_inicial, respuestas_text

        except Exception as e:
            return 'N/A', 'N/A'

    def get_all_contacts(self, per_page: int = 100) -> dict:
        """
        Obtiene TODOS los contactos y devuelve un diccionario con requester_id como clave

        Args:
            per_page: Contactos por página (máximo 100)

        Returns:
            Diccionario {requester_id: email}
        """
        contacts_dict = {}
        page = 1

        while True:
            print(f"Obteniendo contactos página {page}...")
            url = f"{self.base_url}/contacts"
            params = {
                'page': page,
                'per_page': per_page
            }

            try:
                response = requests.get(
                    url,
                    auth=self.auth,
                    headers=self.headers,
                    params=params,
                    timeout=10
                )
                response.raise_for_status()
                data = response.json()

                # Los contactos vienen como un array directo
                if isinstance(data, list):
                    contacts_list = data
                else:
                    contacts_list = data.get('contacts', [])

                if not contacts_list or len(contacts_list) == 0:
                    break

                # Agregar contactos al diccionario
                for contact in contacts_list:
                    contact_id = contact.get('id')
                    email = contact.get('email', 'N/A')
                    if contact_id:
                        contacts_dict[contact_id] = email

                print(f"Página {page}: {len(contacts_list)} contactos obtenidos")
                page += 1

            except Exception as e:
                print(f"Error obteniendo contactos: {e}")
                break

        print(f"Total de contactos cargados: {len(contacts_dict)}")
        return contacts_dict

    def get_all_tickets(self, per_page: int = 100, fecha_inicio: str = None, fecha_fin: str = None) -> list:
        """
        Obtiene TODOS los tickets paginando automáticamente y filtrando por rango de fechas.

        Args:
            per_page: Tickets por página (máximo 100)
            fecha_inicio: Fecha de inicio en formato 'YYYY-MM-DD' (opcional)
            fecha_fin: Fecha de fin en formato 'YYYY-MM-DD' (opcional)

        Returns:
            Lista con todos los tickets
        """
        import time

        all_tickets = []
        page = 1

        print(f"Obteniendo todos los tickets...")

        # Preparar fecha para la API (formato ISO8601)
        api_updated_since = None
        if fecha_inicio:
            print(f"Filtrando por created_at >= {fecha_inicio}")
            api_updated_since = f"{fecha_inicio}T00:00:00Z"

        if fecha_fin:
            print(f"Filtrando por created_at <= {fecha_fin}")
        print()

        url = f"{self.base_url}/tickets"

        while True:
            print(f"Obteniendo página {page}...")
            params = {
                'page': page,
                'per_page': per_page,
                'include': 'description'
            }

            # Inyectar updated_since para saltar el límite de 30 días
            if api_updated_since:
                params['updated_since'] = api_updated_since

            try:
                response = requests.get(
                    url,
                    auth=self.auth,
                    headers=self.headers,
                    params=params,
                    timeout=10
                )

                # Manejar rate limit
                if response.status_code == 429:
                    print("Rate limit alcanzado, esperando 60s...")
                    time.sleep(60)
                    continue

                # Verificar status code
                if response.status_code == 401:
                    print(f"Error 401: No autorizado. Verifica tu API Key.")
                    print(f"URL: {url}")
                    break
                elif response.status_code == 403:
                    print(f"Error 403: Acceso prohibido. Verifica los permisos de tu API Key.")
                    break
                elif response.status_code == 404:
                    print(f"Error 404: Dominio no encontrado. Verifica que el dominio sea correcto: {self.domain}")
                    break

                response.raise_for_status()
                data = response.json()

                # Los tickets vienen como un array directo
                if isinstance(data, list):
                    tickets_list = data
                else:
                    tickets_list = data.get('tickets', [])

                if not tickets_list or len(tickets_list) == 0:
                    print(f"Página {page}: Sin tickets encontrados (fin de resultados)")
                    break

                # Filtrar por fecha de creación en memoria
                for ticket in tickets_list:
                    created_at = ticket.get('created_at', '')
                    if created_at:
                        fecha_creacion = created_at.split('T')[0]

                        # Verificar si está dentro del rango
                        if fecha_inicio and fecha_creacion < fecha_inicio:
                            continue
                        if fecha_fin and fecha_creacion > fecha_fin:
                            continue

                        all_tickets.append(ticket)
                    else:
                        all_tickets.append(ticket)

                # Control de paginación: si devuelve menos tickets, es la última página
                if len(tickets_list) < per_page:
                    print(f"Página {page}: {len(tickets_list)} tickets. Fin de paginación.")
                    break

                print(f"Página {page}: {len(tickets_list)} tickets obtenidos")
                page += 1

            except requests.exceptions.RequestException as e:
                print(f"Error de conexión: {e}")
                break
            except Exception as e:
                print(f"Error inesperado: {e}")
                break

        print(f"\nTotal de tickets en rango: {len(all_tickets)}")
        return all_tickets

    def _create_descriptions_sheet(self, wb: Workbook):
        """
        Crea una hoja con las descripciones de todas las columnas

        Args:
            wb: Workbook de openpyxl
        """
        # Diccionario con descripciones en español
        descriptions = {
            "ID": "ID único del ticket",
            "Asunto": "Asunto del ticket",
            "Estado": "Estado del ticket (2: Abierto, 3: Pendiente, 4: Resuelto, 5: Cerrado)",
            "Prioridad": "Prioridad del ticket (1: Baja, 2: Media, 3: Alta, 4: Urgente)",
            "Tipo": "Categoría del ticket según el tipo de problema",
            "Fuente": "Canal por el cual se creó el ticket (1: Email, 2: Portal, 3: Teléfono, 4: Chat, 5: Widget Feedback, 6: Email Saliente)",
            "Email Solicitante": "Dirección de correo del solicitante",
            "Email Soporte": "Dirección de correo de soporte",
            "Requester ID": "ID del usuario solicitante",
            "Emails CC": "Dirección de correo agregada en el campo 'CC' del email del ticket",
            "Emails Respuesta CC": "Dirección de correo agregada al responder al ticket",
            "Emails Reenviados": "Dirección(es) de correo agregada(s) al reenviar el ticket",
            "Etiquetas": "Etiquetas asociadas con el ticket",
            "Grupo ID": "ID del grupo al que se asignó el ticket",
            "Company ID": "ID de la empresa a la que pertenece el ticket",
            "Producto ID": "ID del producto asociado al ticket",
            "Creado": "Timestamp de creación del ticket",
            "Actualizado": "Timestamp de última actualización del ticket",
            "Vence": "Timestamp que indica cuándo debe resolverse el ticket",
            "Primera Respuesta Vence": "Timestamp que indica cuándo vence el tiempo para primera respuesta",
            "Escalado": "Indica si el ticket fue escalado por incumplimiento de tiempo de primera respuesta",
            "Es Escalado": "Indica si el ticket ha sido escalado por cualquier motivo",
            "Spam": "Indica si el ticket ha sido marcado como spam",
            "Consulta del usuario": "Contenido HTML del ticket (descripción)",
            "Primera respuesta": "Contenido de la primera respuesta al ticket",
            "Respuestas posteriores": "Contenido de todas las respuestas después de la primera",
            "Total Respuestas adicionales": "Cantidad total de respuestas (excluyendo la solicitud inicial)",
            "Campos Personalizados": "Pares clave-valor para nombres y valores de campos personalizados",
            "Emails Ticket CC": "Dirección de correo agregada en el campo 'CC' del ticket",
            "Emails Ticket BCC": "Dirección de correo agregada en el campo 'BCC' del ticket",
            "Email Config ID": "ID de la configuración de correo usada para este ticket",
            "Responder ID": "ID del agente asignado al ticket"
        }

        # Crear nueva hoja al inicio
        ws_desc = wb.create_sheet("Descripción de Columnas", 0)

        # Encabezados
        ws_desc.append(["Columna", "Descripción"])

        # Estilos para encabezados
        header_font = Font(bold=True, color="FFFFFF", size=12)
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        for cell in ws_desc[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        # Agregar filas con descripciones
        for column_name, description in descriptions.items():
            ws_desc.append([column_name, description])

        # Aplicar estilos a las celdas de datos
        border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        for row in ws_desc.iter_rows(min_row=2, max_row=ws_desc.max_row):
            for cell in row:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
                cell.border = border

        # Ajustar ancho de columnas
        ws_desc.column_dimensions['A'].width = 30
        ws_desc.column_dimensions['B'].width = 80

        # Congelar la primera fila
        ws_desc.freeze_panes = 'A2'

    def export_to_excel(self, tickets: list, contacts_dict: dict = None, filename: str = "tickets.xlsx"):
        """
        Exporta los tickets a un archivo Excel con TODOS los atributos disponibles

        Args:
            tickets: Lista de tickets
            filename: Nombre del archivo de salida
        """
        try:
            # Si no se proporciona diccionario de contactos, inicializar vacío
            if contacts_dict is None:
                contacts_dict = {}

            # Crear workbook y hoja
            wb = Workbook()
            ws = wb.active
            ws.title = "Tickets"

            # Definir mapeos de estado y prioridad
            status_map = {2: "Open", 3: "Pending", 4: "Resolved", 5: "Closed"}
            priority_map = {1: "Low", 2: "Medium", 3: "High", 4: "Urgent"}
            source_map = {1: "Email", 2: "Portal", 3: "Phone", 4: "Chat", 5: "Feedback Widget", 6: "Outbound Email"}

            # Crear encabezados con TODOS los atributos
            headers = [
                "ID", "Asunto", "Estado", "Prioridad", "Tipo", "Fuente",
                "Email Solicitante", "Email Soporte", "Requester ID",
                "Emails CC", "Emails Respuesta CC", "Emails Reenviados",
                "Etiquetas", "Grupo ID", "Company ID", "Producto ID",
                "Creado", "Actualizado", "Vence", "Primera Respuesta Vence",
                "Escalado", "Es Escalado", "Spam", "Consulta del usuario",
                "Primera respuesta", "Respuestas posteriores", "Total Respuestas adicionales", "Campos Personalizados", "Emails Ticket CC", "Emails Ticket BCC",
                "Email Config ID", "Responder ID"
            ]
            ws.append(headers)

            # Estilo para encabezados
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

            for cell in ws[1]:
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment

            # Agregar datos de tickets con TODOS los atributos
            for ticket in tickets:
                # Atributos básicos
                ticket_id = ticket.get('id', '')
                subject = ticket.get('subject', '')
                status = status_map.get(ticket.get('status'), 'Desconocido')
                priority = priority_map.get(ticket.get('priority'), 'Desconocido')
                type_ticket = ticket.get('type', '')
                source = source_map.get(ticket.get('source'), 'Desconocido')

                # Emails
                requester_id = ticket.get('requester_id', 'N/A')

                # Obtener email del solicitante desde el diccionario de contactos
                requester_email = ticket.get('email', 'N/A')
                if requester_email == 'N/A' and requester_id != 'N/A' and requester_id in contacts_dict:
                    requester_email = contacts_dict[requester_id]

                support_email = ticket.get('support_email', 'N/A')

                # Emails CC y reenviados
                cc_emails = ', '.join(ticket.get('cc_emails', [])) or 'N/A'
                reply_cc_emails = ', '.join(ticket.get('reply_cc_emails', [])) or 'N/A'
                fwd_emails = ', '.join(ticket.get('fwd_emails', [])) or 'N/A'

                # Etiquetas
                tags = ticket.get('tags', [])
                tags_str = ', '.join(tags) if tags else 'Sin etiquetas'

                # IDs de relaciones
                group_id = ticket.get('group_id', 'N/A')
                company_id = ticket.get('company_id', 'N/A')
                product_id = ticket.get('product_id', 'N/A')

                # Fechas
                created_at = ticket.get('created_at', '')[:10] if ticket.get('created_at') else 'N/A'
                updated_at = ticket.get('updated_at', '')[:10] if ticket.get('updated_at') else 'N/A'
                due_by = ticket.get('due_by', '')[:10] if ticket.get('due_by') else 'N/A'
                fr_due_by = ticket.get('fr_due_by', '')[:10] if ticket.get('fr_due_by') else 'N/A'

                # Estados booleanos
                fr_escalated = 'Sí' if ticket.get('fr_escalated') else 'No'
                is_escalated = 'Sí' if ticket.get('is_escalated') else 'No'
                spam = 'Sí' if ticket.get('spam') else 'No'

                # Descripción
                description = ticket.get('description_text') or ticket.get('description', '')

                # Conversaciones (separadas en consulta inicial y respuestas)
                consulta_inicial, respuestas = self.get_ticket_conversations(ticket_id)

                # Total de respuestas
                total_respuestas = self.count_ticket_responses(ticket_id)

                # Campos personalizados
                custom_fields = ticket.get('custom_fields', {})
                custom_fields_str = str(custom_fields) if custom_fields else 'N/A'

                # Emails adicionales
                ticket_cc_emails = ', '.join(ticket.get('ticket_cc_emails', [])) or 'N/A'
                ticket_bcc_emails = ', '.join(ticket.get('ticket_bcc_emails', [])) or 'N/A'

                # Otros atributos
                email_config_id = ticket.get('email_config_id', 'N/A')
                responder_id = ticket.get('responder_id', 'N/A')

                ws.append([
                    ticket_id, subject, status, priority, type_ticket, source,
                    requester_email, support_email, requester_id,
                    cc_emails, reply_cc_emails, fwd_emails,
                    tags_str, group_id, company_id, product_id,
                    created_at, updated_at, due_by, fr_due_by,
                    fr_escalated, is_escalated, spam, description,
                    consulta_inicial, respuestas, total_respuestas, custom_fields_str, ticket_cc_emails, ticket_bcc_emails,
                    email_config_id, responder_id
                ])

            # Ajustar ancho de columnas automáticamente
            for col_num in range(1, len(headers) + 1):
                ws.column_dimensions[get_column_letter(col_num)].width = 18

            # Alinear contenido
            for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
                for cell in row:
                    cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

            # Crear hoja de descripciones
            self._create_descriptions_sheet(wb)

            # Guardar archivo
            wb.save(filename)
            print(f"Tickets exportados a {filename} ({len(tickets)} tickets)")
            print("✓ Hoja 'Descripción de Columnas' incluida automáticamente")
            return filename

        except Exception as e:
            print(f"Error al exportar tickets a Excel: {e}")
            return None


def main(fecha_inicio: str = None, fecha_fin: str = None):
    """
    Ejecuta el flujo completo

    Args:
        fecha_inicio: Fecha de inicio en formato 'YYYY-MM-DD' (opcional)
        fecha_fin: Fecha de fin en formato 'YYYY-MM-DD' (opcional)
    """

    # Configuración Freshdesk
    FRESHDESK_DOMAIN = "danalytics.freshdesk.com"  # Reemplaza
    FRESHDESK_API_KEY = "0G14GdDzGCHpes14nhky"  # Reemplaza

    print("=== GENERANDO REPORTE DE TICKETS FRESHDESK ===\n")

    if fecha_inicio or fecha_fin:
        print(f"Configuración de fechas:")
        if fecha_inicio:
            print(f"  Inicio: {fecha_inicio}")
        if fecha_fin:
            print(f"  Fin: {fecha_fin}")
        print()

    client = FreshdeskAPIClient(domain=FRESHDESK_DOMAIN, api_key=FRESHDESK_API_KEY)

    # 1. Obtener todos los contactos primero
    print("Obteniendo todos los contactos...")
    contacts_dict = client.get_all_contacts()
    print()

    # 2. Obtener todos los tickets (con filtro de fechas si se especifica)
    tickets = client.get_all_tickets(fecha_inicio=fecha_inicio, fecha_fin=fecha_fin)
    print(f"Total de tickets obtenidos: {len(tickets)}\n")

    # 3. Exportar a Excel con el diccionario de contactos
    client.export_to_excel(tickets, contacts_dict=contacts_dict, filename="tickets_freshdesk.xlsx")
    print("¡Listo! El archivo se creó en esta carpeta.")


if __name__ == "__main__":
    # Configura aquí las fechas (formato: 'YYYY-MM-DD')
    FECHA_INICIO = "2020-01-01"  # Desde esta fecha
    FECHA_FIN = None             # Hasta esta fecha (None = sin límite)

    main(fecha_inicio=FECHA_INICIO, fecha_fin=FECHA_FIN)

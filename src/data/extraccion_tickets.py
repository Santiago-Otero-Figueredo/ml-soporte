"""
============================================================================
SCRIPT INDEPENDIENTE - EXTRACCION DE TICKETS FRESHDESK
============================================================================
Este script NO forma parte del pipeline principal del proyecto
(main.py, run.py, data_processing.py, train_model.py, predict.py).

Es una herramienta aparte para descargar de Freshdesk la mayor cantidad
posible de información de los tickets (todos los campos disponibles,
consulta inicial, primera respuesta, respuestas posteriores, total de
respuestas, etc.) y dejarla en un Excel para revisión manual.

No modifica ni depende de data_processing.py. Se puede borrar sin afectar
el resto del proyecto.

Uso:
    python src/data/extraccion_tickets.py
============================================================================
"""

import os
import sys
import time

import requests
from dotenv import load_dotenv
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from requests.auth import HTTPBasicAuth

# Carga las credenciales directamente del .env (sin pasar por settings.py)
load_dotenv()

FRESHDESK_DOMAIN = os.getenv('FRESHDESK_DOMAIN', 'tu-dominio.freshdesk.com')
FRESHDESK_API_KEY = os.getenv('FRESHDESK_API_KEY', '')

# Fechas y ruta de salida propias de este script (independientes de settings.py)
FECHA_INICIO = os.getenv('FECHA_INICIO', '2026-08-01')
FECHA_FIN = os.getenv('FECHA_FIN') or None
OUTPUT_PATH = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), '..', '..',
    'data', 'extraccion_tickets', 'tickets_extraccion_completa.xlsx'
))

# Dominios de remitentes que NO son usuarios (notificaciones automáticas del
# sistema). Sus tickets no se exportan. Agregar aquí nuevos dominios.
DOMINIOS_IGNORADOS = [
    'mail.rollbar.com',
    'mailjet.com',
    'google.com',
    'freshdesk.com',
    'email.capcut.com',
    'involve.me',
    'microsoft.com',
    'manychat.com',
    'streamelements.com',
]


def es_dominio_ignorado(email) -> bool:
    """True si el email pertenece exactamente a un dominio de DOMINIOS_IGNORADOS"""
    dominio = str(email or '').rpartition('@')[2].strip().lower()
    return dominio in DOMINIOS_IGNORADOS


def formatear_fecha(valor) -> str:
    """
    Convierte un timestamp ISO8601 de Freshdesk ('2026-01-15T14:23:11Z') a
    'YYYY-MM-DD HH:MM'. Ojo: Freshdesk entrega las fechas en UTC.
    Devuelve 'N/A' cuando el campo viene vacío o nulo (p. ej. un ticket que
    todavía no se ha resuelto no tiene resolved_at).
    """
    if not valor:
        return 'N/A'
    texto = str(valor)
    if 'T' in texto:
        fecha, _, hora = texto.partition('T')
        return f"{fecha} {hora[:5]}"
    return texto[:10]


class FreshdeskExtractor:
    """Cliente standalone para extraer la información completa de tickets de Freshdesk"""

    def __init__(self, domain: str, api_key: str):
        self.domain = domain
        self.api_key = api_key
        self.base_url = f"https://{domain}/api/v2"
        self.auth = HTTPBasicAuth(api_key, 'x')
        self.headers = {"Content-Type": "application/json"}

    def get_ticket_conversations(self, ticket_id: int) -> tuple:
        """
        Retorna (primera_respuesta, respuestas_posteriores, total_respuestas).
        La primera entrada de /conversations es la primera respuesta al ticket;
        el resto son respuestas posteriores. total_respuestas excluye la consulta
        inicial del usuario (equivalente al viejo count_ticket_responses, pero en
        una sola llamada a la API en vez de dos).
        """
        try:
            url = f"{self.base_url}/tickets/{ticket_id}/conversations"
            response = requests.get(url, auth=self.auth, headers=self.headers, timeout=10)
            response.raise_for_status()
            data = response.json()

            conversations_list = data if isinstance(data, list) else data.get('conversations', [])

            if not conversations_list:
                return 'N/A', 'N/A', 0

            primera_respuesta = conversations_list[0].get('body_text', 'N/A')

            posteriores = [c.get('body_text', '') for c in conversations_list[1:] if c.get('body_text')]
            respuestas_posteriores = '\n---\n'.join(posteriores) if posteriores else 'N/A'

            total_respuestas = max(len(conversations_list) - 1, 0)

            return primera_respuesta, respuestas_posteriores, total_respuestas

        except Exception:
            return 'N/A', 'N/A', 0

    def get_all_contacts(self, per_page: int = 100) -> dict:
        """Obtiene todos los contactos: {requester_id: email}"""
        contacts_dict = {}
        page = 1

        while True:
            print(f"Obteniendo contactos página {page}...")
            url = f"{self.base_url}/contacts"
            params = {'page': page, 'per_page': per_page}

            try:
                response = requests.get(url, auth=self.auth, headers=self.headers, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()

                contacts_list = data if isinstance(data, list) else data.get('contacts', [])
                if not contacts_list:
                    break

                for contact in contacts_list:
                    contact_id = contact.get('id')
                    if contact_id:
                        contacts_dict[contact_id] = contact.get('email', 'N/A')

                print(f"Página {page}: {len(contacts_list)} contactos obtenidos")
                page += 1

            except Exception as e:
                print(f"Error obteniendo contactos: {e}")
                break

        print(f"Total de contactos cargados: {len(contacts_dict)}")
        return contacts_dict

    def get_all_tickets(self, fecha_inicio: str = None, fecha_fin: str = None) -> list:
        """Obtiene todos los tickets, usando updated_since para saltar el límite de 30 días"""
        all_tickets = []
        page = 1
        per_page = 100

        api_updated_since = f"{fecha_inicio}T00:00:00Z" if fecha_inicio else None

        print("Obteniendo todos los tickets...")
        url = f"{self.base_url}/tickets"

        while True:
            params = {'page': page, 'per_page': per_page, 'include': 'description,stats'}
            if api_updated_since:
                params['updated_since'] = api_updated_since

            response = requests.get(url, auth=self.auth, headers=self.headers, params=params, timeout=10)

            if response.status_code == 429:
                print("Rate limit alcanzado, esperando 60s...")
                time.sleep(60)
                continue
            elif response.status_code != 200:
                print(f"Error {response.status_code}: {response.text}")
                break

            data = response.json()
            tickets_list = data if isinstance(data, list) else data.get('tickets', [])
            if not tickets_list:
                break

            for ticket in tickets_list:
                created_at = ticket.get('created_at', '')
                if created_at:
                    fecha_creacion = created_at.split('T')[0]
                    if fecha_inicio and fecha_creacion < fecha_inicio:
                        continue
                    if fecha_fin and fecha_creacion > fecha_fin:
                        continue
                    all_tickets.append(ticket)

            if len(tickets_list) < per_page:
                print(f"Página {page}: {len(tickets_list)} tickets. Fin de paginación.")
                break

            print(f"Página {page}: {len(tickets_list)} tickets obtenidos...")
            page += 1

        print(f"\nTotal de tickets en rango: {len(all_tickets)}")
        return all_tickets

    def export_to_excel(self, tickets: list, contacts_dict: dict, filename: str):
        """Exporta los tickets con TODOS los atributos disponibles a un Excel"""
        status_map = {2: "Open", 3: "Pending", 4: "Resolved", 5: "Closed"}
        priority_map = {1: "Low", 2: "Medium", 3: "High", 4: "Urgent"}
        source_map = {1: "Email", 2: "Portal", 3: "Phone", 4: "Chat", 5: "Feedback Widget", 6: "Outbound Email"}

        directory = os.path.dirname(filename)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)

        wb = Workbook()
        ws = wb.active
        ws.title = "Tickets"

        headers = [
            "ID", "Asunto", "Estado", "Prioridad", "Tipo", "Fuente",
            "Email Solicitante", "Requester ID", "Emails CC", "Emails Respuesta CC",
            "Emails Reenviados", "Etiquetas", "Grupo ID", "Company ID", "Producto ID",
            "Fecha de creación", "Fecha de última actualización",
            "Fecha límite de resolución (SLA)", "Fecha límite de primera respuesta (SLA)",
            "Fecha de primera respuesta real", "Fecha de resolución", "Fecha de cierre",
            "Fecha de reapertura", "Fecha de último cambio de estado",
            "Fecha de última respuesta del agente", "Fecha de última respuesta del solicitante",
            "Pendiente desde",
            "Escalado", "Es Escalado", "Spam", "Consulta del usuario",
            "Primera respuesta", "Respuestas posteriores", "Total Respuestas adicionales",
            "Campos Personalizados", "Escalado (CF)", "Responder ID"
        ]
        ws.append(headers)

        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment

        exportados = 0
        ignorados = 0

        for i, ticket in enumerate(tickets, start=1):
            ticket_id = ticket.get('id', '')
            print(f"Procesando ticket {i}/{len(tickets)} (ID {ticket_id})...")

            requester_id = ticket.get('requester_id', 'N/A')
            requester_email = ticket.get('email', 'N/A')
            if requester_email == 'N/A' and requester_id in contacts_dict:
                requester_email = contacts_dict[requester_id]

            # Se descarta antes de pedir las conversaciones para ahorrar llamadas a la API
            if es_dominio_ignorado(requester_email):
                ignorados += 1
                continue

            primera_respuesta, respuestas_posteriores, total_respuestas = \
                self.get_ticket_conversations(ticket_id)

            # Las fechas de resolución y cierre viven en 'stats', no en el ticket base;
            # por eso la petición pide include=description,stats.
            stats = ticket.get('stats', {}) or {}

            custom_fields = ticket.get('custom_fields', {}) or {}
            escalado_cf = custom_fields.get('cf_escalado', 'N/A')

            ws.append([
                ticket_id,
                ticket.get('subject', ''),
                status_map.get(ticket.get('status'), 'Desconocido'),
                priority_map.get(ticket.get('priority'), 'Desconocido'),
                ticket.get('type', ''),
                source_map.get(ticket.get('source'), 'Desconocido'),
                requester_email,
                requester_id,
                ', '.join(ticket.get('cc_emails', [])) or 'N/A',
                ', '.join(ticket.get('reply_cc_emails', [])) or 'N/A',
                ', '.join(ticket.get('fwd_emails', [])) or 'N/A',
                ', '.join(ticket.get('tags', [])) or 'Sin etiquetas',
                ticket.get('group_id', 'N/A'),
                ticket.get('company_id', 'N/A'),
                ticket.get('product_id', 'N/A'),
                formatear_fecha(ticket.get('created_at')),
                formatear_fecha(ticket.get('updated_at')),
                formatear_fecha(ticket.get('due_by')),
                formatear_fecha(ticket.get('fr_due_by')),
                formatear_fecha(stats.get('first_responded_at')),
                formatear_fecha(stats.get('resolved_at')),
                formatear_fecha(stats.get('closed_at')),
                formatear_fecha(stats.get('reopened_at')),
                formatear_fecha(stats.get('status_updated_at')),
                formatear_fecha(stats.get('agent_responded_at')),
                formatear_fecha(stats.get('requester_responded_at')),
                formatear_fecha(stats.get('pending_since')),
                'Sí' if ticket.get('fr_escalated') else 'No',
                'Sí' if ticket.get('is_escalated') else 'No',
                'Sí' if ticket.get('spam') else 'No',
                ticket.get('description_text') or ticket.get('description', ''),
                primera_respuesta,
                respuestas_posteriores,
                total_respuestas,
                str(custom_fields) or 'N/A',
                escalado_cf,
                ticket.get('responder_id', 'N/A'),
            ])
            exportados += 1

        for col_num in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_num)].width = 20

        for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
            for cell in row:
                cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)

        wb.save(filename)
        print(f"\nTickets exportados a {filename} ({exportados} tickets, {ignorados} ignorados por dominio)")


def main():
    print("=== EXTRACCION COMPLETA DE TICKETS FRESHDESK (script independiente) ===\n")

    if not FRESHDESK_API_KEY:
        print("Error: falta FRESHDESK_API_KEY en el .env")
        sys.exit(1)

    extractor = FreshdeskExtractor(domain=FRESHDESK_DOMAIN, api_key=FRESHDESK_API_KEY)

    print("Obteniendo contactos...")
    contacts_dict = extractor.get_all_contacts()

    print(f"\nObteniendo tickets desde {FECHA_INICIO}" + (f" hasta {FECHA_FIN}" if FECHA_FIN else "") + "...")
    tickets = extractor.get_all_tickets(fecha_inicio=FECHA_INICIO, fecha_fin=FECHA_FIN)

    extractor.export_to_excel(tickets, contacts_dict, OUTPUT_PATH)
    print("\n¡Listo!")


if __name__ == "__main__":
    main()

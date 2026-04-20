from odoo import http
from odoo.http import request

from ..services.role_detector import RoleDetector
from ..services.intent_router import detect_intent, detect_module, check_access, get_access_denied_message
from ..services.agno_agent import ClinicAgnoAgent


class ClinicChatbot(http.Controller):

    @http.route('/clinic/chat/welcome', type='jsonrpc', auth='public', methods=['POST'], csrf=False)
    def clinic_chat_welcome(self, **kwargs):
        return {
            "response": "Hello 👋 Welcome to our Clinic Assistant! How can I help you today?"
        }

    @http.route('/clinic/chat', type='jsonrpc', auth='public', methods=['POST'], csrf=False)
    def clinic_chat(self, **kwargs):
        message = (kwargs.get('message') or '').strip()
        if not message:
            return {"response": "Please type your question."}

        env = request.env
        user = env.user

        role_detector = RoleDetector()
        user_role = role_detector.detect_from_request(request)

        intent = detect_intent(message)
        module = detect_module(message)

        if not check_access(user_role, module):
            return {"response": get_access_denied_message(user_role, module)}

        session_key = kwargs.get('session_key') or request.session.sid or 'website_public_session'

        db_session = env['clinic.chatbot.session'].sudo().search([
            ('agno_thread_id', '=', session_key),
            ('state', '=', 'active')
        ], limit=1)

        if not db_session:
            db_session = env['clinic.chatbot.session'].sudo().create({
                'user_id': user.id if not user._is_public() else False,
                'visitor_name': getattr(request, 'httprequest', None) and request.httprequest.remote_addr or 'Website Visitor',
                'user_role': user_role,
                'active_module': module,
                'agno_thread_id': session_key,
            })

        env['clinic.chatbot.message'].sudo().create({
            'session_id': db_session.id,
            'sender_type': 'user',
            'user_id': user.id if not user._is_public() else False,
            'content': message,
            'detected_module': module,
            'detected_intent': intent,
            'user_role_at_time': user_role,
        })

        agent = ClinicAgnoAgent(env=env, user_role=user_role, session_id=session_key)
        result = agent.chat(message)
        bot_response = result.get('response') or 'Sorry, I could not process that.'

        env['clinic.chatbot.message'].sudo().create({
            'session_id': db_session.id,
            'sender_type': 'bot',
            'content': bot_response,
            'detected_module': module,
            'detected_intent': intent,
            'user_role_at_time': user_role,
        })

        return {"response": bot_response}
